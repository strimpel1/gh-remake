"""Episode 10 (code-along) runs: Target, the game, the trainer's consoles, hotkeys, and recordings of them.
Raw captures: lab/shots/ep10v2. Visual Studio itself is driven by ep10_vs.py.

    python ep10_session.py target [x y]            # episode 10's Target (lab/target.exe) in its own console, big font
    python ep10_session.py game                    # AssaultCube 1.3.0.2 offline (ep07_run_ac.sh); refuses if one is running
    python ep10_session.py con <name> <cwd> [x y cols lines]   # a cmd console (plain prompt) in cwd
    python ep10_session.py f5 [x y]                # Ctrl+F5 in our Visual Studio: the new Windows Terminal window, placed
    python ep10_session.py rec <name> <x,y,w,h> "<steps>"      # record a rectangle while running steps (see do())
    python ep10_session.py shot <name> <x,y,w,h>
    python ep10_session.py truth                   # the game's player, weapon, magazine and code bytes (lab/peek style)
    python ep10_session.py stop                    # ends ONLY what this script started, by process id

Input (owner rule 2026-12-14): keys for Target and the cmd prompts are written into their own console input buffers
(ep10_input.conin: no keyboard, no focus needed); Visual Studio is driven only by automation (ep10_vs.py); the
trainer's hotkeys and the game's keys are real key presses, sent only after GetForegroundWindow() is checked to be one
of OUR windows (handle and process id) before every key. If it is not, the take stops; focus is never forced back.

Nothing is ended by image name: lab/ep09_cap.py and ep07_cap.py kill target.exe / ac_client.exe by name, and are
used here only for helpers that do not. Hold the screen lock (lab/lock.py acquire screen ep10-write-it-back).
"""
import ctypes
import json
import os
import subprocess
import sys
import time

import win32gui
import win32process

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
sys.path.insert(0, os.path.join(D, "..", "videos", "tools"))
import capture  # noqa: E402
import ep10_input as I  # noqa: E402


def _vs_front():
    import ep10_vs
    ep10_vs.front()


I.FALLBACK[0] = _vs_front
import ep06_cap as e  # noqa: E402
import ep09_cap as c9  # noqa: E402  (children(), font(), place(), gkeys(); importing ends nothing)

RAW = os.path.join(D, "shots", "ep10v2")
os.makedirs(RAW, exist_ok=True)
e.RAW = RAW
STATE = os.path.join(RAW, "session.json")
LAB10 = os.path.abspath(os.path.join(D, "..", "videos", "ep10-write-it-back", "lab"))
ENV = {k: v for k, v in os.environ.items() if k.lower() != "nodefaultcurrentdirectoryinexepath"}
u = ctypes.windll.user32
VKS = {"F6": 0x75, "F7": 0x76, "F8": 0x77, "END": 0x23}



def _font(*a, **kw):
    """ep09_cap.font, then back to our parent's console: font() frees ours, and without a console every console
    program we start next (ffmpeg, tasklist) gets a new one, which Windows Terminal shows as a window."""
    try:
        return c9.font(*a, **kw)
    finally:
        ctypes.windll.kernel32.AttachConsole(ctypes.c_uint32(-1).value)

def st(**kw):
    d = json.load(open(STATE)) if os.path.exists(STATE) else {}
    if kw:
        d.update(kw)
        json.dump(d, open(STATE, "w"), indent=1)
    return d


def remember(key, pid):
    d = st()
    pids = d.get("pids", [])
    pids.append(pid)
    st(pids=pids, **{key: pid})


def pids_of(image):
    out = subprocess.run(["tasklist", "/FI", f"IMAGENAME eq {image}", "/FO", "CSV", "/NH"], capture_output=True, text=True, creationflags=0x08000000).stdout
    return {int(l.split('","')[1]) for l in out.splitlines() if l.startswith('"')}


