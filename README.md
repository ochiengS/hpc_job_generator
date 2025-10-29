# hpc_job_generator
Scripts for automating parameterized quantum chemistry simulations and job submissions to SLURM HPC clusters
# Quantum Chemistry Job Automation Script

This repository contains a Python script (`submit_jobs.py`) that automates the 
generation and submission of parameterized quantum chemistry jobs to SLURM-based 
HPC systems.

**Key features**
- Builds input files from molecular templates with variable geometry parameters.
- Manages large parameter sweeps efficiently.
- Automates SLURM job creation and submission.
- Limits the number of concurrent jobs for fair cluster use.

**Technologies**
- Python 3  
- SLURM workload manager  
- Linux-based HPC environments  

Developed as part of quantum chemistry research involving potential energy 
surface construction and benchmarking of electronic structure methods.

