import subprocess
import sys

# Runs the entire script using your current Python environment
for n in range(5):
    subprocess.run([sys.executable, r"C:\Users\dculp\OneDrive\Documents\GitHub\orca_core\MyOwnScripts\RealProject\BlockPinch.py"], check=True)
    input("Press Enter to continue...")
    n += 1