"""finish.py BOOK [--work W]: rebuild a book from its batches and run every mechanical check. Safe to run again.

check_spec over every batch, build_curated, build_sense, weft draft, weft check, weft build, unchanged.py compare,
sensors (written to audit/sensors.txt). Stops at the first failure. Then: mkaudit.py for the audits, or the test."""
import subprocess, sys
from hlib import *
work, book, _ = args()
def run(*c, out=None):
    print("$", " ".join(str(x) for x in c), flush=True)
    r = subprocess.run([str(x) for x in c], cwd=REPO, capture_output=True, text=True)
    if out: out.write_text(r.stdout)
    tail = (r.stdout + r.stderr).strip().splitlines()
    print("   " + "\n   ".join(tail[-(14 if r.returncode else 3):]))
    if r.returncode: sys.exit(f"stopped: {c}")
    return r.stdout
py = lambda s, *a: (sys.executable, HERE / s, *a)
W = ("--work", work)
for b in batches(work, book): run(*py("check_spec.py", book, b["batch"], *W))
run(*py("build_curated.py", book, *W)); run(*py("build_sense.py", book, *W))
o = yaml.safe_load(run("uv", "run", "weft", "draft", work)); print("   failures:", o["failures"], "counts:", o["counts"])
o = yaml.safe_load(run("uv", "run", "weft", "check", work)); print("   ok:", o["ok"], "problems:", o["problems"], "warnings:", o["warnings"])
if not o["ok"]: sys.exit("weft check is not ok")
run("uv", "run", "weft", "build", work)
run(*py("unchanged.py", book, "compare", *W))
run(*py("sensors.py", book, *W), out=bdir(work, book) / "audit" / "sensors.txt")
print("OK: read audit/sensors.txt")
