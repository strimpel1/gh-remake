"""While ep10 holds the screen lock, refresh its time every 5 minutes, so lock.py never sees it as abandoned (45 min)
and takes it over mid-capture. Stops by itself as soon as the lock is released or belongs to someone else."""
import json, time
from pathlib import Path
f = Path(__file__).resolve().parent / "locks" / "screen.lock"
OWNER = "ep10-write-it-back"
while True:
    try:
        d = json.loads(f.read_text())
    except Exception:
        break
    if d.get("owner") != OWNER:
        break
    f.write_text(json.dumps({"owner": OWNER, "t": time.time()}))
    time.sleep(300)
print("keeplock: lock released or not ours; stopped", time.strftime("%H:%M:%S"))
