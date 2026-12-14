"""Episode 11 (code-along remake) capture session: real Visual Studio typing, real consoles, real docs pages.
Raw captures go to lab/shots/ep11v2. Hold the screen lock (lab/lock.py acquire screen ep11-signature-scan-in-cpp).

    python ep11_vs.py vs                      # Visual Studio 2026 (own settings hive "Gh11"), C:\\gh\\ep11\\trainer
    python ep11_vs.py reset <n>               # write state n of steps.py into C:\\gh\\ep11\\trainer\\trainer.cpp
    python ep11_vs.py step <id> [rec]         # type one step of videos/ep11-*/lab/steps/steps.py into the editor
    python ep11_vs.py build [rec name]        # Ctrl+Shift+B, wait for the build to end
    python ep11_vs.py vsshot name             # screenshot of the Visual Studio window
    python ep11_vs.py con name cols lines x y # a classic cmd console (prompt "lab> ") in the project's x64\\Debug folder
    python ep11_vs.py run name "<command>"    # type a command into that console
    python ep11_vs.py conshot name out        # screenshot of the console's client area
    python ep11_vs.py findme 1|2 x y          # episode 8's findme.exe (episode 11 lab build) in its own console
    python ep11_vs.py web url                 # a clean Chrome window (own empty profile, app mode: no tabs, no
                                              # bookmarks, no profile icon, no extensions) on a docs page
    python ep11_vs.py webgo url / webscroll "<css or text>" / webshot name
    python ep11_vs.py stop                    # closes everything this session opened (never Cheat Engine)

Settings of the "Gh11" hive (written by `settings`): no automatic brace completion, no indenting, no completion
lists while typing, no format on ; or }, so the editor shows exactly the keys that were typed. The user's own
Visual Studio settings are a different hive and are not touched.
"""
import sys as _sys
_sys.exit("ep11_vs.py is retired (2026-12-14): it types with SendInput, which reached the owner's window. "
          "Use lab/codealong.py --ep ep11-signature-scan-in-cpp (EnvDTE + console input) and port ep11_takes.py to it.")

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

RAW = os.path.join(D, "shots", "ep11v2")
os.makedirs(RAW, exist_ok=True)
e.RAW = RAW
c9.STATE = os.path.join(RAW, "state.json")
EP = os.path.abspath(os.path.join(D, "..", "videos", "ep11-signature-scan-in-cpp"))
LAB = os.path.join(EP, "lab")
sys.path.insert(0, os.path.join(LAB, "steps"))
PROJ = r"C:\gh\ep11\trainer"
DEBUG = os.path.join(PROJ, "x64", "Debug")
FINDME = r"C:\gh\ep11\findme"        # episode 8's findme.exe, both builds (copies of videos/ep11-*/lab/build1, build2)
DEVENV = r"C:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\devenv.exe"
SUFFIX = "Gh11"
HIVE = os.path.join(os.environ["LOCALAPPDATA"], "Microsoft", "VisualStudio", "18.0_475d9ddd" + SUFFIX)
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
CHROME_DIR = os.path.join(os.environ["TEMP"], "gh11-chrome")
PORT = 9311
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


def vk(code, up=False):
    f = (KEYEVENTF_KEYUP if up else 0) | (KEYEVENTF_EXTENDEDKEY if code in EXT else 0)
    _send(_k(code, u32.MapVirtualKeyW(code, 0), f))


def press(*codes, hold=0.04):
    """A key or a combination: press(0x11, 0x47) = Ctrl+G."""
    for c in codes:
        vk(c)
        time.sleep(0.02)
    time.sleep(hold)
    for c in reversed(codes):
        vk(c, True)
        time.sleep(0.02)


def uchar(ch):
    _send(_k(0, ord(ch), KEYEVENTF_UNICODE), _k(0, ord(ch), KEYEVENTF_UNICODE | KEYEVENTF_KEYUP))


RNG = random.Random(11)


def typ(text, cps=16.0):
    """Type text like a person: about cps characters a second, indentation quickly, Enter for every newline."""
    for line_no, line in enumerate(text.split("\n")):
        if line_no:
            press(0x0D)
            time.sleep(0.12 + RNG.random() * 0.1)
        indent = len(line) - len(line.lstrip(" "))
        for _ in range(indent):
            uchar(" ")
            time.sleep(0.008)
        for ch in line[indent:]:
            uchar(ch)
            d = 1.0 / cps * (0.55 + RNG.random() * 0.9)
            if ch in ",;)":
                d += 0.03
            time.sleep(d)