def win_of_pid(pid, cls=None):
    hits = []

    def cb(h, _):
        if win32gui.IsWindowVisible(h):
            _, p = win32process.GetWindowThreadProcessId(h)
            if p == pid and (cls is None or win32gui.GetClassName(h) == cls):
                hits.append(h)
    win32gui.EnumWindows(cb, None)
    return hits


def mine():
    """{hwnd: pid} of every window this session started and that is still open."""
    d = st()
    out = {}
    for key in ("target_hwnd", "wt_hwnd", "dev_hwnd", "con_hwnd", "game_hwnd"):
        h = d.get(key)
        if h and win32gui.IsWindow(h):
            p = d.get(key[:-5] + "_wpid")
            if p and I.pid_of(h) == p:
                out[h] = p
    return out


def own(key, h):
    """Remember one of our windows with its process id."""
    st(**{key + "_hwnd": h, key + "_wpid": I.pid_of(h)})


def gwin():
    h = st().get("game_hwnd")
    if not h or not win32gui.IsWindow(h):
        raise SystemExit("no game window of ours")
    return h


def target(x="0", y="0", fy="28"):
    """lab/target.exe in a classic console. Its title is 'Target' (SetConsoleTitle), so no path is on screen."""
    p = subprocess.Popen(["conhost.exe", os.path.join(LAB10, "target.exe")], cwd=LAB10)
    time.sleep(1.5)
    kids = [pid for pid, exe in c9.children(p.pid) if exe.lower() == "target.exe"]
    remember("conhost_target", p.pid)
    remember("target", kids[0])
    print("font", _font(kids[0], int(fy)))
    time.sleep(0.8)
    h = None
    for q in (p.pid, kids[0]):
        hs = win_of_pid(q, "ConsoleWindowClass")
        if hs:
            h = hs[0]
            break
    if not h:
        h = capture.find("Target")
    place(h, int(x), int(y), 760, 530)       # all of Target's screen, nothing scrolled out (font 28)
    own("target", h)
    print("target pid", kids[0], h, capture.rect(h), "client", capture.rect(h, client=True))


def game():
    if pids_of("ac_client.exe"):
        sys.exit("an AssaultCube is already running: not ours, not touched")
    subprocess.Popen([r"C:\Program Files\Git\bin\bash.exe", os.path.join(D, "ep07_run_ac.sh")], creationflags=0x08000000)
    for _ in range(60):
        time.sleep(0.5)
        if pids_of("ac_client.exe") and any("AssaultCube" in t for _, t in capture.windows()):
            break
    gp = sorted(pids_of("ac_client.exe"))[0]
    remember("game", gp)
    time.sleep(8)
    g = [h for h in win_of_pid(gp) if "AssaultCube" in win32gui.GetWindowText(h)][0]
    own("game", g)
    I.front(g)
    I.key(0x1B, mine(), "Esc in the game")
    time.sleep(0.8)
    win32gui.MoveWindow(g, -9, 0, 1602, 940, True)
    time.sleep(0.5)
    print("game", st()["game"], capture.rect(g))
    truth()


def con(name, cwd, x="1000", y="0", cols="60", lines="22", fy="28"):
    p = subprocess.Popen(["conhost.exe", "cmd.exe", "/k", f"mode con: cols={cols} lines={lines}& title {name}& cls"], cwd=cwd, env=ENV)
    time.sleep(1.5)
    kids = [pid for pid, exe in c9.children(p.pid) if exe.lower() == "cmd.exe"]
    remember("conhost_" + name, p.pid)
    remember(name, kids[0])
    print("font", _font(kids[0], int(fy)))
    time.sleep(0.5)
    hs = win_of_pid(p.pid, "ConsoleWindowClass") or win_of_pid(kids[0], "ConsoleWindowClass")
    h = hs[0] if hs else capture.find(name)
    c9.place(h, int(x), int(y))
    own(name, h)
    print(name, kids[0], h, capture.rect(h), "client", capture.rect(h, client=True))


def wt_windows():
    out = []

    def cb(h, _):
        if win32gui.IsWindowVisible(h) and win32gui.GetClassName(h) == "CASCADIA_HOSTING_WINDOW_CLASS":
            out.append(h)
    win32gui.EnumWindows(cb, None)
    return out


