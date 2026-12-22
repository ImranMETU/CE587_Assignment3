# HW3 validation files

Run `matlab/validate_hw3.m` in MATLAB with Optimization Toolbox. Results are written beside the script.

The ANSYS folder contains the imported axisymmetric meshes, Mechanical project and supporting files, solver outputs and numerical exports. Open `ansys/mechanical/quality8.mechdat` with ANSYS Mechanical. The model uses a command snippet for symmetry and pressure loads. The supplied result files are for the linear homework check.

`ansys/build_axisym_quality.py` and `ansys/write_cdb_case.py` generate meshes and CDB files. `ansys/mechanical_quality_study.py` is the Mechanical scripting record. Replace `VALIDATION_ANSYS_ROOT` with the absolute path to this folder’s `ansys` directory before running it in Mechanical with the imported-mesh template open. Ensure `ansys/mechanical` and `ansys/evidence` exist. `ansys/summarize_quality.py` reads the saved mesh and solver exports; it requires NumPy.

The original Python homework code is `../ce587_hw3.py`. The appendix figure scripts are in `../figures/appendix`.
