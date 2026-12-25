"""One command for the whole ML part: download, prepare, train, evaluate.

backend\\.venv\\Scripts\\python ml\\run_all.py
"""

import subprocess
import sys
import time
from pathlib import Path

SRC = Path(__file__).parent / "src"

for step in ("download", "prepare", "train", "evaluate", "side_experiments"):
    began = time.perf_counter()
    print(f"\n=== {step} ===", flush=True)
    subprocess.run([sys.executable, str(SRC / f"{step}.py")], check=True)
    print(f"({time.perf_counter() - began:.0f} s)", flush=True)