VK_CTRL, VK_SHIFT, VK_HOME, VK_END, VK_DOWN, VK_RIGHT, VK_LEFT, VK_DEL = 0x11, 0x10, 0x24, 0x23, 0x28, 0x27, 0x25, 0x2E


def goto(line):
    """Caret to the start of line (1-based): Ctrl+G, the number, Enter (Visual Studio's Go To Line)."""
    press(VK_CTRL, 0x47)
    time.sleep(0.6)
    for ch in str(line):
        uchar(ch)
        time.sleep(0.05)
    time.sleep(0.2)
    press(0x0D)
    time.sleep(0.4)


def line_start():
    """Caret to column 1 of the current line (Home goes to the first non-space first, then to column 1)."""
    press(VK_HOME)
    time.sleep(0.05)
    press(VK_HOME)
    time.sleep(0.05)


# ---------------------------------------------------------------- windows
def park_mouse():
    u32.SetCursorPos(*PARK)


def vs_hwnd():
    hits = [h for h, t in e.capture.windows() if t.endswith("Visual Studio") or " - Microsoft Visual Studio" in t
            or (t.startswith("trainer") and "Visual Studio" in t)]
    if not hits:
        hits = [h for h, t in e.capture.windows() if "Microsoft Visual Studio" in t or t.endswith("Visual Studio 2026")]
    if not hits:
        sys.exit("no Visual Studio window")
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
    """Write the Gh11 hive's unified settings (Visual Studio must be closed)."""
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
        args.append(os.path.join(PROJ, "trainer.slnx"))
    p = subprocess.Popen(args)
    c9.st(devenv_pid=p.pid)
    print("devenv pid", p.pid)


def vsplace():
    h = vs_hwnd()
    place_exact(h, *VSRECT)
    park_mouse()


def vsfront():
    h = vs_hwnd()
    e.capture.front(h)
    park_mouse()
    return h


def vsshot(name):
    h = vs_hwnd()
    e.capture.grab(*e.capture.rect(h), os.path.join(RAW, name + ".png"))


# ---------------------------------------------------------------- the code steps
def reset(n):
    import steps
    sid, text, _ = steps.states()[int(n)]
    with open(os.path.join(PROJ, "trainer.cpp"), "w", encoding="utf-8", newline="\r\n") as f:
        f.write(text)
    print("trainer.cpp = state", n, sid)


CUR = [0]          # the caret's line (1-based), once a step has put it somewhere known


def move_to(line):
    """Caret to `line` with the arrow keys (a person moving through the file), then to the end of that line."""
    if CUR[0] <= 0:
        goto(line)
    else:
        d = line - CUR[0]
        key = VK_DOWN if d > 0 else 0x26
        for _ in range(abs(d)):
            press(key, hold=0.004)
            time.sleep(0.012)
    CUR[0] = line
    time.sleep(0.15)
    press(VK_END)
    time.sleep(0.2)


def do_ops(log, t0=None, marks=None, cps=16.0):
    """Replay one step's edit log as key presses. The log's line numbers are 0-based in the text before each edit."""
    for kind, i, arg in log:
        if marks is not None:
            marks.append(f"{time.time() - t0:7.2f} {kind} line {i + 1}")
        if kind == "after":
            move_to(i + 1)
            press(0x0D)
            typ(arg, cps)
            CUR[0] = i + 1 + arg.count("\n") + 1
        elif kind == "before":            # = a new line after the line above
            move_to(i)
            press(0x0D)
            typ(arg, cps)
            CUR[0] = i + arg.count("\n") + 1
        elif kind == "sub":
            col, old, new, n = arg
            move_to(i + 1)
            for _ in range(n - col - len(old)):
                press(VK_LEFT, hold=0.004)
                time.sleep(0.008)
            time.sleep(0.2)
            vk(VK_SHIFT)
            for _ in range(len(old)):
                press(VK_LEFT, hold=0.004)
                time.sleep(0.02)
            vk(VK_SHIFT, True)
            time.sleep(0.35)
            if new:
                typ(new, cps)
            else:
                press(VK_DEL)
        elif kind == "del":                # from the end of the line above to the end of the last line
            move_to(i)
            vk(VK_SHIFT)
            for _ in range(arg):
                press(VK_DOWN, hold=0.01)
                time.sleep(0.06)
            press(VK_END)
            vk(VK_SHIFT, True)
            time.sleep(0.5)
            press(VK_DEL)
            CUR[0] = i
        time.sleep(0.4)
        if marks is not None:
            marks[-1] += f"   (done {time.time() - t0:.2f})"


