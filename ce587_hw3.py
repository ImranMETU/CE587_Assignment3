
"""CE 587 Homework 3, Parts A-D. Run with Python, NumPy, and Matplotlib."""

from itertools import combinations
from math import pi, sqrt
from pathlib import Path

import numpy as np


LENGTH = 8.0
PLATE_THICKNESS = 0.03
DENSITY = 7850.0
PRESSURE = 3.5
YOUNGS_MODULUS = 210_000.0
POISSON_RATIO = 0.3
VOLUME_LIMIT = 25.0
STRESS_LIMIT = 210.0
STRAIN_LIMIT = 0.001
RADIUS_MOVE = 0.5
THICKNESS_MOVE = 0.01
STEP_TOLERANCE = 0.01
STRAIN_FACTOR = PRESSURE * (2 - POISSON_RATIO) / (2 * YOUNGS_MODULUS)
MIN_INNER_RADIUS = sqrt(VOLUME_LIMIT / (pi * LENGTH))
STRESS_SLOPE = PRESSURE / STRESS_LIMIT
STRAIN_SLOPE = STRAIN_FACTOR / STRAIN_LIMIT


def inner_radius(radius, thickness):
    return radius - thickness / 2


def outer_radius(radius, thickness):
    return radius + thickness / 2


def mass(radius, thickness):
    shell_volume = 2 * pi * LENGTH * radius * thickness
    plate_volume = 2 * pi * PLATE_THICKNESS * outer_radius(radius, thickness)**2
    return DENSITY * (shell_volume + plate_volume)


def gas_volume(radius, thickness):
    return pi * LENGTH * inner_radius(radius, thickness)**2


def hoop_stress(radius, thickness):
    return PRESSURE * radius / thickness


def hoop_strain(radius, thickness):
    return STRAIN_FACTOR * radius / thickness


def design_values(radius, thickness):
    return (
        mass(radius, thickness),
        gas_volume(radius, thickness),
        hoop_stress(radius, thickness),
        hoop_strain(radius, thickness),
    )


def mass_gradient(radius, thickness):
    outside = outer_radius(radius, thickness)
    radius_term = 2 * LENGTH * thickness + 4 * PLATE_THICKNESS * outside
    thickness_term = 2 * LENGTH * radius + 2 * PLATE_THICKNESS * outside
    return DENSITY * pi * np.array([radius_term, thickness_term])


def volume_residual_gradient(radius, thickness):
    inside = inner_radius(radius, thickness)
    return np.array([-2 * pi * LENGTH * inside, pi * LENGTH * inside])


def hoop_residual_gradient(radius, thickness, factor):
    return np.array([factor / thickness, -factor * radius / thickness**2])


def graphical_optimum():
    radius = MIN_INNER_RADIUS / (1 - STRESS_SLOPE / 2)
    return np.array([radius, STRESS_SLOPE * radius])


def kkt_multipliers(radius, thickness):
    volume_gradient = volume_residual_gradient(radius, thickness)
    stress_gradient = hoop_residual_gradient(radius, thickness, PRESSURE)
    stationarity_matrix = np.column_stack((volume_gradient, stress_gradient))
    volume, stress = np.linalg.solve(stationarity_matrix, -mass_gradient(radius, thickness))
    return np.array([volume, stress, 0.0])


def linearized_constraints(radius, thickness):
    """Return A and b for the linear subproblem A @ step <= b."""
    constraint_gradients = [
        volume_residual_gradient(radius, thickness),
        hoop_residual_gradient(radius, thickness, PRESSURE),
        hoop_residual_gradient(radius, thickness, STRAIN_FACTOR),
    ]
    _, volume, stress, strain = design_values(radius, thickness)
    right_hand_sides = [volume - VOLUME_LIMIT, STRESS_LIMIT - stress, STRAIN_LIMIT - strain]
    move_rows = [[1, 0], [-1, 0], [0, 1], [0, -1]]
    move_bounds = [RADIUS_MOVE, RADIUS_MOVE, THICKNESS_MOVE, THICKNESS_MOVE]
    return np.array(constraint_gradients + move_rows), np.array(right_hand_sides + move_bounds)


def intersect_boundaries(coefficients, limits, first, second):
    a, b = coefficients[first]
    c, d = coefficients[second]
    u, v = limits[first], limits[second]
    determinant = a * d - b * c
    if abs(determinant) < 1e-10:
        return None
    return np.array([(u * d - b * v) / determinant, (a * v - c * u) / determinant])


def feasible_corners(coefficients, limits):
    tolerance = 1e-10 * np.maximum(1, np.abs(limits))
    for first, second in combinations(range(len(limits)), 2):
        step = intersect_boundaries(coefficients, limits, first, second)
        if step is not None and np.all(coefficients @ step <= limits + tolerance):
            yield step


