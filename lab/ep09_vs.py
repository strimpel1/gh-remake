"""Episode 9 (code-along) capture session: Visual Studio, Windows Terminal consoles and the Microsoft Learn pages.
Raw captures go to lab/shots/ep09v2 (PNG stills, MP4 recordings, and <name>.steps.txt with the time of every step).

    python ep09_vs.py vs                         # start an ISOLATED Visual Studio (devenv /RootSuffix GhRec): its own settings
                                                 # hive, no account signed in, no recent projects; editor options set for typing
    python ep09_vs.py opts                       # (re)apply the editor options to that instance
    python ep09_vs.py place                      # put Visual Studio's visible frame at 200,120, 1840 x 960
    python ep09_vs.py shot <name> [vs|con:<hwnd>|area:x,y,w,h]
    python ep09_vs.py type <file:chunk> <seconds> [rec-name]       # type a chunk of codealong.py (paced to last <seconds>)
    python ep09_vs.py line "<old>" "<new>" <seconds> [rec-name]    # retype one existing line
    python ep09_vs.py build [rec-name] | run | consoles | key <hwnd> <keys>
    python ep09_vs.py stopvs                     # close the isolated Visual Studio by its own process id

Typing is real keyboard input (SendInput, one character at a time, at a human pace). Automatic indenting, brace
completion, completion lists and formatting are switched off in the isolated instance, so the file holds exactly what
was typed (checked against codealong.py after every chunk). The caret is placed through Visual Studio's automation
interface (like a click on that line). Nothing here touches the owner's own Visual Studio settings or windows: the
isolated instance has its own settings, and it is closed by its process id, never by image name.
Hold the screen lock (lab/lock.py acquire screen ep09-your-own-trainer) while this runs.
"""
import ctypes
import json
import os
import random
import subprocess
import sys
import time
from ctypes import wintypes

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(D, "..", "videos", "tools"))
sys.path.insert(0, os.path.join(D, "..", "videos", "ep09-your-own-trainer"))
import capture  # noqa: E402  (sets per-monitor DPI awareness: every coordinate here is a physical pixel)
import codealong  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

RAW = os.path.join(D, "shots", "ep09v2")
os.makedirs(RAW, exist_ok=True)
STATE = os.path.join(RAW, "state.json")
DEVENV = r"C:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\devenv.exe"
VSR = (200, 120, 1840, 960)          # Visual Studio's visible frame on the primary monitor
u = ctypes.windll.user32


def st(**kw):
    d = json.load(open(STATE)) if os.path.exists(STATE) else {}
    if kw:
        d.update(kw)
        json.dump(d, open(STATE, "w"), indent=1)
    return d


# ---------------------------------------------------------------- input
class KEYBDINPUT(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD),
                ("dwExtraInfo", ctypes.c_size_t)]


