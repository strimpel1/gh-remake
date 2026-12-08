"""Episode 11 capture session (a signature scan from your own C++ program). Raw captures: lab/shots/ep11.

    python ep11_cap.py con trainer 60 24 900 0        # a classic console (prompt "lab> ") in episode 11's lab folder
    python ep11_cap.py findme 1 0 0                   # episode 8's findme.exe, build 1 (or 2), in its own console
    python ep11_cap.py type trainer "trainer.exe findme.exe"
    python ep11_cap.py keys findme "hh"               # keys typed into a console window
    python ep11_cap.py hot F8                         # a hotkey for the trainer (held 0.3 s), F8 or END
    python ep11_cap.py shot trainer name              # screenshot of a console's client area
    python ep11_cap.py game / gkeys "2" / gcmd "quit" / fire 2.5 / truth / stop
    python ep11_cap.py rec name x y w h "<steps>"     # record a screen rectangle while running steps (see ep10_cap.py)

Thin layer over ep10_cap.py / ep09_cap.py (same consoles, same game start, same keyboard-layout fix). Everything it
drives is our own console programs and our own offline AssaultCube. Hold the screen lock
(lab/lock.py acquire screen ep11) while it runs.
"""
import os
import subprocess
import sys
import time

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import ep10_cap as c10  # noqa: E402
import ep09_cap as c9  # noqa: E402
import ep06_cap as e  # noqa: E402

e.RAW = os.path.join(D, "shots", "ep11")
os.makedirs(e.RAW, exist_ok=True)
c9.STATE = os.path.join(e.RAW, "state.json")
c9.LAB = os.path.abspath(os.path.join(D, "..", "videos", "ep11-signature-scan-in-cpp", "lab"))


def findme(build="1", x="0", y="0"):
    """findme.exe (build 1 or 2) in its own classic console, Consolas like the trainer's, placed at x, y."""
    subprocess.run(["taskkill", "/F", "/IM", "findme.exe"], capture_output=True)
    time.sleep(0.5)
    p = subprocess.Popen(["conhost.exe", os.path.join(c9.LAB, f"build{build}", "findme.exe")], cwd=c9.LAB)
    time.sleep(1.5)
    kids = [pid for pid, exe in c9.children(p.pid) if exe.lower() == "findme.exe"]
    print("font", c9.font(kids[0]))
    time.sleep(0.5)
    hwnd = e.capture.find("Find Me")
    c9.place(hwnd, int(x), int(y))
    c9.st(findme=hwnd, findme_pid=kids[0])
    print("findme", hwnd, e.capture.rect(hwnd), e.capture.rect(hwnd, client=True))


def stop():
    c10.stop()
    for exe in ("findme.exe", "trainer_chunks.exe"):
        subprocess.run(["taskkill", "/F", "/IM", exe], capture_output=True)


def rec(*a):
    c10.e.RAW = e.RAW
    c10.rec(*a)


def truth():
    t = c10.truth()
    e.RAW = os.path.join(D, "shots", "ep11")      # ep10_cap.truth points it back at ep10
    return t


FUN = dict(c10.FUN, findme=findme, stop=stop, rec=rec, truth=truth)

if __name__ == "__main__":
    FUN[sys.argv[1]](*sys.argv[2:])