def slp_step(radius, thickness):
    coefficients, limits = linearized_constraints(radius, thickness)
    gradient = mass_gradient(radius, thickness)
    corners = list(feasible_corners(coefficients, limits))
    if not corners:
        raise RuntimeError("The linear subproblem has no feasible corner.")
    return min(corners, key=lambda step: gradient @ step)


def design_is_feasible(radius, thickness):
    if thickness <= 0 or inner_radius(radius, thickness) <= 0:
        return False
    _, volume, stress, strain = design_values(radius, thickness)
    return volume >= VOLUME_LIMIT and stress <= STRESS_LIMIT and strain <= STRAIN_LIMIT


def slp_iterations(max_updates=8):
    design = np.array([1.5, 0.018])
    yield 0, design, None
    for update in range(1, max_updates + 1):
        step = slp_step(*design)
        relative_step = max(abs(step / design))
        design = design + step
        yield update, design, relative_step
        if relative_step <= STEP_TOLERANCE and design_is_feasible(*design):
            return
    raise RuntimeError("SLP did not meet both termination tests.")


def penalty_value_gradient(x, weight):
    scale = np.array([1.0, STRESS_SLOPE])
    radius, thickness = x * scale
    if thickness <= 0 or inner_radius(radius, thickness) <= 0:
        return np.inf, None
    total, volume, stress, strain = design_values(radius, thickness)
    residual = np.array([1 - volume / VOLUME_LIMIT,
                         stress / STRESS_LIMIT - 1, strain / STRAIN_LIMIT - 1])
    jacobian = np.array([
        volume_residual_gradient(radius, thickness) / VOLUME_LIMIT,
        hoop_residual_gradient(radius, thickness, PRESSURE) / STRESS_LIMIT,
        hoop_residual_gradient(radius, thickness, STRAIN_FACTOR) / STRAIN_LIMIT,
    ])
    violation = np.maximum(0, residual)
    mass_scale = 10 * DENSITY * 2 * np.pi * LENGTH * STRESS_SLOPE
    value = total / mass_scale + weight * (violation @ violation)
    gradient = mass_gradient(radius, thickness) / mass_scale + 2 * weight * (jacobian.T @ violation)
    return value, gradient * scale


def penalty_descent(x, weight, tolerance=1e-4, max_updates=200, history=None):
    for update in range(max_updates + 1):
        value, gradient = penalty_value_gradient(x, weight)
        norm = np.linalg.norm(gradient)
        if history is not None:
            history.append((value, norm))
        if norm <= tolerance or update == max_updates:
            return x, update, norm
        length = 1.0
        while length > 1e-15:
            trial = x - length * gradient
            trial_value, _ = penalty_value_gradient(trial, weight)
            if trial_value <= value - 1e-4 * length * norm**2:
                x = trial
                break
            length *= 0.5
        else:
            raise RuntimeError("Part E line search failed.")


def penalty_iterations():
    scale = np.array([1.0, STRESS_SLOPE])
    x = np.array([0.1, 0.001]) / scale
    for stage in range(7):
        weight = 0.1 * 10**stage
        x, updates, norm = penalty_descent(x, weight)
        radius, thickness = x * scale
        total, volume, stress, strain = design_values(radius, thickness)
        violation = max(0, 1 - volume / VOLUME_LIMIT,
                        stress / STRESS_LIMIT - 1, strain / STRAIN_LIMIT - 1)
        yield weight, updates, radius, thickness, total, volume, stress, strain, violation, norm
        if violation <= 1e-4 and norm <= 1e-4:
            return
    raise RuntimeError("Part E did not reach both tolerances within seven stages.")


def draw_boundaries(axis, radii, thicknesses_mm, optimum):
    feasible_t = np.linspace(optimum[1], 0.04, 400)
    axis.fill_betweenx(
        feasible_t * 1000, MIN_INNER_RADIUS + feasible_t / 2,
        np.minimum(feasible_t / STRESS_SLOPE, 2.0),
        color="0.88", label="Feasible region",
    )
    axis.plot(radii, 1000 * STRESS_SLOPE * radii, "k-",
              linewidth=1.5, label="Hoop stress limit")
    axis.plot(radii, 1000 * STRAIN_SLOPE * radii, "k--",
              linewidth=1.2, label="Hoop strain limit")
    axis.plot(MIN_INNER_RADIUS + thicknesses_mm / 2000, thicknesses_mm,
              "k-.", linewidth=1.2, label="Gas volume limit")