class _U(ctypes.Union):
    _fields_ = [("ki", KEYBDINPUT), ("pad", ctypes.c_byte * 32)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", _U)]


# Focus guard (rule of 2026-12-14, EPISODES.md > Captures): SendInput goes to whatever window has the focus, so every
# key and click is sent only while the foreground window belongs to a process this script brought to the front with
# front() (our own devenv, our own consoles, our own browser). Anything else stops the take with FocusLost; the script
# never takes the focus back by itself during a take.
OURS = set()          # process ids of windows front() was asked to raise


class FocusLost(RuntimeError):
    pass


def _fg_pid():
    pid = ctypes.c_ulong()
    u.GetWindowThreadProcessId(u.GetForegroundWindow(), ctypes.byref(pid))
    return pid.value


def guard():
    if _fg_pid() not in OURS:
        raise FocusLost(f"foreground window {u.GetForegroundWindow()} (pid {_fg_pid()}) is not ours: take stopped")


def _send(*ins):
    guard()
    u.SendInput(len(ins), (INPUT * len(ins))(*ins), ctypes.sizeof(INPUT))


def _k(vk=0, scan=0, flags=0):
    i = INPUT()
    i.type = 1
    i.u.ki = KEYBDINPUT(vk, scan, flags, 0, 0)
    return i


EXT = {0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28, 0x2D, 0x2E}
CTRL, SHIFT, ALT = 0x11, 0x10, 0x12
VK = {"enter": 0x0D, "esc": 0x1B, "tab": 0x09, "del": 0x2E, "back": 0x08, "home": 0x24, "end": 0x23, "f5": 0x74, "f7": 0x76,
      "down": 0x28, "up": 0x26, "left": 0x25, "right": 0x27, "pgdn": 0x22, "pgup": 0x21, "space": 0x20}


def vk(code, mods=()):
    code = VK.get(code, code) if isinstance(code, str) else code
    for m in mods:
        _send(_k(m))
        time.sleep(0.02)
    f = 1 if code in EXT else 0
    _send(_k(code, 0, f))
    time.sleep(0.03)
    _send(_k(code, 0, f | 2))
    for m in reversed(mods):
        time.sleep(0.02)
        _send(_k(m, 0, 2))
    time.sleep(0.04)


def ch(c):
    _send(_k(0, ord(c), 4))
    _send(_k(0, ord(c), 6))


def text(s, cps=12.0):
    for c in s:
        if c == "\n":
            vk("esc")
            vk("enter")
        else:
            ch(c)
        time.sleep(max(0.012, (1.0 / cps) * random.uniform(0.6, 1.4)))


def click(x, y, double=False, right=False):
    u.SetCursorPos(int(x), int(y))
    time.sleep(0.1)
    guard()
    under, pid = win32gui.WindowFromPoint((int(x), int(y))), ctypes.c_ulong()
    u.GetWindowThreadProcessId(under, ctypes.byref(pid))
    if pid.value not in OURS:
        raise FocusLost(f"the click at {x},{y} would land on window {under} (pid {pid.value}), not ours: take stopped")
    dn, up = (8, 16) if right else (2, 4)
    for _ in range(2 if double else 1):
        u.mouse_event(dn, 0, 0, 0, 0)
        time.sleep(0.05)
        u.mouse_event(up, 0, 0, 0, 0)
        time.sleep(0.07)


def glide(x, y, t=0.35):
    p = wintypes.POINT()
    u.GetCursorPos(ctypes.byref(p))
    for i in range(1, 15):
        u.SetCursorPos(int(p.x + (x - p.x) * i / 14), int(p.y + (y - p.y) * i / 14))
        time.sleep(t / 14)


def park():
    """The mouse cursor out of every recorded area (bottom-left corner of the primary monitor)."""
    u.SetCursorPos(5, 1435)


# ---------------------------------------------------------------- windows
def place(hwnd, x, y, w, h):
    """Put the VISIBLE frame of a window at x, y, w x h (physical pixels)."""
    if win32gui.GetWindowPlacement(hwnd)[1] == win32con.SW_SHOWMAXIMIZED:
        win32gui.ShowWindow(hwnd, win32con.SW_RESTORE)
        time.sleep(0.5)
    win32gui.MoveWindow(hwnd, x, y, w, h, True)
    time.sleep(0.4)
    vx, vy, vw, vh = capture.rect(hwnd)
    l, t, r, b = win32gui.GetWindowRect(hwnd)
    win32gui.MoveWindow(hwnd, x + (l - vx), y + (t - vy), w + (r - l - vw), h + (b - t - vh), True)
    time.sleep(0.4)
    return capture.rect(hwnd)


def vs_hwnd():
    pid = st()["vs_pid"]
    hits = []

    def cb(h, _):
        p = wintypes.DWORD()
        u.GetWindowThreadProcessId(h, ctypes.byref(p))
        if p.value == pid and win32gui.IsWindowVisible(h) and "Microsoft Visual Studio" in win32gui.GetWindowText(h):
            hits.append(h)
    win32gui.EnumWindows(cb, None)
    return hits[0] if hits else None


def front(h):
    """Bring our own window to the front, even when another window holds the foreground: attach to the foreground
    thread's input for a moment, raise it above everything, then drop the topmost flag again."""
    pid = ctypes.c_ulong()
    u.GetWindowThreadProcessId(h, ctypes.byref(pid))
    OURS.add(pid.value)
    if win32gui.IsIconic(h):
        win32gui.ShowWindow(h, win32con.SW_RESTORE)
    for _ in range(3):
        fg = win32gui.GetForegroundWindow()
        if fg == h:
            break
        k = ctypes.windll.kernel32
        a = u.GetWindowThreadProcessId(fg, None)
        b = k.GetCurrentThreadId()
        u.AttachThreadInput(b, a, True)
        flags = win32con.SWP_NOMOVE | win32con.SWP_NOSIZE
        win32gui.SetWindowPos(h, win32con.HWND_TOPMOST, 0, 0, 0, 0, flags)
        win32gui.SetWindowPos(h, win32con.HWND_NOTOPMOST, 0, 0, 0, 0, flags)
        try:
            win32gui.SetForegroundWindow(h)
            win32gui.BringWindowToTop(h)
        except Exception:
            pass
        u.AttachThreadInput(b, a, False)
        time.sleep(0.4)
    time.sleep(0.3)
    if win32gui.GetForegroundWindow() != h:
        raise FocusLost(f"could not bring {h} to the front: nothing typed")


def grab(name, rect):
    capture.grab(*rect, os.path.join(RAW, name + ".png"))


class Rec:
    """with Rec('name', x, y, w, h) as r: ... r.mark('event') ...  ->  RAW/name.mp4 and RAW/name.steps.txt"""

    def __init__(self, name, x, y, w, h):
        self.name, self.a = name, (x, y, w // 2 * 2, h // 2 * 2)
        self.out = os.path.join(RAW, name + ".mp4")
        self.steps = []

    def __enter__(self):
        x, y, w, h = self.a
        self.p = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "gdigrab", "-framerate", "30",
                                   "-offset_x", str(x), "-offset_y", str(y), "-video_size", f"{w}x{h}", "-i", "desktop",
                                   "-c:v", "libx264", "-preset", "veryfast", "-crf", "14", "-pix_fmt", "yuv420p", self.out],
                                  stdin=subprocess.PIPE)
        time.sleep(1.5)
        self.t0 = time.time()
        self.mark("start")
        return self

    def mark(self, what):
        self.steps.append((round(time.time() - self.t0, 2), what))

    def __exit__(self, *a):
        self.mark("end")
        time.sleep(0.8)
        try:
            self.p.communicate(b"q", timeout=30)
        except Exception:
            self.p.kill()
        with open(os.path.join(RAW, self.name + ".steps.txt"), "w") as f:
            f.write("".join(f"{t:7.2f}  {w}\n" for t, w in self.steps))
        print(f"{self.out}: {self.steps[-1][0]:.1f}s")


