"""Waits until nobody holds the screen lock, then takes it for ep10. Never takes over someone else's lock."""
import json, time
from pathlib import Path
f = Path(__file__).resolve().parent / "locks" / "screen.lock"
while True:
    try:
        with open(f, "x") as fh:
            fh.write(json.dumps({"owner": "ep10-write-it-back", "t": time.time()}))
        print("acquired", time.strftime("%H:%M:%S"))
        break
    except FileExistsError:
        time.sleep(3)
