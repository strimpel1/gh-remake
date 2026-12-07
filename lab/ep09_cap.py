"""Episode 9 capture session (your own memory reader in C++). Raw captures: lab/shots/ep09.

    python ep09_cap.py con reader 46 24 1590 0      # a classic console (cmd, prompt "lab> ") in the episode's lab folder
    python ep09_cap.py target 0 0                   # the practice target target.exe in its own console
    python ep09_cap.py type reader "reader.exe target.exe"   # type a line into a console (Enter at the end)
    python ep09_cap.py keys target "hff"            # press keys in a console, one at a time
    python ep09_cap.py shot reader name             # screenshot of a console's client area (no title bar)
    python ep09_cap.py game                         # AssaultCube 1.3.0.2 offline (lab/ep07_run_ac.sh), placed at the left
    python ep09_cap.py stop

Thin layer over ep06_cap.py / ep07_cap.py. Everything it drives is our own console programs and our own offline
AssaultCube. The console prompt is set to "lab> " and the title bar is cropped away, so no local path or user name is
ever on screen. Hold the screen lock (lab/lock.py acquire screen ep09) while this runs.
"""
import ctypes
import json
import os
import subprocess
import sys
import time
from ctypes import wintypes

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import ep06_cap as e  # noqa: E402
import ep07_cap as c7  # noqa: E402  (imported first: it points e.RAW at ep07, set back below)
import win32gui  # noqa: E402

e.RAW = os.path.join(D, "shots", "ep09")
os.makedirs(e.RAW, exist_ok=True)
STATE = os.path.join(e.RAW, "state.json")
LAB = os.path.abspath(os.path.join(D, "..", "videos", "ep09-your-own-trainer", "lab"))
FONT_Y = 28
# A plain cmd environment (the agent shell sets NoDefaultCurrentDirectoryInExePath, a viewer's cmd does not).
ENV = {k: v for k, v in os.environ.items() if k.lower() != "nodefaultcurrentdirectoryinexepath"}


class FONT(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.ULONG), ("nFont", wintypes.DWORD), ("X", wintypes.SHORT), ("Y", wintypes.SHORT),
                ("FontFamily", wintypes.UINT), ("FontWeight", wintypes.UINT), ("FaceName", wintypes.WCHAR * 32)]


class PE(ctypes.Structure):
    _fields_ = [("dwSize", wintypes.DWORD), ("cntUsage", wintypes.DWORD), ("th32ProcessID", wintypes.DWORD),
                ("th32DefaultHeapID", ctypes.c_size_t), ("th32ModuleID", wintypes.DWORD), ("cntThreads", wintypes.DWORD),
                ("th32ParentProcessID", wintypes.DWORD), ("pcPriClassBase", ctypes.c_long), ("dwFlags", wintypes.DWORD),
                ("szExeFile", wintypes.WCHAR * 260)]


def st(**kw):
    d = json.load(open(STATE)) if os.path.exists(STATE) else {}
    if kw:
        d.update(kw)
        json.dump(d, open(STATE, "w"), indent=1)
    return d


def children(ppid):
    k = ctypes.windll.kernel32
    k.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
    snap = k.CreateToolhelp32Snapshot(2, 0)
    pe = PE()
    pe.dwSize = ctypes.sizeof(PE)
    out = []
    ok = k.Process32FirstW(snap, ctypes.byref(pe))
    while ok:
        if pe.th32ParentProcessID == ppid:
            out.append((pe.th32ProcessID, pe.szExeFile))
        ok = k.Process32NextW(snap, ctypes.byref(pe))
    k.CloseHandle(snap)
    return out


def font(pid, y=FONT_Y):
    k = ctypes.windll.kernel32
    k.FreeConsole()
    ok = False
    if k.AttachConsole(pid):
        h = k.CreateFileW("CONOUT$", 0xC0000000, 3, None, 3, 0, None)
        f = FONT()
        f.cbSize = ctypes.sizeof(FONT)
        f.Y, f.FontFamily, f.FontWeight, f.FaceName = y, 54, 400, "Consolas"
        ok = bool(k.SetCurrentConsoleFontEx(h, False, ctypes.byref(f)))
        k.CloseHandle(h)
        k.FreeConsole()
    return ok


def place(hwnd, x, y):
    l, t, r, b = win32gui.GetWindowRect(hwnd)
    win32gui.MoveWindow(hwnd, x, y, r - l, b - t, True)
    time.sleep(0.3)
    # Put the visible frame (not the invisible resize border) at x, y.
    vx, vy, _, _ = e.capture.rect(hwnd)
    win32gui.MoveWindow(hwnd, x + (x - vx), y + (y - vy), r - l, b - t, True)
    time.sleep(0.3)


