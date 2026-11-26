import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path


project = Path(__file__).resolve().parent
inbox = project / "inbox"
inbox.mkdir(exist_ok=True)
log_path = project / "sales_runs.log"

processed = {}
print(f"Watching {inbox}. Press Ctrl+C to stop.", flush=True)

try:
    while True:
        for sales_file in sorted(inbox.glob("*.csv")):
            if sales_file.stem.endswith(("_validated", "_summary")):
                continue

            try:
                modified = sales_file.stat().st_mtime_ns
            except FileNotFoundError:
                continue

            if processed.get(sales_file) == modified:
                continue

            print(f"\nProcessing {sales_file.name}...", flush=True)
            result = subprocess.run(
                [sys.executable, str(project / "sales_pipeline.py"), str(sales_file)],
                cwd=project,
            )
            processed[sales_file] = modified

            status = "SUCCESS" if result.returncode == 0 else "FAILED"
            timestamp = datetime.now().isoformat(sep=" ", timespec="seconds")
            with log_path.open("a", encoding="utf-8") as log:
                log.write(f"{timestamp} | {status} | {sales_file.name}\n")

            if result.returncode != 0:
                print("Processing failed. Fix and save the CSV to try again.")

        time.sleep(3)
except KeyboardInterrupt:
    print("\nWatcher stopped.")