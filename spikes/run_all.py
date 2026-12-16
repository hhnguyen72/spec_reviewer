"""Run both spikes at the same time and give one verdict.

Run:  python spikes/run_all.py          (18 short live calls on the Pro login)
"""
import os
import subprocess
import sys
import threading
import time
from pathlib import Path

SPIKES = {"Spike 1": "spike_cli.py", "Spike 2": "spike_roles.py"}
HERE = Path(__file__).parent


def show(name, proc, verdicts):
    """Print a spike's lines as they arrive, marked with its name."""
    for line in proc.stdout:
        line = line.rstrip()
        if line.startswith("VERDICT:"):
            verdicts[name] = line.split()[1]
        if line:
            print(f"[{name}] {line}", flush=True)
    proc.wait()


def main():
    start, verdicts, threads = time.monotonic(), {}, []
    env = {**os.environ, "PYTHONIOENCODING": "utf-8"}
    for name, script in SPIKES.items():
        proc = subprocess.Popen([sys.executable, "-u", str(HERE / script)], env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                text=True, encoding="utf-8", errors="replace")
        thread = threading.Thread(target=show, args=(name, proc, verdicts))
        thread.start()
        threads.append((name, proc, thread))
    for _, _, thread in threads:
        thread.join()

    print()
    for name, proc, _ in threads:
        # A spike that stops before its verdict must not look like a pass.
        print(f"{name}: {verdicts.get(name, 'DID NOT FINISH')}")
    ok = all(verdicts.get(name) == "PASS" and proc.returncode == 0 for name, proc, _ in threads)
    print(f"BOTH SPIKES: {'PASS' if ok else 'NOT PASSED'}   ({time.monotonic() - start:.0f} seconds)")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
