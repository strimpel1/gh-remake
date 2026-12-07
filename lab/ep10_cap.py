"""Episode 10 capture session (write memory from your own C++ program). Raw captures: lab/shots/ep10.

    python ep10_cap.py con trainer 60 24 1590 0       # a classic console (prompt "lab> ") in episode 10's lab folder
    python ep10_cap.py target 0 0                     # episode 10's practice target.exe in its own console
    python ep10_cap.py type trainer "trainer.exe target.exe"
    python ep10_cap.py keys target "fff"              # keys typed into a console window
    python ep10_cap.py hot F7                         # a hotkey for the trainer (held 0.3 s: GetAsyncKeyState polls)
    python ep10_cap.py shot trainer name              # screenshot of a console's client area
    python ep10_cap.py game / gkeys "2" / gcmd "quit" / fire 2.5 / truth / stop
    python ep10_cap.py rec name x y w h "<steps>"     # record a screen rectangle while running steps, e.g.
        "w:1 hot:F7 fire:2.5 w:1 gk:r keys:target:ff"   (w: wait, hot: hotkey, fire: hold the mouse in the game for
                                                        n seconds, gk: game keys, keys:<console>:<keys>, mark:<label>)

Thin layer over ep09_cap.py (same consoles, same game start, same keyboard-layout fix). Everything it drives is our own
console programs and our own offline AssaultCube. Hold the screen lock (lab/lock.py acquire screen ep10) while it runs.
Every step of a recording is logged with its time to <name>.steps.txt, to place narration against real events.
"""
import ctypes
import json
import os
import sys
import time

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import ep09_cap as c9  # noqa: E402
import ep06_cap as e  # noqa: E402
from pywinauto import mouse  # noqa: E402

e.RAW = os.path.join(D, "shots", "ep10")
os.makedirs(e.RAW, exist_ok=True)
c9.STATE = os.path.join(e.RAW, "state.json")
c9.LAB = os.path.abspath(os.path.join(D, "..", "videos", "ep10-write-it-back", "lab"))
VK = {"F7": 0x76, "F8": 0x77, "END": 0x23}


def hot(name, hold="0.3"):
    """Press and hold a hotkey so the trainer's GetAsyncKeyState loop (every 100 ms) sees it go down."""
    u = ctypes.windll.user32
    vk = VK[name.upper()]
    ext = 1 if vk == 0x23 else 0                  # End is an extended key
    sc = u.MapVirtualKeyW(vk, 0)
    u.keybd_event(vk, sc, ext, 0)
    time.sleep(float(hold))
    u.keybd_event(vk, sc, ext | 2, 0)


def fire(secs="1"):
    """Hold the left mouse button in the game for secs seconds (automatic fire)."""
    g = e.hwnd("game")
    if e.win32gui.GetForegroundWindow() != g:      # front() taps Alt, which releases the game's mouse grab: the
        e.capture.front(g)                          # next click then only grabs it again (prime with "fire:0.05")
    x, y, w, h = e.capture.rect(g)
    p = (x + w // 2, y + h // 2 - 100)
    mouse.press(coords=p)
    time.sleep(float(secs))
    mouse.release(coords=p)


def truth():
    import ep07_cap as c7
    t = c7.truth()
    w = c7.u32(int(t["player"], 16) + 0x364)
    t["weapon"] = "%08X" % w
    t["weapon+14"] = "%08X" % c7.u32(w + 0x14)
    print(json.dumps(t))
    e.RAW = os.path.join(D, "shots", "ep10")
    return t


def rec(name, x, y, w, h, steps):
    log = []
    with e.Rec(name, int(x), int(y), int(w), int(h)) as r:
        for s in steps.split():
            op, _, arg = s.partition(":")
            log.append(f"{time.time() - r.t0:7.2f} {s}")
            if op == "w":
                time.sleep(float(arg))
            elif op == "hot":
                hot(arg)
            elif op == "fire":
                fire(arg)
            elif op == "gk":
                c9.gkeys(arg)
            elif op == "keys":
                win, ks = arg.split(":", 1)
                c9.keys(win, ks, "0.6")
            elif op == "front":
                e.capture.front(c9.hw(arg))
            elif op == "gcmd":
                c9.gcmd(arg.replace("_", " "), "0.5")
            elif op == "mark":
                pass
            log[-1] += f"   (done {time.time() - r.t0:.2f})"
        time.sleep(1.0)
    open(os.path.join(e.RAW, name + ".steps.txt"), "w").write("\n".join(log) + "\n")
    print("\n".join(log))


def stop():
    c9.stop()
    import subprocess
    for exe in ("trainer.exe", "trainer_forgot.exe", "trainer_noprotect.exe"):
        subprocess.run(["taskkill", "/F", "/IM", exe], capture_output=True)
    for n in ("trainer", "trainer2"):
        pid = c9.st().get(n + "_pid")
        if pid:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)


FUN = dict(c9.FUN, hot=hot, fire=fire, truth=truth, rec=rec, stop=stop)

if __name__ == "__main__":
    FUN[sys.argv[1]](*sys.argv[2:])
