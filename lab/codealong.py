"""Shared code-along capture tool for every coding episode (Game Hacking from Scratch, Arc 3 onward).
Generalised from ep12_vs.py (2026-12-14). Real Visual Studio typing, real consoles, real docs pages.

The episode is chosen by `--ep <folder>` as the first argument, or the CODEALONG_EP environment variable. Its folder
holds `codealong.json` (see CONFIG below; missing keys get the defaults) and `lab/steps/steps.py` (states()).
Raw captures go to lab/shots/<raw>. Hold the screen lock (lab/lock.py acquire screen <episode folder>).

    python codealong.py --ep ep10-write-it-back vs

    python codealong.py vs                      # Visual Studio 2026 (own settings hive "<hive>"), <proj>
    python codealong.py reset <n>               # write state n of steps.py into <proj>\\<file>
    python codealong.py step <id> [rec]         # type one step of <episode>/lab/steps/steps.py into the editor
    python codealong.py build [rec name]        # Ctrl+Shift+B, wait for the build to end
    python codealong.py vsshot name             # screenshot of the Visual Studio window
    python codealong.py con name cols lines x y # a classic cmd console (prompt "lab> ") in the project's x64\\Debug folder
    python codealong.py run name "<command>"    # type a command into that console
    python codealong.py conshot name out        # screenshot of the console's client area
    python codealong.py target x y              # target.exe from <tools> in its own console
    python codealong.py conc name cols lines x y   # a console whose programs get Ctrl+C the normal way
    python codealong.py closex name / ctrlkey name c / hot F7|F8|END / keys target fff
    python codealong.py game / gkeys r / gcmd "..." / fire 2.5    # AssaultCube 1.3.0.2 offline
    python codealong.py web url                 # a clean Chrome window (own empty profile, app mode: no tabs, no
                                              # bookmarks, no profile icon, no extensions) on a docs page
    python codealong.py webgo url / webscroll "<css or text>" / webshot name
    python codealong.py stop                    # closes everything this session opened (never Cheat Engine)

Input safety: nothing is ever typed with SendInput into Visual Studio or a console. Code goes into the editor
through EnvDTE (TextSelection.Insert on our own devenv, found by its pid), builds run through DTE.ExecuteCommand,
console commands and keys are written into that console's own input buffer (WriteConsoleInputW), Ctrl+C is
GenerateConsoleCtrlEvent, the X is WM_SYSCOMMAND SC_CLOSE. The only SendInput keys left are the trainer's hotkeys and
the game's keys (they read the real keyboard): each key-down is sent only if our own window is the foreground
window in that instant (aim/_check), never forced in front (no Alt tap), and a take stops on FocusLost.

Settings of the "<hive>" hive (written by `settings`): no automatic brace completion, no indenting, no completion
lists while typing, no format on ; or }, so the editor shows exactly the keys that were typed. The user's own
Visual Studio settings are a different hive and are not touched.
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
sys.path.insert(0, D)
import ep09_cap as c9  # noqa: E402
import ep06_cap as e  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

# ---------------------------------------------------------------- which episode
def _pick_ep():
    if len(sys.argv) > 2 and sys.argv[1] == "--ep":
        ep = sys.argv[2]
        del sys.argv[1:3]
        return ep
    ep = os.environ.get("CODEALONG_EP")
    if not ep:
        sys.exit("say which episode: python codealong.py --ep <episode folder> <command> ...")
    return ep


EP_NAME = _pick_ep()
EP = os.path.abspath(os.path.join(D, "..", "videos", EP_NAME))
if not os.path.isdir(EP):
    sys.exit("no episode folder " + EP)
_n = EP_NAME[2:4]
CONFIG = {                                   # defaults; the episode's codealong.json overrides any of them
    "proj": r"C:\gh\ep%s\trainer" % _n,     # the Visual Studio project folder (neutral path, nothing personal)
    "file": "trainer.cpp",                   # the one source file the steps edit
    "sln": "trainer.slnx",
    "exe": "trainer.exe",
    "tools": r"C:\gh\ep%s\lab" % _n,        # target.exe, peek.exe ... copied here: a neutral folder
    "raw": "ep%sv2" % _n,                    # lab/shots/<raw>
    "hive": "Gh%s" % _n,                     # Visual Studio settings hive (/rootsuffix): never the owner's own
    "port": 9300 + int(_n),                  # Chrome remote-debugging port for the docs window
    "steps": "lab/steps",                    # folder of steps.py, relative to the episode folder
}
_cfgp = os.path.join(EP, "codealong.json")
if os.path.exists(_cfgp):
    CONFIG.update(json.load(open(_cfgp, encoding="utf-8")))
RAW = os.path.join(D, "shots", CONFIG["raw"])
os.makedirs(RAW, exist_ok=True)
e.RAW = RAW
c9.STATE = os.path.join(RAW, "state.json")
LAB = os.path.join(EP, "lab")
sys.path.insert(0, os.path.join(EP, CONFIG["steps"]))
PROJ = CONFIG["proj"]
SRC = os.path.join(PROJ, CONFIG["file"])
DEBUG = os.path.join(PROJ, "x64", "Debug")
DEVENV = r"C:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\devenv.exe"
SUFFIX = CONFIG["hive"]
HIVE = os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "VisualStudio", "18.0_475d9ddd" + SUFFIX)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
CHROME_DIR = os.path.join(os.environ["TEMP"], "codealong-chrome-" + SUFFIX)
PORT = int(CONFIG["port"])
VSRECT = (0, 0, 1920, 1080)          # where the Visual Studio window goes (physical pixels, primary monitor)
PARK = (2540, 1420)                   # the mouse rests here, outside every capture

SETTINGS = {
    "languages.cpp.general.autoBraceCompletion": False,
    "languages.cpp.tabs.indenting": "none",
    "languages.cpp.tabs.character": "space",
    "languages.cpp.intelliSense.completionList.commitCharacters": "",
    "languages.cpp.codeStyle.formatting.general.autoFormatOnSemicolon": False,
    "languages.cpp.codeStyle.formatting.general.autoFormatOnClosingBrace": False,
    "languages.cpp.codeStyle.formatting.general.autoFormatOnBraceCompletion": False,
    "languages.cpp.codeStyle.formatting.general.autoFormatOnPaste": "none",
    "languages.cpp.codeStyle.general.continueCommentsOnEnter": False,
    "languages.cpp.codeStyle.general.continueSingleLineComments": False,
    "languages.cpp.textEditor.braceCompletion.completeMultiLineComments": False,
    "languages.cpp.textEditor.braceCompletion.addSemicolonForClassTypes": False,
    "languages.cpp.intelliSense.inlayHints.enabled": False,
    "languages.cpp.intelliSense.useTabToInsertSnippetShortcut": False,
    "languages.cpp.textEditor.braceCompletion.completeParensInRawString": False,
    "languages.cpp.textEditor.formatAfterAutoSurround": False,
    "languages.cpp.general.showCompletionOnTyping.autoListMembers": False,
    "languages.cpp.general.showCompletionOnTyping.parameterInfo": False,
    "languages.cpp.intelliSense.enableIncludeAutoComplete": False,
}

# ---------------------------------------------------------------- keyboard (SendInput)
u32 = ctypes.windll.user32
KEYEVENTF_KEYUP, KEYEVENTF_UNICODE, KEYEVENTF_EXTENDEDKEY = 2, 4, 1


class KI(ctypes.Structure):
    _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class MI(ctypes.Structure):
    _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]


class _U(ctypes.Union):
    _fields_ = [("ki", KI), ("mi", MI)]


class INPUT(ctypes.Structure):
    _fields_ = [("type", wintypes.DWORD), ("u", _U)]


def _send(*ins):
    arr = (INPUT * len(ins))(*ins)
    u32.SendInput(len(ins), arr, ctypes.sizeof(INPUT))


def _k(vk=0, scan=0, flags=0):
    i = INPUT()
    i.type = 1
    i.u.ki = KI(vk, scan, flags, 0, 0)
    return i


EXT = {0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28, 0x2D, 0x2E}


RNG = random.Random(12)
CPS = float(os.environ.get("EP12_CPS", "18"))


class FocusLost(Exception):
    """The window the keys were meant for is not the foreground window: nothing was sent, the take stops."""


AIM = {"hwnd": None}                 # the one window keys may go to right now (set by aim())


def aim(h):
    """Ask Windows to bring our own window h to the front, with no key taps and no tricks. Returns True only if h
    really is the foreground window now; if not (someone else is using the screen), nothing is forced."""
    AIM["hwnd"] = None
    if win32gui.IsIconic(h):
        win32gui.ShowWindow(h, win32con.SW_RESTORE)
    try:
        win32gui.SetForegroundWindow(h)
    except Exception:
        pass
    time.sleep(0.4)
    if u32.GetForegroundWindow() != h:
        return False
    AIM["hwnd"] = h
    return True


def _check():
    h = AIM["hwnd"]
    if not h or u32.GetForegroundWindow() != h:
        AIM["hwnd"] = None
        raise FocusLost("foreground is %s, not our window %s: nothing sent" % (u32.GetForegroundWindow(), h))


def vk(code, up=False):
    """One key event. A key-down is sent only if our aimed window is the foreground window at that instant; a
    key-up is always sent (it releases a key we pressed, so no key stays held)."""
    if not up:
        _check()
    f = (KEYEVENTF_KEYUP if up else 0) | (KEYEVENTF_EXTENDEDKEY if code in EXT else 0)
    _send(_k(code, u32.MapVirtualKeyW(code, 0), f))


def press(*codes, hold=0.04):
    """A key or a combination. Stops (FocusLost) before a key-down if the foreground window is not ours; keys
    already down are released either way."""
    down = []
    try:
        for c in codes:
            vk(c)
            down.append(c)
            time.sleep(0.02)
        time.sleep(hold)
    finally:
        for c in reversed(down):
            vk(c, True)
            time.sleep(0.02)


VK_CTRL, VK_SHIFT, VK_HOME, VK_END, VK_DOWN, VK_RIGHT, VK_LEFT, VK_DEL = 0x11, 0x10, 0x24, 0x23, 0x28, 0x27, 0x25, 0x2E


# ---------------------------------------------------------------- windows
def park_mouse():
    u32.SetCursorPos(*PARK)


def vs_hwnd():
    """The main window of the Visual Studio this session started (by its process id: other Visual Studios on this
    PC, the owner's or another producer's, are never touched)."""
    pid = c9.st().get("devenv_pid")
    hits = []
    for h, t in e.capture.windows():
        wpid = ctypes.c_ulong()
        u32.GetWindowThreadProcessId(h, ctypes.byref(wpid))
        if wpid.value == pid and t.endswith("Microsoft Visual Studio") and e.capture.rect(h)[2] > 600:
            hits.append(h)
    if not hits:
        sys.exit("no window of our Visual Studio (pid %s)" % pid)
    return hits[0]


def place_exact(h, x, y, w, hgt):
    """Put the visible frame (DWM bounds, no invisible border) exactly at x, y, w, h."""
    win32gui.ShowWindow(h, win32con.SW_RESTORE)
    time.sleep(0.3)
    win32gui.MoveWindow(h, x, y, w, hgt, True)
    time.sleep(0.4)
    vx, vy, vw, vh = e.capture.rect(h)
    win32gui.MoveWindow(h, x + (x - vx), y + (y - vy), w + (w - vw), hgt + (hgt - vh), True)
    time.sleep(0.4)
    print("placed", e.capture.rect(h))


def settings():
    """Write the episode hive's unified settings (Visual Studio must be closed)."""
    p = os.path.join(HIVE, "settings.json")
    d = {}
    if os.path.exists(p):
        raw = open(p, encoding="utf-8-sig").read()
        raw = "\n".join(ln for ln in raw.splitlines() if not ln.strip().startswith("/*"))
        d = json.loads(raw) if raw.strip() else {}
    d.update(SETTINGS)
    with open(p, "w", encoding="utf-8") as f:
        f.write("/* Visual Studio Settings File */\n" + json.dumps(d, indent=2))
    print("settings ->", p)