def f5(x="960", y="120", w="940", h="860", zoom="3"):
    """Ctrl+F5 in our Visual Studio; the new Windows Terminal window is placed and its text made bigger."""
    import ep10_vs as v
    before = set(wt_windows())
    tbefore = pids_of("trainer.exe")
    v.park()
    v.combo("ctrl+f5")                      # Debug.StartWithoutDebugging through automation: no keys
    new = []
    for _ in range(160):
        time.sleep(0.25)
        new = [hh for hh in wt_windows() if hh not in before]
        if new:
            break
    if not new:
        sys.exit("no new terminal window")
    time.sleep(1.0)
    hw = new[0]
    for p in pids_of("trainer.exe") - tbefore:
        remember("trainer", p)
    own("wt", hw)
    place(hw, int(x), int(y), int(w), int(h))
    # a new terminal comes up in front by itself; if it did not, nothing is forced: key() below stops the take
    for _ in range(int(zoom)):              # Ctrl+= (bigger text), only while this terminal window has focus
        I.key(0xBB, {hw: I.pid_of(hw)}, "Ctrl+= in the trainer's terminal", mods=(0x11,))
        time.sleep(0.15)
    print("terminal", hw, capture.rect(hw), "trainer pids", st().get("trainer"))


def place(hwnd, x, y, w, h):
    win32gui.MoveWindow(hwnd, x, y, w, h, True)
    time.sleep(0.4)
    vx, vy, vw, vh = capture.rect(hwnd)
    l, t, r, b = win32gui.GetWindowRect(hwnd)
    win32gui.MoveWindow(hwnd, x + (l - vx), y + (t - vy), w + (r - l - vw), h + (b - t - vh), True)
    time.sleep(0.4)


def hot(name, hold="0.3"):
    """A hotkey held long enough for the trainer's 100 ms GetAsyncKeyState loop to see it."""
    vk = VKS[name.upper()]
    I.key(vk, mine(), "hotkey " + name, hold=float(hold), ext=(vk == 0x23))