class NoRec:
    def __enter__(self):
        return self

    def mark(self, what):
        pass

    def __exit__(self, *a):
        pass


def rec_or_not(name, rect=VSR):
    return Rec(name, *rect) if name else NoRec()


# ---------------------------------------------------------------- Visual Studio
def dte():
    import pythoncom
    import win32com.client
    pid = st()["vs_pid"]
    rot = pythoncom.GetRunningObjectTable()
    ctx = pythoncom.CreateBindCtx(0)
    for m in rot:
        n = m.GetDisplayName(ctx, None)
        if n.startswith("!VisualStudio.DTE") and n.endswith(":" + str(pid)):
            return win32com.client.Dispatch(rot.GetObject(m).QueryInterface(pythoncom.IID_IDispatch))
    sys.exit(f"no DTE for Visual Studio {pid}")


OPTS = {("TextEditor", "C/C++"): {"BraceCompletion": False, "IndentStyle": 0, "InsertTabs": False,
                                  "AutoListMembers": False, "AutoListParams": False},
        ("TextEditor", "C/C++ Specific"): {"MemberListCommitCharacters": "", "AutoFormatOnSemicolon": False,
                                           "AutoFormatOnClosingBrace": False, "AutoFormatOnBraceCompletion": False,
                                           "AutoFormatOnPaste2": 0, "ContinueCommentsOnEnter": False,
                                           "ContinueSingleLineComments": False, "CompleteSlashStar": False,
                                           "AddSemicolonForClassTypes": False, "InlineHintsEnabled": False,
                                           "UseTabToInsertSnippet": False, "CompleteParensInRawString": False,
                                           "FormatAfterAutoSurround": False, "DisableIncludeAutoComplete": True}}


def opts():
    d = dte()
    for (c, p), kv in OPTS.items():
        props = d.Properties(c, p)
        for k, v in kv.items():
            props.Item(k).Value = v
    print("options set")


def vs():
    p = subprocess.Popen([DEVENV, "/RootSuffix", "GhRec"])
    st(vs_pid=p.pid)
    for _ in range(90):
        time.sleep(1)
        try:
            if vs_hwnd():
                break
        except Exception:
            pass
    time.sleep(5)
    print("vs", p.pid, vs_hwnd())


