# Curved Membrane MD Simulation Pipeline

Tools for constructing and simulating curved lipid membranes (spherical vesicles) using BUMPy + GROMACS on UNC Longleaf HPC.

## Scripts

### Sphere Generation
- `generate_sphere.py` — Generate complete spherical vesicles using BUMPy
- `generate_sphere_from_charmm.py` — Sphere generation from CHARMM-GUI bilayer output

### Structure Fixers
- `fix_gro_format_final.py` — Fix GRO file formatting for GROMACS compatibility
- `fix_molecule_names_v3.py` — Standardize molecule names across structure files
- `remove_plpi_final.py` — Remove PLPI lipid species from membrane compositions

### HPC Automation
- `run_production_5ns_gpu_optimized.slurm` — GPU-optimized 5ns production MD on Longleaf V100
- `production_5ns_optimized.mdp` — Optimized GROMACS MDP parameters
- `analyze_bumpy_errors.py` — Pattern-matching analysis of BUMPy SLURM error logs
- `find_bumpy_error_files.sh` — Locate and aggregate BUMPy error files on Longleaf
- `fixed_file_name_v4.py` — Batch file naming standardization

## Context

Developed in the Bhatt (Poplov) Lab at UNC Chapel Hill for studying membrane curvature effects on protein-lipid interactions using coarse-grained and all-atom GROMACS simulations.

## Requirements

- GROMACS 2024+
- BUMPy (membrane builder)
- Python 3.8+ with MDAnalysis
- Slurm workload manager

## Author

Zhenpeng Liu — UNC Chapel Hill