def step(sid, rec=None, cps="16", build_secs="0"):
    """Type one step. rec=<name>: record the Visual Studio window. The caret is put on the first edit's line before
    the recording starts, so the clip opens on the place where the typing begins. build_secs > 0: Ctrl+Shift+B at the
    end, inside the same recording."""
    import steps
    st = steps.states()
    k = next(n for n, (s, _, _) in enumerate(st) if s == sid)
    _, want, log = st[k]
    vsfront()
    time.sleep(0.5)
    marks = []
    CUR[0] = 0
    first = log[0][1] + (0 if log[0][0] in ("before", "del") else 1)
    goto(max(first, 1))
    CUR[0] = max(first, 1)
    time.sleep(0.6)
    exe = os.path.join(DEBUG, "trainer.exe")
    m0 = os.path.getmtime(exe) if os.path.exists(exe) else 0
    if rec:
        with e.Rec(rec, *e.capture.rect(vs_hwnd())) as r:
            time.sleep(0.8)
            do_ops(log, r.t0, marks, float(cps))
            time.sleep(0.6)
            if float(build_secs) > 0:
                marks.append(f"{time.time() - r.t0:7.2f} build")
                press(VK_CTRL, VK_SHIFT, 0x42)
                time.sleep(float(build_secs))
            time.sleep(0.6)
        open(os.path.join(RAW, rec + ".steps.txt"), "w").write("\n".join(marks) + "\n")
    else:
        do_ops(log, time.time(), marks, float(cps))
    press(VK_CTRL, 0x53)            # Ctrl+S (a build saves too)
    time.sleep(1.0)
    got = open(os.path.join(PROJ, "trainer.cpp"), encoding="utf-8-sig").read().replace("\r\n", "\n")
    if got.rstrip("\n") != want.rstrip("\n"):
        import difflib
        print("".join(difflib.unified_diff(want.splitlines(True), got.splitlines(True), "expected", "editor")))
        sys.exit(f"step {sid}: the editor's file differs from steps.py state {k}")
    print(f"step {sid}: file = state {k}")
    if float(build_secs) > 0:
        m1 = os.path.getmtime(exe) if os.path.exists(exe) else 0
        print("trainer.exe", "rebuilt" if m1 > m0 else "NOT rebuilt")


def build(rec=None, secs="12"):
    vsfront()
    time.sleep(0.4)
    exe = os.path.join(DEBUG, "trainer.exe")
    m0 = os.path.getmtime(exe) if os.path.exists(exe) else 0

    def go():
        press(VK_CTRL, VK_SHIFT, 0x42)          # Ctrl+Shift+B
        time.sleep(float(secs))

    if rec:
        with e.Rec(rec, *e.capture.rect(vs_hwnd())):
            time.sleep(0.6)
            go()
    else:
        go()
    m1 = os.path.getmtime(exe) if os.path.exists(exe) else 0
    print("trainer.exe", "rebuilt" if m1 > m0 else "NOT rebuilt")


# ---------------------------------------------------------------- consoles
def con(name, cols="70", lines="24", x="1940", y="0", cwd=None):
    c9.LAB = cwd or DEBUG
    c9.con(name, cols, lines, x, y)


def run(name, command):
    e.capture.front(c9.hw(name))
    time.sleep(0.3)
    for ch in command:
        uchar(ch)
        time.sleep(0.045)
    time.sleep(0.15)
    press(0x0D)


class _COORD(ctypes.Structure):
    _fields_ = [("X", wintypes.SHORT), ("Y", wintypes.SHORT)]


class _SMALL_RECT(ctypes.Structure):
    _fields_ = [("Left", wintypes.SHORT), ("Top", wintypes.SHORT), ("Right", wintypes.SHORT), ("Bottom", wintypes.SHORT)]


class _CSBI(ctypes.Structure):
    _fields_ = [("dwSize", _COORD), ("dwCursorPosition", _COORD), ("wAttributes", wintypes.WORD),
                ("srWindow", _SMALL_RECT), ("dwMaximumWindowSize", _COORD)]


COLS = [0]