def doc_lines():
    d = dte()
    td = d.ActiveDocument.Object("TextDocument")
    ep = td.StartPoint.CreateEditPoint()
    return ep.GetText(td.EndPoint).replace("\r\n", "\n").split("\n")


def caret(line, col_end=True):
    d = dte()
    s = d.ActiveDocument.Selection
    s.GotoLine(line, False)
    if col_end:
        s.EndOfLine(False)


def find_line(txt, last=False):
    lines = doc_lines()
    hits = [i + 1 for i, l in enumerate(lines) if l == txt]
    if not hits:
        sys.exit(f"line not found: {txt!r}")
    if len(hits) > 1 and not last:
        sys.exit(f"line not unique: {txt!r} at {hits}")
    return hits[-1]


def scroll_top(line):
    """Scroll the editor so `line` is the first visible line."""
    d = dte()
    d.ActiveDocument.Activate()
    caret(max(1, line), col_end=False)
    d.ExecuteCommand("Edit.ScrollLineTop")
    time.sleep(0.2)


def chunk(key):
    f, k = key.split(":")
    src = (codealong.T if f == "t" else codealong.R)[k]
    return src.replace("{OFF}", st().get("off", "{OFF}"))


def type_chunk(key, secs, after=None, top=None, rec=None, settle=1.2):
    """Type a chunk after the line `after` (None: at the end of an empty document). top: first visible line."""
    s = chunk(key)
    lines = s.rstrip("\n").split("\n")
    if after is not None:
        n = find_line(after) if isinstance(after, str) else after
        if top is not None:
            scroll_top(top if top > 0 else max(1, n + top))
        caret(n)
    n_chars = sum(len(l) + 1 for l in lines)
    cps = min(22.0, max(7.0, n_chars / max(1.0, secs - settle - 0.25 * len(lines))))
    front(vs_hwnd())
    park()
    time.sleep(0.3)
    with rec_or_not(rec) as r:
        time.sleep(0.6)
        for i, l in enumerate(lines):
            if after is not None or i > 0:
                vk("esc")
                vk("enter")
            r.mark(f"line {i}: {l.strip()[:40]}")
            text(l, cps)
            time.sleep(0.22)
        r.mark("typed")
        time.sleep(settle)
    print(f"typed {key}: {len(lines)} lines, {n_chars} chars at {cps:.1f}/s")


def retype_line(old, new, secs=4.0, rec=None, top=None):
    n = find_line(old)
    if top is not None:
        scroll_top(top if top > 0 else max(1, n + top))
    front(vs_hwnd())
    park()
    with rec_or_not(rec) as r:
        time.sleep(0.6)
        d = dte()
        s = d.ActiveDocument.Selection
        s.GotoLine(n, False)
        s.MoveToLineAndOffset(n, 1, False)   # first column: the new text carries its own indentation
        s.EndOfLine(True)            # select the whole line, as a drag over it would
        r.mark("selected")
        time.sleep(0.7)
        text(new, min(20.0, max(8.0, len(new) / max(1.0, secs - 1.5))))
        r.mark("typed")
        time.sleep(1.0)
    print("line", n, "->", new.strip())


def save():
    vk(0x53, (CTRL,))
    time.sleep(0.6)


def build_state():
    d = dte()
    sb = d.Solution.SolutionBuild
    return sb.BuildState, sb.LastBuildInfo


def build(rec=None, rect=VSR, after=3.0):
    front(vs_hwnd())
    park()
    with rec_or_not(rec, rect) as r:
        time.sleep(0.8)
        vk(0x42, (CTRL, SHIFT))     # Ctrl+Shift+B
        r.mark("ctrl+shift+b")
        for _ in range(240):
            time.sleep(0.5)
            stt, failed = build_state()
            if stt == 3:
                break
        r.mark(f"build done, failed projects: {failed}")
        time.sleep(after)
    print("build", build_state())


def wt_windows():
    out = []

    def cb(h, _):
        if win32gui.IsWindowVisible(h) and win32gui.GetClassName(h) == "CASCADIA_HOSTING_WINDOW_CLASS":
            out.append((h, win32gui.GetWindowText(h)))
    win32gui.EnumWindows(cb, None)
    return out