def vs(open_sln="1"):
    args = [DEVENV, "/rootsuffix", SUFFIX]
    if open_sln == "1":
        args.append(os.path.join(PROJ, CONFIG["sln"]))
    p = subprocess.Popen(args)
    c9.st(devenv_pid=p.pid)
    print("devenv pid", p.pid)


def vsplace():
    h = vs_hwnd()
    place_exact(h, *VSRECT)
    park_mouse()


def vsfront():
    h = vs_hwnd()
    ok = aim(h)
    AIM["hwnd"] = None
    park_mouse()
    print("Visual Studio in front:", ok)
    return h


def vsshot(name):
    h = vs_hwnd()
    e.capture.grab(*e.capture.rect(h), os.path.join(RAW, name + ".png"))


# ---------------------------------------------------------------- the code steps: through EnvDTE, never the keyboard
def dte():
    """EnvDTE of the Visual Studio this session started, found in the Running Object Table by its process id
    ("!VisualStudio.DTE.18.0:<pid>"). Text goes into the editor through this object, never through the keyboard,
    so a window that takes the focus can never receive it."""
    import pythoncom
    import win32com.client
    pythoncom.CoInitialize()
    pid = c9.st().get("devenv_pid")
    rot = pythoncom.GetRunningObjectTable()
    ctx = pythoncom.CreateBindCtx(0)
    for m in rot.EnumRunning():
        name = m.GetDisplayName(ctx, None)
        if name.startswith("!VisualStudio.DTE.") and name.endswith(":%s" % pid):
            obj = rot.GetObject(m).QueryInterface(pythoncom.IID_IDispatch)
            return win32com.client.Dispatch(obj)
    sys.exit("no automation object for our Visual Studio (pid %s)" % pid)