def fire(secs="1"):
    from pywinauto import mouse
    g = gwin()
    I.guard({g: I.pid_of(g)}, "firing (mouse press in the game)")
    x, y, w, h = capture.rect(g)
    p = (x + w // 2, y + h // 2 - 100)
    mouse.press(coords=p)
    time.sleep(float(secs))
    mouse.release(coords=p)


def keys(pid_key, ks, gap="0.8"):
    """Single keys into one of our consoles (Target reads them with _getch), through its input buffer."""
    for ch in ks:
        I.conin(st()[pid_key], ch, enter=False)
        time.sleep(float(gap))


def gkeys(text, hold="0.06"):
    """lab/ep09_cap.gkeys with the focus check before every key: US-layout virtual keys into OUR game window only."""
    g = gwin()
    allowed = {g: I.pid_of(g)}
    hkl = u.LoadKeyboardLayoutW("00000409", 0)
    I.guard(allowed, "game keys")
    u.PostMessageW(g, 0x0050, 0, hkl)          # WM_INPUTLANGCHANGEREQUEST to the game window only
    time.sleep(0.4)
    for ch in text:
        if ch == "|":                          # "|" stands for Enter
            vk, shift = 0x0D, False
        else:
            r = u.VkKeyScanExW(ord(ch), hkl)
            vk, shift = r & 0xFF, bool(r & 0x100)
            if ch.isalpha() and u.GetKeyState(0x14) & 1:
                shift = not shift              # Caps Lock is on (the owner's setting, left as it is)
        I.key(vk, allowed, f"game key {ch!r}", hold=float(hold), mods=(0x10,) if shift else ())


def gcmd(text, wait="1"):
    gkeys("/")
    time.sleep(0.5)
    gkeys(text + "|")
    time.sleep(float(wait))


def do(s):
    """w:<s>  hot:F7  fire:<s>  gk:<game keys>  gcmd:<cmd_with_underscores>  tk:<keys into Target>
       front:<target|game|wt|vs>  f5  type:<console>:<text, ~ for a space>  mark:<label>"""
    op, _, arg = s.partition(":")
    if op == "w":
        time.sleep(float(arg))
    elif op == "hot":
        hot(arg)
    elif op == "fire":
        fire(arg)
    elif op == "gk":
        gkeys(arg)
    elif op == "gcmd":
        gcmd(arg.replace("_", " "), "0.5")
    elif op == "tk":
        keys("target", arg, "0.7")
    elif op == "front":                      # inside a take: only from one of our windows to another
        import ep10_vs as v
        allowed = dict(mine())
        allowed[v.hwnd()] = st_vs_pid()
        h = v.hwnd() if arg == "vs" else st()[arg + "_hwnd"]
        I.front(h, allowed_now=allowed)
    elif op == "f5":
        f5()
    elif op == "type":
        name, text = arg.split(":", 1)
        I.conin(st()[name], text.replace("~", " "), cps=12.0, enter=True)    # ~ = space (file names have _)


def st_vs_pid():
    import ep10_vs as v
    return v.st()["vs_pid"]


def rects_now():
    """Where every window of the session is right now (client areas, screen pixels), for prep_clips.py."""
    out = {}
    d = st()
    for key in ("target_hwnd", "wt_hwnd", "dev_hwnd", "con_hwnd"):
        h = d.get(key)
        if h and win32gui.IsWindow(h) and win32gui.IsWindowVisible(h):
            out[key[:-5]] = capture.rect(h, client=True)
            out[key[:-5] + "_frame"] = capture.rect(h)
    g = d.get("game_hwnd")
    if g and win32gui.IsWindow(g):
        out["game"] = capture.rect(g, client=True)
    return out


def rec(name, rect, steps):
    x, y, w, h = map(int, rect.split(","))
    json.dump({"rec": [x, y, w, h], "windows": rects_now()}, open(os.path.join(RAW, name + ".rects.json"), "w"), indent=1)
    log = []
    with e.Rec(name, x, y, w, h) as r:
        for s in steps.split():
            log.append(f"{time.time() - r.t0:7.2f} {s}")
            do(s)
            log[-1] += f"   (done {time.time() - r.t0:.2f})"
            if s == "f5":
                json.dump({"rec": [x, y, w, h], "windows": rects_now()}, open(os.path.join(RAW, name + ".rects.json"), "w"), indent=1)
        time.sleep(1.0)
    open(os.path.join(RAW, name + ".steps.txt"), "w").write("\n".join(log) + "\n")
    print("\n".join(log))


def shot(name, rect):
    x, y, w, h = map(int, rect.split(","))
    capture.grab(x, y, w, h, os.path.join(RAW, name + ".png"))


def truth():
    """The game's numbers from its memory (the same reads as lab/peek.py), for checking what the trainer prints."""
    import ep07_cap as c7
    e.RAW = RAW
    t = c7.truth()
    w = c7.u32(int(t["player"], 16) + 0x364)
    t["weapon"] = "%08X" % w
    t["weapon+14"] = "%08X" % c7.u32(w + 0x14)
    print(json.dumps(t))
    return t


def kill(key):
    pid = st().get(key)
    if pid:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True, creationflags=0x08000000)
        print("ended", key, pid)


def stop():
    for pid in reversed(st().get("pids", [])):
        r = subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True, text=True, creationflags=0x08000000)
        print(pid, (r.stdout or r.stderr).strip()[:80])
    st(pids=[])


FUN = dict(mine=lambda: print(mine()), gkeys=gkeys, gcmd=gcmd, keys=keys, rects=lambda: print(json.dumps(rects_now(), indent=1)), target=target, game=game, con=con, f5=f5, rec=rec, shot=shot, truth=truth, hot=hot, fire=fire, do=do, kill=kill,
           stop=stop)

if __name__ == "__main__":
    FUN[sys.argv[1]](*sys.argv[2:])