def context(pid):
    """The rows the console of process `pid` shows right now (its window on the screen buffer), as text."""
    k = ctypes.windll.kernel32
    k.FreeConsole()
    rows = []
    if k.AttachConsole(int(pid)):
        h = k.CreateFileW("CONOUT$", 0xC0000000, 3, None, 3, 0, None)
        info = _CSBI()
        k.GetConsoleScreenBufferInfo(h, ctypes.byref(info))
        w = info.srWindow
        COLS[0] = w.Right - w.Left + 1
        for y in range(w.Top, w.Bottom + 1):
            buf = ctypes.create_unicode_buffer(w.Right - w.Left + 2)
            n = wintypes.DWORD()
            k.ReadConsoleOutputCharacterW(h, buf, w.Right - w.Left + 1, _COORD(w.Left, y), ctypes.byref(n))
            rows.append(buf.value[:n.value].rstrip())
        k.CloseHandle(h)
        k.FreeConsole()
    return rows


def conshot(name, out):
    """A still of the console's client area, and its text (RAW/<out>.txt, one line per console row)."""
    c9.shot(name, out)
    pid = c9.st().get(name + "_pid")
    if pid:
        rows = context(pid)
        open(os.path.join(RAW, out + ".txt"), "w", encoding="utf-8").write("\n".join(rows) + "\n")
        from PIL import Image
        w, h = Image.open(os.path.join(RAW, out + ".png")).size
        json.dump({"rows": len(rows), "cols": COLS[0], "w": w, "h": h}, open(os.path.join(RAW, out + ".json"), "w"))


def findme(build="1", x="0", y="0"):
    old = c9.st().get("findme_pid")             # only the findme this session started (never by image name)
    if old:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(old)], capture_output=True)
    time.sleep(0.5)
    p = subprocess.Popen(["conhost.exe", os.path.join(FINDME, f"build{build}", "findme.exe")], cwd=FINDME)
    time.sleep(1.5)
    kids = [pid for pid, exe in c9.children(p.pid) if exe.lower() == "findme.exe"]
    print("font", c9.font(kids[0]))
    time.sleep(0.5)
    h = e.capture.find("Find Me")
    c9.place(h, int(x), int(y))
    c9.st(findme=h, findme_pid=kids[0])
    print("findme", h, e.capture.rect(h), e.capture.rect(h, client=True))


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
    e.capture.front(h)
    park_mouse()
    time.sleep(0.5)
    e.capture.grab(*e.capture.rect(h, client=True), os.path.join(RAW, name + ".png"))


def stop():
    s = c9.st()
    for n in ("trainer", "trainer2", "run", "findme", "ep11run", "ep11game", "ep11answer", "ep11fmt"):
        pid = s.get(n + "_pid")
        if pid:
            subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
    c9.st(**{n: None for n in ("ep11run", "ep11game", "ep11answer", "ep11fmt", "findme")})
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


def hot(name, hold="0.3"):
    """A hotkey held long enough for the trainer's GetAsyncKeyState loop (it looks every 100 ms)."""
    vkc = {"F8": 0x77, "END": 0x23}[name.upper()]
    sc = u32.MapVirtualKeyW(vkc, 0)
    ext = 1 if vkc == 0x23 else 0
    u32.keybd_event(vkc, sc, ext, 0)
    time.sleep(float(hold))
    u32.keybd_event(vkc, sc, ext | 2, 0)


def runcap(name, command, shot, wait="3", end="1"):
    """Type a command into console `name`, wait, screenshot its client area as `shot`; then End if the trainer
    is still waiting for its hotkeys, and give it a moment to say bye."""
    run(name, command)
    time.sleep(float(wait))
    park_mouse()
    c9.shot(name, shot)
    if end == "1":
        hot("END")
        time.sleep(1.0)
        c9.shot(name, shot + "_end")


FUN = dict(vs=vs, vsplace=vsplace, vsfront=vsfront, vsshot=vsshot, settings=settings, reset=reset, step=step,
           build=build, con=con, run=run, conshot=conshot, findme=findme, web=web, webgo=webgo, webjs=webjs,
           webscroll=webscroll, webshot=webshot, webrects=webrects, stop=stop, stopweb=stopweb, stopvs=stopvs,
           typ=lambda t: typ(t), park=park_mouse, hot=hot, runcap=runcap)

if __name__ == "__main__":
    FUN[sys.argv[1]](*sys.argv[2:])