def _doc(d):
    doc = d.ActiveDocument
    if doc is None or os.path.normcase(doc.FullName) != os.path.normcase(SRC):
        sys.exit("the active document is not " + SRC)
    return doc


class Watch:
    """While a take runs: if our Visual Studio stops being the foreground window (someone else is using the screen),
    the take is spoiled and stops at the next chunk. Nothing is typed anywhere, so this is about the picture."""

    def __init__(self, h):
        self.h = h

    def __call__(self):
        if u32.GetForegroundWindow() != self.h:
            raise FocusLost("Visual Studio lost the foreground: take stopped")


def typ(sel, text, cps=None, watch=None):
    """Put text in at the caret the way a person types it: a character at a time, about cps a second, the
    indentation at once, a new line for every newline (EnvDTE TextSelection.Insert, collapsed to its end)."""
    cps = cps or CPS
    for line_no, line in enumerate(text.split("\n")):
        if line_no:
            sel.Insert("\r\n", 1)
            time.sleep(0.12 + RNG.random() * 0.1)
        indent = len(line) - len(line.lstrip(" "))
        if indent:
            sel.Insert(" " * indent, 1)
            time.sleep(0.05)
        for k, ch in enumerate(line[indent:]):
            if watch and k % 4 == 0:
                watch()
            sel.Insert(ch, 1)
            d = 1.0 / cps * (0.55 + RNG.random() * 0.9)
            if ch in ",;)":
                d += 0.03
            time.sleep(d)


