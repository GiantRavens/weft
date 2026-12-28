"""finish.py BOOK [--work W]: rebuild a book from its batches and run every mechanical check: build_curated, build_sense, weft draft,
weft check, weft build, sensors (audit/sensors.txt). Safe to run again. Stops at the first failure."""
import subprocess
from llib import *
work, book, _ = args()
def run(*c, out=None):
    print("$", " ".join(str(x) for x in c), flush=True); r = subprocess.run([str(x) for x in c], cwd=REPO, capture_output=True, text=True)
    if out: out.write_text(r.stdout)
    print("   " + "\n   ".join((r.stdout + r.stderr).strip().splitlines()[-(30 if r.returncode else 6):]))
    if r.returncode: sys.exit(f"stopped: {c}")
    return r.stdout
py = lambda s: run(sys.executable, HERE / s, book, "--work", work, **({"out": bdir(work, book) / "audit/sensors.txt"} if s == "sensors.py" else {}))
py("build_curated.py"); py("build_sense.py")
o = yaml.safe_load(run("uv", "run", "weft", "draft", work)); print("   failures:", o["failures"], "counts:", o["counts"])
o = yaml.safe_load(run("uv", "run", "weft", "check", work)); print("   ok:", o["ok"], "problems:", o["problems"], "warnings:", o["warnings"])
if not o["ok"]: sys.exit("weft check is not ok")
run("uv", "run", "weft", "build", work); py("sensors.py"); print("OK: read audit/sensors.txt")
