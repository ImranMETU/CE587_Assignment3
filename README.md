# CE587 Homework 3

Pressure-vessel optimization, Parts A–E.

- `CE587 Homework 3 Q1-Q5 Report.pdf` and `.tex` contain the report and LaTeX source.
- `CE587 Homework 3 Q1-Q5.xlsx` contains the Excel calculations.
- `ce587_hw3.py` runs the Python calculations and generates the Q2 and Q5 figures.
- `matlab/` contains the Optimization Toolbox script and numerical results.
- `ansys/` contains the Mechanical project, imported meshes, solver evidence and comparison tables.
- `figures/` contains report figures and appendix figure-generation scripts.

Run `python ce587_hw3.py` with NumPy and Matplotlib installed. Run `matlab/validate_hw3.m` in MATLAB with Optimization Toolbox. Compile the report with XeLaTeX and Times New Roman.

Open `ansys/mechanical/quality8.mechdat` in ANSYS Mechanical with its adjacent project folder. The model uses a command snippet for symmetry and pressure loads. The result files in `ansys/evidence/` document the linear shell checks. `ansys/build_axisym_quality.py` and `ansys/write_cdb_case.py` generate the input meshes. To rerun the Mechanical study, replace `VALIDATION_ANSYS_ROOT` in `ansys/mechanical_quality_study.py` with the absolute path of `ansys/` and run it in Mechanical with the imported-mesh template open. `ansys/summarize_quality.py` regenerates the mesh comparison from the saved results.