def reset(n):
    """Make trainer.cpp state n of steps.py: in the editor through EnvDTE when our Visual Studio runs, else on disk."""
    import steps
    sid, text, _ = steps.states()[int(n)]
    pid = c9.st().get("devenv_pid")
    if pid and pid_alive(pid):
        doc = _doc(dte())
        sel = doc.Selection
        sel.SelectAll()
        sel.Insert(text.replace("\r\n", "\n").replace("\n", "\r\n"), 1)
        sel.StartOfDocument(False)
        doc.Save()
    else:
        with open(SRC, "w", encoding="utf-8", newline="\r\n") as f:
            f.write(text)
    print(CONFIG["file"], "= state", n, sid)


def do_ops(sel, log, t0=None, marks=None, watch=None):
    """Replay one step's edit log in the editor through EnvDTE. Line numbers in the log are 0-based in the text
    before each edit."""
    for kind, i, arg in log:
        if watch:
            watch()
        if marks is not None:
            marks.append(f"{time.time() - t0:7.2f} {kind} line {i + 1}")
        if kind in ("after", "before"):
            sel.GotoLine(i + 1 if kind == "after" else i, False)      # "before" = a new line after the line above
            sel.EndOfLine(False)
            time.sleep(0.4)
            sel.Insert("\r\n", 1)
            typ(sel, arg, watch=watch)
        elif kind == "sub":
            col, old, new, n = arg
            sel.MoveToLineAndOffset(i + 1, col + 1, False)
            time.sleep(0.3)
            sel.MoveToLineAndOffset(i + 1, col + 1 + len(old), True)    # the old text, selected
            time.sleep(0.6)
            sel.Delete(1)
            typ(sel, new, watch=watch)
        elif kind == "del":                   # from the end of the line above to the end of the last line
            sel.GotoLine(i, False)
            sel.EndOfLine(False)
            time.sleep(0.3)
            for _ in range(arg):
                sel.LineDown(True, 1)
                time.sleep(0.06)
            sel.EndOfLine(True)
            time.sleep(0.6)
            sel.Delete(1)
        time.sleep(0.4)
        if marks is not None:
            marks[-1] += f"   (done {time.time() - t0:.2f})"


def step(sid, rec=None, first_off="1"):
    """Type one step into our Visual Studio through EnvDTE. rec=<name>: record the Visual Studio window (the caret
    goes to the first edit before the recording starts). A take is recorded only while our Visual Studio is the
    foreground window; nothing is forced, and if it loses the foreground the take stops."""
    import steps
    st = steps.states()
    k = next(n for n, (s_, _, _) in enumerate(st) if s_ == sid)
    _, want, log = st[k]
    h = vs_hwnd()
    doc = _doc(dte())
    sel = doc.Selection
    marks = []
    if rec:
        if not aim(h):
            sys.exit("Visual Studio is not the foreground window (someone is using the screen): no take")
        AIM["hwnd"] = None                    # a step sends no keys at all
        watch = Watch(h)
        if first_off == "1" and log:
            sel.GotoLine(max(1, log[0][1]), False)
            time.sleep(0.6)
        with e.Rec(rec, *e.capture.rect(h)) as r:
            time.sleep(0.8)
            do_ops(sel, log, r.t0, marks, watch)
            time.sleep(1.0)
        open(os.path.join(RAW, rec + ".steps.txt"), "w").write("\n".join(marks) + "\n")
    else:
        do_ops(sel, log, time.time(), marks)
    doc.Save()
    time.sleep(1.0)
    got = open(SRC, encoding="utf-8-sig").read().replace("\r\n", "\n")
    if got.rstrip("\n") != want.rstrip("\n"):
        import difflib
        print("".join(difflib.unified_diff(want.splitlines(True), got.splitlines(True), "expected", "editor")))
        sys.exit(f"step {sid}: the editor's file differs from steps.py state {k}")
    print(f"step {sid}: file = state {k}")