def draw_mass_contours(axis, radius_grid, thickness_grid, optimum):
    masses = mass(radius_grid, thickness_grid)
    styles = [(8000, "dotted", "0.35", 1.5), (mass(*optimum), "solid", "black", 1.6),
              (8500, "dashed", "0.35", 1.5)]
    for level, style, color, width in styles:
        axis.contour(radius_grid, thickness_grid * 1000, masses, levels=[level],
                     colors=color, linewidths=width, linestyles=style)
        axis.plot([], [], color=color, linestyle=style, linewidth=width,
                  label=f"{level:,.0f} kg")
    axis.scatter(optimum[0], 1000 * optimum[1], color="black", edgecolor="white",
                 s=42, zorder=5, label="Minimum mass")


def draw_graph(output_path):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    optimum = graphical_optimum()
    radii = np.linspace(0.1, 2.0, 900)
    thicknesses_mm = np.linspace(1, 40, 750)
    radius_grid, thickness_grid = np.meshgrid(radii, thicknesses_mm / 1000)

    figure, (full, detail) = plt.subplots(1, 2, figsize=(12, 6.4), layout="constrained")
    figure.suptitle("CE 587 Homework 3 - Graphical Method", fontsize=15)
    for axis in (full, detail):
        draw_boundaries(axis, radii, thicknesses_mm, optimum)
        draw_mass_contours(axis, radius_grid, thickness_grid, optimum)
        axis.set(xlabel="Mean radius R (m)", ylabel="Wall thickness t (mm)")
        axis.tick_params(axis="both", labelsize=11)
        axis.xaxis.label.set_size(12)
        axis.yaxis.label.set_size(12)
        axis.grid(axis="y", color="0.88", linewidth=0.6)
        axis.set_axisbelow(True)

    full.set(title="Full search range", xlim=(0.1, 2.0), ylim=(1, 40))
    handles, labels = full.get_legend_handles_labels()
    figure.legend(handles, labels, loc="outside lower center", fontsize=11, ncol=4)
    detail.set(title="Near the optimum", xlim=(0.984, 1.042), ylim=(13.5, 18.5))
    detail.annotate(
        f"R = {optimum[0]:.5f} m\nt = {1000 * optimum[1]:.3f} mm",
        (optimum[0], 1000 * optimum[1]), xytext=(0.990, 15.0),
        fontsize=9, arrowprops={"arrowstyle": "->", "color": "black"},
        bbox={"facecolor": "white", "edgecolor": "none", "pad": 2},
    )
    figure.savefig(output_path, dpi=190, facecolor="white")
    plt.close(figure)


def print_results():
    optimum = graphical_optimum()
    print("Graphical intersection")
    print(f"R = {optimum[0]:.10f} m, t = {1000 * optimum[1]:.8f} mm")
    print(f"Mass = {mass(*optimum):.6f} kg")
    print("KKT multipliers:", kkt_multipliers(*optimum))
    print("Update, radius (m), thickness (mm), mass (kg), volume (m3), stress (MPa), strain")
    for update, design, _ in slp_iterations():
        total, volume, stress, strain = design_values(*design)
        print(f"{update}, {design[0]:.10f}, {1000 * design[1]:.8f}, {total:.6f}, "
              f"{volume:.9f}, {stress:.9f}, {strain:.12f}")


def draw_penalty_history(output_path):
    import matplotlib.pyplot as plt

    scale = np.array([1.0, STRESS_SLOPE])
    design = np.array([0.1, 0.001]) / scale
    histories = {}
    for stage in range(5):
        weight = 0.1 * 10**stage
        history = []
        design, _, _ = penalty_descent(design, weight, history=history)
        if stage in (0, 2, 4):
            histories[weight] = np.array(history)

    fig, axes = plt.subplots(2, 3, figsize=(10.5, 5.2), layout="constrained")
    for col, (weight, history) in enumerate(histories.items()):
        updates = np.arange(len(history))
        axes[0, col].plot(updates, history[:, 0], color="black")
        axes[0, col].set(title=f"r = {weight:g}", ylabel="Penalty objective")
        axes[1, col].semilogy(updates, history[:, 1], color="black")
        axes[1, col].axhline(1e-4, color="0.4", linestyle="--", label="Tolerance")
        axes[1, col].set(xlabel="Inner update", ylabel="Gradient norm")
    axes[1, -1].legend(fontsize=8)
    for axis in axes.flat:
        axis.grid(axis="y", color="0.88", linewidth=0.6)
    fig.savefig(output_path, dpi=220, facecolor="white")
    plt.close(fig)


def main():
    directory = Path(__file__).resolve().parent
    figures = directory / "figures"
    figures.mkdir(exist_ok=True)
    print_results()
    print("Part E: r, updates, R, t, mass, volume, stress, strain, violation, gradient norm")
    for row in penalty_iterations():
        print(", ".join(f"{value:.10g}" for value in row))
    draw_graph(figures / "Q2_graphical_solution.png")
    draw_penalty_history(figures / "Q5_penalty_history.png")


if __name__ == "__main__":
    main()


