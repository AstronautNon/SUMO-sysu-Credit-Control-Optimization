"""Run and check the committed baseline with SUMO on PATH."""
import os
from pathlib import Path
import subprocess
import sys

os.chdir(Path(__file__).resolve().parent)
Path("work").mkdir(exist_ok=True)
subprocess.run([
    "sumo", "-c", "upload/T.sumocfg", "--no-step-log",
    "--duration-log.statistics", "--tripinfo-output", "work/trips.xml",
    "--fcd-output", "work/trace.xml", "--collision.check-junctions",
    "--collision-output", "work/collisions.xml"
], check=True)
subprocess.run([sys.executable, "verify.py"], check=True)