def build(rec=None, secs="12"):
    """Build.BuildSolution through EnvDTE (no Ctrl+Shift+B); waits for the build to end."""
    exe = os.path.join(DEBUG, CONFIG["exe"])
    m0 = os.path.getmtime(exe) if os.path.exists(exe) else 0
    h = vs_hwnd()
    d = dte()

    def go():
        t = time.time()
        d.ExecuteCommand("Build.BuildSolution")
        time.sleep(1.0)
        while d.Solution.SolutionBuild.BuildState != 3 and time.time() - t < 120:      # 3 = vsBuildStateDone
            time.sleep(0.3)
        time.sleep(max(0.0, float(secs) - (time.time() - t)))

    if rec:
        if not aim(h):
            sys.exit("Visual Studio is not the foreground window: no take")
        AIM["hwnd"] = None
        with e.Rec(rec, *e.capture.rect(h)):
            time.sleep(0.6)
            go()
    else:
        go()
    m1 = os.path.getmtime(exe) if os.path.exists(exe) else 0
    print(CONFIG["exe"], "rebuilt" if m1 > m0 else "NOT rebuilt", "| projects that failed:",
          d.Solution.SolutionBuild.LastBuildInfo)


# ---------------------------------------------------------------- consoles
def con(name, cols="70", lines="24", x="1940", y="0", cwd=None):
    c9.LAB = cwd or DEBUG
    c9.con(name, cols, lines, x, y)


def _attach(pid):
    """Attach this process to the console of process pid (after leaving its own) and open that console's input."""
    k = ctypes.windll.kernel32
    k.FreeConsole()
    if not k.AttachConsole(int(pid)):
        raise OSError("AttachConsole(%s) failed" % pid)
    k.CreateFileW.restype = wintypes.HANDLE
    h = k.CreateFileW("CONIN$", 0xC0000000, 3, None, 3, 0, None)
    return k, h


class _KEY(ctypes.Structure):
    _fields_ = [("bKeyDown", wintypes.BOOL), ("wRepeatCount", wintypes.WORD), ("wVirtualKeyCode", wintypes.WORD),
                ("wVirtualScanCode", wintypes.WORD), ("UnicodeChar", wintypes.WCHAR),
                ("dwControlKeyState", wintypes.DWORD)]


class _REC(ctypes.Structure):
    _fields_ = [("EventType", wintypes.WORD), ("Event", _KEY)]


def con_input(pid, text, enter=True, cps=14.0):
    """Type text into the console that process pid is attached to: key records written into that console's own
    input buffer (WriteConsoleInputW). No window focus is involved, so nothing can land in another window."""
    k, h = _attach(pid)
    try:
        def put(ch, vkc=0):
            recs = (_REC * 2)()
            for j, down in enumerate((True, False)):
                recs[j].EventType = 1                                       # KEY_EVENT
                recs[j].Event = _KEY(down, 1, vkc, u32.MapVirtualKeyW(vkc, 0) if vkc else 0, ch, 0)
            n = wintypes.DWORD()
            if not k.WriteConsoleInputW(wintypes.HANDLE(h), recs, 2, ctypes.byref(n)):
                raise OSError("WriteConsoleInputW failed")
        for ch in text:
            put(ch)
            time.sleep(1.0 / cps * (0.6 + RNG.random() * 0.8))
        if enter:
            time.sleep(0.25)
            put("\r", 0x0D)
    finally:
        k.CloseHandle(wintypes.HANDLE(h))
        k.FreeConsole()


def run(name, command):
    con_input(c9.st()[name + "_pid"], command)


def conshot(name, out):
    c9.shot(name, out)


TOOLS = CONFIG["tools"]                  # target.exe, peek.exe ...: a neutral folder