def run(place_at=None, zoom=3, rec=None, rect=VSR, after=2.0):
    """Ctrl+F5 in Visual Studio; returns the hwnd of the new console window (Windows Terminal)."""
    before = {h for h, _ in wt_windows()}
    front(vs_hwnd())
    park()
    with rec_or_not(rec, rect) as r:
        time.sleep(0.8)
        vk("f5", (CTRL,))
        r.mark("ctrl+f5")
        new = None
        for _ in range(120):
            time.sleep(0.25)
            new = [h for h, _ in wt_windows() if h not in before]
            if new:
                break
        r.mark("console")
        time.sleep(after)
    h = new[0] if new else None
    if h and place_at:
        place(h, *place_at)
    if h and zoom:
        front(h)
        for _ in range(zoom):
            vk(0xBB, (CTRL,))       # Ctrl+= : bigger text, this window only
            time.sleep(0.15)
    print("console", h)
    return h


def key(h, keys, gap=0.9):
    front(h)
    for c in keys:
        ch(c)
        time.sleep(gap)


def stopvs():
    pid = st().get("vs_pid")
    if pid:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
        print("closed Visual Studio", pid)


if __name__ == "__main__":
    c, a = sys.argv[1], sys.argv[2:]
    if c == "vs":
        vs()
    elif c == "opts":
        opts()
    elif c == "place":
        print(place(vs_hwnd(), *VSR))
    elif c == "shot":
        where = a[1] if len(a) > 1 else "vs"
        if where == "vs":
            front(vs_hwnd())
            park()
            grab(a[0], capture.rect(vs_hwnd()))
        elif where.startswith("con:"):
            h = int(where[4:])
            front(h)
            park()
            grab(a[0], capture.rect(h))
        else:
            grab(a[0], tuple(map(int, where[5:].split(","))))
    elif c == "lines":
        for i, l in enumerate(doc_lines(), 1):
            print(f"{i:3d} {l}")
    elif c == "stopvs":
        stopvs()
    elif c == "wt":
        for h, t in wt_windows():
            print(h, capture.rect(h), t)
    else:
        sys.exit(__doc__)


def run_rec(name, place_at=(640, 330, 1300, 640), hold=5.0, keys=(), zoom=3, rect=VSR, keep=False):
    """Ctrl+F5 while recording: the new console is placed and zoomed on camera, then keys are pressed into it.
    Unless keep, the console is closed afterwards (any key, as it asks)."""
    before = {h for h, _ in wt_windows()}
    d = dte()
    d.ActiveDocument.Activate()
    front(vs_hwnd())
    park()
    with Rec(name, *rect) as r:
        time.sleep(0.8)
        vk("f5", (CTRL,))
        r.mark("ctrl+f5")
        new = None
        for _ in range(200):
            time.sleep(0.2)
            new = [h for h, _ in wt_windows() if h not in before]
            if new:
                break
        h = new[0]
        place(h, *place_at)
        front(h)
        for _ in range(zoom):
            vk(0xBB, (CTRL,))
            time.sleep(0.12)
        r.mark("console")
        time.sleep(hold)
        for k, wait in keys:
            ch(k)
            r.mark("key " + k)
            time.sleep(wait)
    if not keep:
        front(h)
        ch("x")
        time.sleep(1.0)
    print("console", h)
    return h


# ---------------------------------------------------------------- typing into Visual Studio's terminal
# The integrated terminal ignores Unicode SendInput, and the desktop layout is not US: switch only our own Visual Studio
# window to the US layout (WM_INPUTLANGCHANGEREQUEST) and type virtual keys.
US = None


def us_layout(h=None):
    global US
    US = u.LoadKeyboardLayoutW("00000409", 0)
    win32gui.PostMessage(h or vs_hwnd(), 0x0050, 0, US)
    time.sleep(0.5)
    return US


def vtext(s, cps=10.0):
    hkl = US or us_layout()
    for c in s:
        r = u.VkKeyScanExW(ord(c), hkl)
        code, sh = r & 0xFF, (r >> 8) & 1
        vk(code, (SHIFT,) if sh else ())
        time.sleep(max(0.012, (1.0 / cps) * random.uniform(0.6, 1.4)))


def set_line(n, txt):
    """Off camera: replace line n's text directly (to undo a take)."""
    d = dte()
    td = d.ActiveDocument.Object("TextDocument")
    ep = td.StartPoint.CreateEditPoint()
    ep.MoveToLineAndOffset(n, 1)
    end = ep.CreateEditPoint()
    end.EndOfLine()
    ep.ReplaceText(end, txt, 0)