def con(name, cols="46", lines="24", x="1590", y="0"):
    """A cmd console in the lab folder, prompt 'lab> ', titled <name>, Consolas, placed at x, y."""
    title = name.capitalize()
    p = subprocess.Popen(["conhost.exe", "cmd.exe", "/k",
                          f"prompt lab$G$S& mode con: cols={cols} lines={lines}& title {title}& cls"], cwd=LAB, env=ENV)
    time.sleep(1.5)
    kids = [pid for pid, exe in children(p.pid) if exe.lower() == "cmd.exe"]
    print("font", font(kids[0]))
    time.sleep(0.5)
    hwnd = e.capture.find(title)
    place(hwnd, int(x), int(y))
    st(**{name: hwnd, name + "_pid": kids[0]})
    print(name, hwnd, e.capture.rect(hwnd), e.capture.rect(hwnd, client=True))


def target(x="0", y="0"):
    subprocess.run(["taskkill", "/F", "/IM", "target.exe"], capture_output=True)
    time.sleep(0.5)
    p = subprocess.Popen(["conhost.exe", os.path.join(LAB, "target.exe")], cwd=LAB)
    time.sleep(1.5)
    kids = [pid for pid, exe in children(p.pid) if exe.lower() == "target.exe"]
    print("font", font(kids[0]))
    time.sleep(0.5)
    hwnd = e.capture.find("Target")
    place(hwnd, int(x), int(y))
    st(target=hwnd, target_pid=kids[0])
    print("target", hwnd, e.capture.rect(hwnd), e.capture.rect(hwnd, client=True))


def hw(name):
    return e.hwnd("game") if name == "game" else st()[name]


def type_(name, text, enter="1"):
    e.capture.front(hw(name))
    time.sleep(0.3)
    e.keys("".join("{%s}" % ch if ch in "+^%~(){}[]" else ch for ch in text), 0.05)
    if enter == "1":
        e.keys("{ENTER}")


def keys(name, ks, gap="0.8"):
    e.capture.front(hw(name))
    time.sleep(0.3)
    for ch in ks:
        e.keys(ch, 0.05)
        time.sleep(float(gap))


def ctrlc(name):
    """End the program running in that console. (Ctrl+C is ignored here: this shell starts its children with Ctrl+C
    disabled and they inherit it. In a viewer's own cmd, Ctrl+C quits the reader.)"""
    for pid, exe in children(st()[name + "_pid"]):
        subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)
        print("ended", exe, pid)
    time.sleep(0.5)


def shot(name, out):
    h = hw(name)
    e.capture.grab(*e.capture.rect(h, client=(name != "game")), os.path.join(e.RAW, out + ".png"))


def rects():
    for n in ("target", "reader", "game"):
        try:
            h = hw(n)
            print(n, "frame", e.capture.rect(h), "client", e.capture.rect(h, client=True))
        except Exception as ex:
            print(n, "-", ex)


def game():
    c7.game()


def gkeys(text, hold="0.06"):
    """Type into the game with US-layout scan codes, whatever the desktop's keyboard layout is (here: Hebrew, where
    '/' sits on the Q key). The game window is switched to the US layout first, so its console gets Latin letters."""
    u = ctypes.windll.user32
    hkl = u.LoadKeyboardLayoutW("00000409", 0)
    g = e.hwnd("game")
    e.capture.front(g)
    u.PostMessageW(g, 0x0050, 0, hkl)          # WM_INPUTLANGCHANGEREQUEST
    time.sleep(0.4)
    for ch in text:
        if ch == "|":                         # "|" stands for Enter
            vk, shift = 0x0D, False
        else:
            r = u.VkKeyScanExW(ord(ch), hkl)
            vk, shift = r & 0xFF, bool(r & 0x100)
        sc = u.MapVirtualKeyExW(vk, 0, hkl)
        if shift:
            u.keybd_event(0x10, 0x2A, 0, 0)
            time.sleep(0.02)
        u.keybd_event(vk, sc, 0, 0)
        time.sleep(float(hold))
        u.keybd_event(vk, sc, 2, 0)
        if shift:
            time.sleep(0.02)
            u.keybd_event(0x10, 0x2A, 2, 0)
        time.sleep(0.03)


def gcmd(text, wait="1"):
    """A command in the game's own console: '/' opens it, Enter runs it."""
    gkeys("/")
    time.sleep(0.5)
    gkeys(text + "|")
    time.sleep(float(wait))


def move(name, x, y):
    place(hw(name), int(x), int(y))
    print(name, e.capture.rect(hw(name)))


def stop():
    for exe in ("ac_client.exe", "target.exe", "reader.exe", "reader_mistake.exe"):
        subprocess.run(["taskkill", "/F", "/IM", exe], capture_output=True)
    for n in ("reader", "reader2"):
        pid = st().get(n + "_pid")
        if pid:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
    print("stopped")


FUN = {"con": con, "target": target, "type": type_, "keys": keys, "ctrlc": ctrlc, "shot": shot, "rects": rects,
       "game": game, "move": move, "gkeys": gkeys, "gcmd": gcmd, "stop": stop}

if __name__ == "__main__":
    FUN[sys.argv[1]](*sys.argv[2:])
