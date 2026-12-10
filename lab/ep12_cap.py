"""Episode 12 capture session (a trainer you can leave running). Raw captures: lab/shots/ep12.

    python ep12_cap.py con trainer 64 22 1600 0       # a classic console (prompt "lab> ") in episode 12's lab folder
    python ep12_cap.py target 0 0                     # the practice target.exe in its own console (title exactly "Target")
    python ep12_cap.py type trainer "trainer.exe target.exe"
    python ep12_cap.py keys target "fff"              # keys typed into a console window
    python ep12_cap.py hot F8                         # a hotkey for the trainer (held 0.3 s): F6, F7, F8 or END
    python ep12_cap.py closex trainer                 # the mouse goes to the window's X and clicks it
    python ep12_cap.py shot trainer name              # screenshot of a console's client area
    python ep12_cap.py game / gkeys "r" / gcmd "quit" / fire 2.5 / truth / stop
    python ep12_cap.py rec name x y w h "<steps>"     # record a screen rectangle while running steps:
        w:1  hot:F8  fire:2.5  gk:r  keys:target:ff  front:game  x:trainer  t:peek:peek.exe~ac_client.exe~C73EF~6  mark:x
        (t: types a line into a console, ~ stands for a space)

Thin layer over ep10_cap.py / ep09_cap.py (same consoles, same game start, same keyboard-layout fix). Everything it
drives is our own console programs and our own offline AssaultCube. It never touches Cheat Engine. Hold the screen
lock (lab/lock.py acquire screen ep12) while it runs.
"""
import ctypes
import os
import subprocess
import sys
import time

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import ep10_cap as c10  # noqa: E402
import ep09_cap as c9  # noqa: E402
import ep06_cap as e  # noqa: E402
import win32gui  # noqa: E402

e.RAW = os.path.join(D, "shots", "ep12")
os.makedirs(e.RAW, exist_ok=True)
c9.STATE = os.path.join(e.RAW, "state.json")
c9.LAB = os.path.abspath(os.path.join(D, "..", "videos", "ep12-a-trainer-worth-keeping", "lab"))
c10.VK["F6"] = 0x75


def exact(title):
    hits = [h for h, t in e.capture.windows() if t == title]
    if not hits:
        sys.exit(f'no window titled exactly "{title}"')
    return hits[0]


def target(x="0", y="0"):
    """target.exe in its own classic console, found by its exact title (a console running "trainer.exe target.exe"
    has target.exe in its title too)."""
    subprocess.run(["taskkill", "/F", "/IM", "target.exe"], capture_output=True)
    time.sleep(0.5)
    p = subprocess.Popen(["conhost.exe", os.path.join(c9.LAB, "target.exe")], cwd=c9.LAB)
    time.sleep(1.5)
    kids = [pid for pid, exe in c9.children(p.pid) if exe.lower() == "target.exe"]
    print("font", c9.font(kids[0]))
    time.sleep(0.5)
    hwnd = exact("Target")
    c9.place(hwnd, int(x), int(y))
    c9.st(target=hwnd, target_pid=kids[0])
    print("target", hwnd, e.capture.rect(hwnd), e.capture.rect(hwnd, client=True))


def xpos(name):
    """Screen point of the close button (the X) of a console window: the top right corner of its visible frame."""
    x, y, w, h = e.capture.rect(c9.hw(name))
    cy = y + (e.capture.rect(c9.hw(name), client=True)[1] - y) // 2
    return x + w - 26, cy


def closex(name):
    e.capture.front(c9.hw(name))       # the game holds the mouse while it has the focus: Alt-tab out first
    px, py = xpos(name)
    e.glide(px, py, 0.6)
    time.sleep(0.4)
    from pywinauto import mouse
    mouse.click(coords=(px, py))
    time.sleep(0.3)


def conc(name, cols="64", lines="22", x="900", y="0"):
    """con(), but the console's processes process Ctrl+C normally, like a viewer's cmd: this shell starts its children
    with Ctrl+C ignored, and that attribute is inherited (SetConsoleCtrlHandler(NULL, FALSE) puts it back)."""
    ctypes.windll.kernel32.SetConsoleCtrlHandler(None, False)
    old = c9.st().get(name)                 # the console this name had before: close it, or it shows through later
    if old and win32gui.IsWindow(old):
        win32gui.PostMessage(old, 0x0010, 0, 0)     # WM_CLOSE
        time.sleep(1.0)
    c9.con(name, cols, lines, x, y)


def ctrlkey(name, key="c"):
    """Ctrl+C typed into a console window (real key presses)."""
    e.capture.front(c9.hw(name))
    time.sleep(0.3)
    u = ctypes.windll.user32
    vk = ord(key.upper())
    u.keybd_event(0x11, 0x1D, 0, 0)
    time.sleep(0.05)
    u.keybd_event(vk, u.MapVirtualKeyW(vk, 0), 0, 0)
    time.sleep(0.1)
    u.keybd_event(vk, u.MapVirtualKeyW(vk, 0), 2, 0)
    time.sleep(0.05)
    u.keybd_event(0x11, 0x1D, 2, 0)


def stop():
    c9.stop()
    for exe in ("trainer.exe", "trainer_ep10.exe", "peek.exe"):
        subprocess.run(["taskkill", "/F", "/IM", exe], capture_output=True)
    for n in ("trainer", "trainer2", "peek"):
        pid = c9.st().get(n + "_pid")
        if pid:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
    print("stopped")


def truth():
    t = c10.truth()
    e.RAW = os.path.join(D, "shots", "ep12")      # ep10_cap.truth points it back at ep10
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
                c10.hot(arg)
            elif op == "fire":
                c10.fire(arg)
            elif op == "gk":
                c9.gkeys(arg)
            elif op == "keys":
                win, ks = arg.split(":", 1)
                c9.keys(win, ks, "0.6")
            elif op == "front":
                e.capture.front(c9.hw(arg))
            elif op == "x":
                closex(arg)
            elif op == "t":
                win, text = arg.split(":", 1)
                c9.type_(win, text.replace("~", " "))
            elif op == "gr":                    # R (reload) to the game in front, without a focus change
                u = ctypes.windll.user32
                u.keybd_event(0x52, 0x13, 0, 0)
                time.sleep(0.08)
                u.keybd_event(0x52, 0x13, 2, 0)
            elif op == "mark":
                pass
            log[-1] += f"   (done {time.time() - r.t0:.2f})"
        time.sleep(1.0)
    open(os.path.join(e.RAW, name + ".steps.txt"), "w").write("\n".join(log) + "\n")
    print("\n".join(log))


FUN = dict(c10.FUN, conc=conc, ctrlkey=ctrlkey, front=lambda n: e.capture.front(c9.hw(n)), target=target, closex=closex, xpos=lambda n: print(xpos(n)), stop=stop, truth=truth, rec=rec)

if __name__ == "__main__":
    FUN[sys.argv[1]](*sys.argv[2:])