def pid_alive(pid):
    h = ctypes.windll.kernel32.OpenProcess(0x1000, False, int(pid))
    if not h:
        return False
    code = wintypes.DWORD()
    ctypes.windll.kernel32.GetExitCodeProcess(h, ctypes.byref(code))
    ctypes.windll.kernel32.CloseHandle(h)
    return code.value == 259


def kill_pid(pid, tree=True):
    if pid and pid_alive(pid):
        subprocess.run(["taskkill", "/F"] + (["/T"] if tree else []) + ["/PID", str(pid)], capture_output=True)


def target(x="0", y="0"):
    """Episode 10's target.exe (this episode's lab build) in its own classic console, titled exactly "Target".
    Only a target.exe this session started is ever ended (by its process id)."""
    kill_pid(c9.st().get("target_pid"))
    time.sleep(0.5)
    p = subprocess.Popen(["conhost.exe", os.path.join(TOOLS, "target.exe")], cwd=TOOLS)
    time.sleep(1.5)
    kids = [pid for pid, exe in c9.children(p.pid) if exe.lower() == "target.exe"]
    print("font", c9.font(kids[0]))
    time.sleep(0.5)
    hits = [h for h, t in e.capture.windows() if t == "Target"]
    h = hits[0]
    c9.place(h, int(x), int(y))
    c9.st(target=h, target_pid=kids[0], target_host=p.pid)
    print("target", h, e.capture.rect(h), e.capture.rect(h, client=True))


def conc(name, cols="64", lines="22", x="900", y="0", cwd=None):
    """con(), but the programs started in it handle Ctrl+C the normal way, like in a viewer's own cmd (this shell
    starts its children with Ctrl+C ignored, and that is inherited: SetConsoleCtrlHandler(NULL, FALSE) undoes it)."""
    ctypes.windll.kernel32.SetConsoleCtrlHandler(None, False)
    con(name, cols, lines, x, y, cwd)


def closex(name):
    """Close a console window the way its X does: WM_SYSCOMMAND SC_CLOSE posted to that window (no mouse click, so
    nothing can hit a window on top). Windows then sends CTRL_CLOSE_EVENT to the programs in that console."""
    h = c9.hw(name)
    win32gui.PostMessage(h, win32con.WM_SYSCOMMAND, win32con.SC_CLOSE, 0)
    time.sleep(0.3)


def ctrlkey(name, key="c"):
    """Ctrl+C for the programs of one console: GenerateConsoleCtrlEvent(CTRL_C_EVENT) on that console (this process
    attaches to it and ignores the event itself). No key press, no window focus."""
    assert key.lower() == "c"
    k, h = _attach(c9.st()[name + "_pid"])
    try:
        k.SetConsoleCtrlHandler(None, True)
        k.GenerateConsoleCtrlEvent(0, 0)
        time.sleep(0.5)
    finally:
        k.CloseHandle(wintypes.HANDLE(h))
        k.FreeConsole()
        k.SetConsoleCtrlHandler(None, False)


def keys(name, ks, gap="0.8"):
    """Keys for a program that reads its own console (target.exe's _getch): into that console's input buffer."""
    pid = c9.st().get(name + "_pid")
    for ch in ks:
        con_input(pid, ch, enter=False)
        time.sleep(float(gap))


def game():
    """AssaultCube 1.3.0.2, offline (episode 7's launcher). Refuses if an AssaultCube is already running: that one
    is not ours to end."""
    if any(t.startswith("AssaultCube") for _, t in e.capture.windows()):
        sys.exit("AssaultCube is already running: not ours, not touched")
    import ep07_cap as c7
    e.RAW = RAW
    args = [r"C:\Program Files\Git\bin\bash.exe", os.path.join(D, "ep07_run_ac.sh")]
    p = subprocess.Popen(args)
    for _ in range(40):
        time.sleep(0.5)
        if any("AssaultCube" in t for _, t in e.capture.windows()):
            break
    time.sleep(8)
    g = e.hwnd("game")
    if aim(g):
        try:
            press(0x1B)                       # Esc: out of the menu, only while the game is the foreground window
        except FocusLost as x:
            print(x)
    AIM["hwnd"] = None
    time.sleep(0.8)
    win32gui.MoveWindow(g, -9, 0, 1602, 940, True)
    time.sleep(0.5)
    tid, gpid = ctypes.c_ulong(), ctypes.c_ulong()
    u32.GetWindowThreadProcessId(g, ctypes.byref(gpid))
    c9.st(game_pid=gpid.value, game_launcher=p.pid, game_hwnd=g)
    e.RAW = RAW
    print("game", gpid.value, e.capture.rect(g))


