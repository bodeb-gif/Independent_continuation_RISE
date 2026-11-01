"""Wait for the initial pass, then complete pending units and audit the results."""
from pathlib import Path
import subprocess
import sys
import time

root=Path(__file__).resolve().parent
while not list(root.glob('preservation_audit_*.json')):
    time.sleep(10)
print('Initial pass ended; checking pending articles.',flush=True)
subprocess.run([sys.executable,'-u',str(root/'repair_pending.py'),'--run'],check=True)
subprocess.run([sys.executable,str(root/'audit.py')],check=True)
print('FINAL: all 215 article inventories saved and audited.',flush=True)
