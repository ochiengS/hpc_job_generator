#!/usr/bin/env python3
"""
auto_submit_jobs.py
----------------
Automates large-scale quantum chemistry simulations by generating input files 
from a molecular template and submitting jobs to an HPC cluster using SLURM.

Features:
- Parameter sweeps for bond lengths and angles
- Automatic input file creation from templates
- Batch submission via sbatch with resource control
- Job throttling to limit simultaneous submissions

Author: Sharon Ochieng
Date: 08/12/2023
"""

import argparse
import os
import subprocess
import time

#Setup argument parser and define arguments
parser = argparse.ArgumentParser(
    description="Submit parameterized quantum chemistry jobs to a SLURM queue."
)
parser.add_argument("-p", "--partition", default="general", help="SLURM partition/queue")
parser.add_argument("-n", "--ntasks", default="48", help="Number of processors")
parser.add_argument("-t", "--time", default="4-00:00:00", help="Walltime (D-HH:MM:SS)")
parser.add_argument("-N", "--nodes", default="1", help="Number of nodes")
parser.add_argument("-m", "--memory", default="180G", help="Memory per node")
parser.add_argument("-P", "--program", default="MRCC", help="Program template name")
parser.add_argument("-M", "--maxjobs", default="15", type=int, help="Max simultaneous jobs")
args = parser.parse_args()

#Helper function to count user jobs in the queue
def current_npostedjobs(user=None):
    """Return the number of jobs currently in the queue for the user."""
    user = user or os.getenv("USER")
    output = subprocess.run(["squeue", "-u", user], capture_output=True, text=True)
    return len(output.stdout.strip().splitlines()) - 1  # minus header line


#Parameter definitions (example grid)
basis_sets = ["aug-cc-pVDZ"]
R_values = [20.0]
roh_values = [1.55, 1.7, 1.8509, 2.05, 2.25]
rhh_values = [1.1, 1.3, 1.4487, 1.6, 1.75]
thetaO_values = [180.0, 0.0]
thetaH_values = [90.0, 0.0]
phi_values = [0.0]

#Main loop that generates inputs and submit jobs
for bas in basis_sets:
    for r in R_values:
        for H in rhh_values:
            for O in roh_values:
                for thetH in thetaH_values:
                    for thetO in thetaO_values:
                        for p in phi_values:
                            oneMthetaH = 180.0 - thetH
                            oneMthetaO = 180.0 - thetO
                            r2 = r / 2.0
                            rhh1 = H / 2.0
                            ro = (O * 1.00784) / (15.999 + 1.00784)
                            rh = (O * 15.999) / (15.999 + 1.00784)

                            template_file = "B2_OHH2_generic.oh"
                            input_name = (
                                f"B2_{r}_{H}_rHH_{O}_rOH_{thetH}_thetaH_"
                                f"{thetO}_thetaO_{p}_phiH.ccsdt"
                            )

                            with open(template_file, "r") as tpl, open(input_name, "w") as inp:
                                for line in tpl:
                                    line = line.replace("BASISINP:", f"{bas}\n") if "BASISINP" in line else line
                                    replacements = {
                                        "R1=": r,
                                        "THETAH2=": oneMthetaH,
                                        "TO2=": oneMthetaO,
                                        "THETAH=": thetH,
                                        "R2=": r2,
                                        "RHH=": rhh1,
                                        "RH=": rh,
                                        "roh2=RO": ro,
                                        "TO=": thetO,
                                        "PHI=": p,
                                    }
                                    for key, val in replacements.items():
                                        if key in line:
                                            line = f"{key}{val}\n"
                                    inp.write(line)

                            out_name = input_name.replace(".ccsdt", ".out")
                            sub_name = input_name.replace(".ccsdt", ".sub")

                            #Load template and make substitutions
                            template_path = f"/path/to/templates/{args.program}.sub"
                            if not os.path.exists(template_path):
                                print(f"Template not found: {template_path}")
                                continue

                            with open(template_path, "r") as tf:
                                template = tf.read()

                            substitutions = {
                                "DIRECTORY": os.getcwd(),
                                "INPUT": input_name,
                                "OUTPUT": out_name,
                            }
                            for key, val in substitutions.items():
                                template = template.replace(key, val)

                            with open(sub_name, "w") as sf:
                                sf.write(template)

                            #Build sbatch command
                            sbatch_cmd = (
                                f"sbatch -p {args.partition} -N {args.nodes} "
                                f"-n {args.ntasks} --mem={args.memory} -t {args.time} {sub_name}"
                            )

                            #Job throttling
                            while current_npostedjobs() >= args.maxjobs:
                                time.sleep(30)

                            print(f"Submitting {input_name} at {time.ctime()}")
                            subprocess.run(sbatch_cmd, shell=True)
                            time.sleep(60)

print("All jobs submitted.")