def gkeys(text, hold="0.06"):
    """Keys for AssaultCube (US-layout scan codes; "|" = Enter), each key-down sent only while our game window is
    the foreground window at that instant (FocusLost otherwise: nothing more is sent)."""
    g = c9.st()["game_hwnd"]
    hkl = u32.LoadKeyboardLayoutW("00000409", 0)
    if not aim(g):
        raise FocusLost("the game is not the foreground window: no keys sent")
    u32.PostMessageW(g, 0x0050, 0, hkl)          # WM_INPUTLANGCHANGEREQUEST: the game's input in the US layout
    time.sleep(0.4)
    try:
        for ch in text:
            if ch == "|":
                vkc, shift = 0x0D, False
            else:
                r = u32.VkKeyScanExW(ord(ch), hkl)
                vkc, shift = r & 0xFF, bool(r & 0x100)
            if shift:
                press(0x10, vkc, hold=float(hold))
            else:
                press(vkc, hold=float(hold))
            time.sleep(0.05)
    finally:
        AIM["hwnd"] = None


def gcmd(text, wait="1"):
    """A command in the game's own console: '/' opens it, Enter runs it."""
    gkeys("/")
    time.sleep(0.5)
    gkeys(text + "|")
    time.sleep(float(wait))


def fire(secs="1"):
    """Hold the left mouse button in the game for secs. The button goes down only while our game window is the
    foreground window and the cursor is inside it; it always comes back up."""
    g = c9.st()["game_hwnd"]
    if not aim(g):
        raise FocusLost("the game is not the foreground window: no fire")
    x, y, w, h = e.capture.rect(g, client=True)
    u32.SetCursorPos(x + w // 2, y + h // 2)
    time.sleep(0.2)
    _check()
    u32.mouse_event(0x0002, 0, 0, 0, 0)          # left down
    try:
        t = time.time()
        while time.time() - t < float(secs):
            time.sleep(0.05)
    finally:
        u32.mouse_event(0x0004, 0, 0, 0, 0)      # left up
        AIM["hwnd"] = None
        park_mouse()


# ---------------------------------------------------------------- the docs pages: a clean Chrome window
def web(url, x="0", y="0", w="1600", h="1080"):
    os.makedirs(CHROME_DIR, exist_ok=True)
    p = subprocess.Popen([CHROME, f"--user-data-dir={CHROME_DIR}", f"--remote-debugging-port={PORT}", "--no-first-run",
                          "--no-default-browser-check", "--disable-extensions", "--disable-sync",
                          "--disable-features=Translate,AutofillServerCommunication",
                          f"--window-position={x},{y}", f"--window-size={w},{h}", f"--app={url}"])
    c9.st(chrome_pid=p.pid)
    time.sleep(4)
    print("chrome", p.pid)


def _page():
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    b = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{PORT}")
    pg = b.contexts[0].pages[0]
    return pw, b, pg


def webgo(url):
    pw, b, pg = _page()
    pg.goto(url, wait_until="networkidle")
    time.sleep(1)
    pw.stop()


def webjs(js):
    pw, b, pg = _page()
    print(pg.evaluate(js))
    pw.stop()


def webscroll(what, offset="120"):
    """Scroll so that the first element matching a CSS selector, or holding that exact text, sits `offset` px from
    the top of the window."""
    pw, b, pg = _page()
    js = """([what, off]) => {
      let el = null;
      try { el = document.querySelector(what); } catch (e) {}
      if (!el) {
        const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
        while (w.nextNode()) { if (w.currentNode.nodeValue.includes(what)) { el = w.currentNode.parentElement; break; } }
      }
      if (!el) return 'not found';
      const r = el.getBoundingClientRect();
      window.scrollBy(0, r.top - off);
      return 'ok ' + Math.round(window.scrollY);
    }"""
    print(pg.evaluate(js, [what, int(offset)]))
    time.sleep(0.8)
    pw.stop()


RECTS_JS = """(phrases) => {
  const nodes = [], w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT);
  let all = '';
  while (w.nextNode()) { nodes.push([w.currentNode, all.length]); all += w.currentNode.nodeValue; }
  const norm = s => s.replace(/\\s+/g, ' ');
  const out = {}, dpr = window.devicePixelRatio;
  for (const ph of phrases) {
    // find the phrase in the text with runs of white space treated as one space
    const flat = [], map = [];
    for (let i = 0; i < all.length; i++) {
      const c = /\\s/.test(all[i]) ? ' ' : all[i];
      if (c === ' ' && flat.length && flat[flat.length - 1] === ' ') continue;
      flat.push(c); map.push(i);
    }
    const k = flat.join('').indexOf(norm(ph));
    if (k < 0) { out[ph] = null; continue; }
    const a = map[k], b = map[k + norm(ph).length - 1] + 1;
    const at = pos => { let n = nodes[0]; for (const x of nodes) { if (x[1] <= pos) n = x; else break; } return [n[0], pos - n[1]]; };
    const r = document.createRange();
    const [sn, so] = at(a), [en, eo] = at(b - 1);
    r.setStart(sn, so); r.setEnd(en, eo + 1);
    out[ph] = Array.from(r.getClientRects()).filter(q => q.width > 1).map(q =>
      [Math.round(q.left * dpr), Math.round(q.top * dpr), Math.round(q.width * dpr), Math.round(q.height * dpr)]);
  }
  return out;
}"""


def webrects(name, phrases):
    """Where each phrase sits in the window right now (device pixels, client area): RAW/<name>.rects.json."""
    pw, b, pg = _page()
    r = pg.evaluate(RECTS_JS, phrases.split("|"))
    pw.stop()
    json.dump(r, open(os.path.join(RAW, name + ".rects.json"), "w"), indent=1)
    for k, val in r.items():
        print(k[:50], val)


def chrome_hwnd():
    pid = c9.st().get("chrome_pid")
    hits = []
    for h, t in e.capture.windows():
        tid, wpid = ctypes.c_ulong(), ctypes.c_ulong()
        u32.GetWindowThreadProcessId(h, ctypes.byref(wpid))
        if wpid.value == pid and e.capture.rect(h)[2] > 300:
            hits.append(h)
    if not hits:                                       # Chrome hands the window to a child process sometimes
        hits = [h for h, t in e.capture.windows() if "Microsoft Learn" in t or "cppreference" in t]
    return hits[0]


def webshot(name):
    h = chrome_hwnd()
    if not aim(h):
        sys.exit("our Chrome window is not in front: no shot")
    AIM["hwnd"] = None
    park_mouse()
    time.sleep(0.5)
    e.capture.grab(*e.capture.rect(h, client=True), os.path.join(RAW, name + ".png"))


def stop():
    """Ends what this session started, by process id only (never by image name, never Cheat Engine)."""
    s = c9.st()
    for n in ("trainer", "trainer2", "run", "peek", "target", "target_host", "game", "game_launcher"):
        for key in (n + "_pid", n):
            pid = s.get(key)
            if isinstance(pid, int) and key.endswith(("_pid", "_host", "_launcher")):
                kill_pid(pid)
    print("stopped consoles")


def stopweb():
    pid = c9.st().get("chrome_pid")
    if pid:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
    print("chrome closed")


def stopvs():
    pid = c9.st().get("devenv_pid")
    if pid:
        subprocess.run(["taskkill", "/T", "/PID", str(pid)], capture_output=True)
        time.sleep(3)
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
    print("vs closed")


def hot(name, hold="0.3", into="trainer"):
    """A hotkey held long enough for the trainer's GetAsyncKeyState loop (it looks every 100 ms). The trainer only
    sees real key input, so this one is SendInput: sent only while OUR window `into` (a console of this session,
    or "game") is the foreground window, checked in the same instant as the key-down. If it is not, nothing is sent
    and the take stops (FocusLost)."""
    vkc = {"F6": 0x75, "F7": 0x76, "F8": 0x77, "END": 0x23}[name.upper()]
    h = c9.st()["game_hwnd"] if into == "game" else c9.hw(into)
    if not aim(h):
        raise FocusLost(f"our window {into} is not in front: {name} not sent")
    try:
        press(vkc, hold=float(hold))
    finally:
        AIM["hwnd"] = None


def runcap(name, command, shot, wait="3", end="1"):
    """Type a command into console `name`, wait, screenshot its client area as `shot`; then End if the trainer
    is still waiting for its hotkeys, and give it a moment to say bye."""
    run(name, command)
    time.sleep(float(wait))
    park_mouse()
    c9.shot(name, shot)
    if end == "1":
        hot("END", into=name)
        time.sleep(1.0)
        c9.shot(name, shot + "_end")


FUN = dict(vs=vs, vsplace=vsplace, vsfront=vsfront, vsshot=vsshot, settings=settings, reset=reset, step=step,
           build=build, con=con, conc=conc, run=run, conshot=conshot, target=target, closex=closex,
           ctrlkey=ctrlkey, keys=keys, game=game, gkeys=gkeys, gcmd=gcmd, fire=fire, web=web, webgo=webgo, webjs=webjs,
           webscroll=webscroll, webshot=webshot, webrects=webrects, stop=stop, stopweb=stopweb, stopvs=stopvs,
           park=park_mouse, hot=hot, runcap=runcap)

if __name__ == "__main__":
    FUN[sys.argv[1]](*sys.argv[2:])
