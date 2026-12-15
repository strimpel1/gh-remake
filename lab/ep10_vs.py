"""Episode 10 (code-along) Visual Studio captures. Raw captures: lab/shots/ep10v2.

    python ep10_vs.py start [sln]          # Visual Studio 2026 Community in its own settings hive (/RootSuffix GhRec: the
                                           # owner's own settings are never touched), placed at VS_RECT
    python ep10_vs.py place                # put the VS window back at VS_RECT
    python ep10_vs.py shot <name>          # screenshot of the VS window
    python ep10_vs.py take <name> <file>   # record the VS window (or REC_RECT) while running the steps in <file> (see run())
    python ep10_vs.py steps <file>         # run the steps without recording (a rehearsal)
    python ep10_vs.py saved <path> <want>  # compare a saved source file with the expected one (what was typed is what appears)
    python ep10_vs.py stop                 # closes the Visual Studio this script started (by its process id only)

NO KEYSTROKES: everything reaches Visual Studio through its automation interface (EnvDTE of the devenv this script
started, found by its process id): TextSelection.Insert one character at a time at a typing pace, Delete,
Document.Save, ExecuteCommand for builds and runs. Nothing goes through the global keyboard, so nothing can land in
another window, whatever has focus (owner rule 2026-12-14, EPISODES.md > Captures). Hold the screen lock
(lab/lock.py acquire screen ep10-write-it-back).
"""
import ctypes
import json
import os
import random
import re
import subprocess
import sys
import time

import win32gui
import win32process

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
sys.path.insert(0, os.path.join(D, "..", "videos", "tools"))
import capture  # noqa: E402

RAW = os.path.join(D, "shots", "ep10v2")
os.makedirs(RAW, exist_ok=True)
STATE = os.path.join(RAW, "state.json")
DEVENV = r"C:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\devenv.exe"
HIVE = "GhRec"
VS_RECT = (0, 0, 1920, 1020)       # physical pixels on the primary monitor: about 1:1 in a 1080p video
u = ctypes.windll.user32


def st(**kw):
    d = json.load(open(STATE)) if os.path.exists(STATE) else {}
    if kw:
        d.update(kw)
        json.dump(d, open(STATE, "w"), indent=1)
    return d


def wins_of(pid):
    out = []

    def cb(h, _):
        if win32gui.IsWindowVisible(h):
            _, p = win32process.GetWindowThreadProcessId(h)
            if p == pid:
                out.append((h, win32gui.GetWindowText(h), win32gui.GetClassName(h), capture.rect(h)))
    win32gui.EnumWindows(cb, None)
    return out


def hwnd():
    ws = [w for w in wins_of(st()["vs_pid"]) if "Visual Studio" in w[1] and w[3][2] > 800]
    return ws[0][0]


def start(sln=r"C:\gh\trainer\trainer.slnx"):
    args = [DEVENV, "/RootSuffix", HIVE] + ([sln] if sln != "-" else [])
    p = subprocess.Popen(args)
    st(vs_pid=p.pid)
    for _ in range(90):
        time.sleep(1)
        try:
            h = hwnd()
            break
        except Exception:
            pass
    time.sleep(8)
    place()
    print("vs", p.pid, wins_of(p.pid))


def place():
    h = hwnd()
    win32gui.ShowWindow(h, 9)
    x, y, w, hh = VS_RECT
    win32gui.MoveWindow(h, x, y, w, hh, True)
    time.sleep(0.5)
    vx, vy, vw, vh = capture.rect(h)              # the visible frame, not the invisible resize border
    l, t, r, b = win32gui.GetWindowRect(h)
    win32gui.MoveWindow(h, l + (x - vx), t + (y - vy), (r - l) + (w - vw), (b - t) + (hh - vh), True)
    time.sleep(0.5)
    print("vs at", capture.rect(h))


def front():
    """Our Visual Studio to the front (no Alt tap, no keys). Only so it is on top for the recording and shows its caret."""
    import ep10_input
    try:
        ep10_input.front(hwnd())
    except ep10_input.FocusLost:
        # from one of our consoles Windows refuses the switch (AttachThreadInput to conhost fails, error 87);
        # then VS activates itself through its automation model. Only when the foreground is one of ours.
        fg = u.GetForegroundWindow()
        mine = [h for h, _t, _c, _r in wins_of(st()["vs_pid"])]
        try:
            import json
            ses = json.load(open(os.path.join(RAW, "session.json")))
            mine += [v for k, v in ses.items() if k.endswith("_hwnd")]
        except Exception:
            pass
        if fg not in mine:
            raise
        try:
            dte().MainWindow.SetFocus      # with this late-bound object, reading the member runs it
        except Exception:
            pass
        time.sleep(0.6)
        if u.GetForegroundWindow() != hwnd():
            # one click on an empty part of our title bar; only if that point is our VS and nothing covers it
            from pywinauto import mouse
            x, y, w, _h = capture.rect(hwnd())
            p = (x + 1300, y + 12)
            under = win32gui.WindowFromPoint(p)
            if under and win32gui.GetAncestor(under, 2) == hwnd() and u.GetForegroundWindow() in mine:
                mouse.click(coords=p)
                print("front: title-bar click", flush=True)
                time.sleep(0.6)
                park()
        if u.GetForegroundWindow() != hwnd():
            raise


def shot(name):
    h = hwnd()
    front()
    park()
    capture.grab(*capture.rect(h), os.path.join(RAW, name + ".png"))


def park():
    """Mouse out of the way (no tooltips): the right edge of the screen, on the second monitor."""
    u.SetCursorPos(2560 + 1900, 1060)


# ---------- input: automation only ----------
_SEL = [None]


def sel():
    if _SEL[0] is None:
        _SEL[0] = dte().ActiveDocument.Selection
    return _SEL[0]


def combo(spec):
    """The few 'keys' a take needs, done as the automation calls that do the same thing. Anything else is refused:
    this module sends no keystrokes."""
    if DRY[0]:
        return
    spec = spec.lower()
    if spec == "esc":
        return                                        # no popups to close: member lists are off in the recording hive
    if spec == "enter":
        sel().Insert("\r\n", 1)
    elif spec == "del":
        sel().Delete(1)
    elif spec == "ctrl+s":
        dte().ActiveDocument.Save()
    elif spec == "ctrl+shift+b":
        dte().ExecuteCommand("Build.BuildSolution")
    elif spec == "ctrl+f5":
        dte().ExecuteCommand("Debug.StartWithoutDebugging")
    else:
        raise SystemExit(f"key '{spec}' has no automation equivalent here: refused (no keystrokes)")
    time.sleep(0.05)


TLOG = [None, 0.0]


def type_text(text, cps=14.0, seed=10):
    """Type like a person, through TextSelection.Insert (collapsed to its end, as lab/ep12_vs.py does): about cps
    characters a second, a little uneven, a short pause after each line. A selection is deleted first, as the first
    typed key would replace it. Insert does no formatting, so what is inserted is exactly what appears."""
    if DRY[0]:
        return
    if os.environ.get("REHEARSE_CPS"):          # rehearsal only: the same edits, typed faster, never recorded
        cps = float(os.environ["REHEARSE_CPS"])
    rnd = random.Random(seed)
    s = sel()
    if not s.IsEmpty:
        s.Delete(1)
    if TLOG[0] is not None:
        TLOG[0].append(f"{time.time() - TLOG[1]:7.2f}   > {text.split(chr(10))[0][:70]}")
    for k, ch in enumerate(text):
        if ch == "\n":
            if TLOG[0] is not None:      # each new line's start time, so a take can be cut at any line
                TLOG[0].append(f"{time.time() - TLOG[1]:7.2f}   > {text[k + 1:].split(chr(10))[0][:70]}")
            s.Insert("\r\n", 1)
            time.sleep(rnd.uniform(0.25, 0.45))
            continue
        s.Insert(ch, 1)
        d = 1.0 / cps * rnd.uniform(0.6, 1.45)
        if ch in " (,;":
            d *= 1.3
        time.sleep(d)


def hide_output():
    """Close the Output tool window (a build opens it): the editor gets its full height back for a typing take."""
    if DRY[0]:
        return
    try:
        dte().Windows.Item("{34E76E81-EE4A-11D0-AE2E-00A0C90FFFC3}").Close(2)
    except Exception as ex:
        print("hide_output:", ex)
    time.sleep(0.5)


# ---------- the Property Pages dialog, through UI Automation patterns (no keys, no mouse) ----------
def _dlg(title_part="Property Pages", timeout=10):
    from pywinauto import Desktop
    pid = st()["vs_pid"]
    for _ in range(int(timeout / 0.25)):
        for h, t, _c, _r in wins_of(pid):          # by handle: modal dialogs are not in UIA's top-level list
            if title_part in t:
                return Desktop(backend="uia").window(handle=h)
        time.sleep(0.25)
    raise SystemExit(f"no '{title_part}' window of our Visual Studio")


def props_open():
    """Project, Properties (the command, run through automation for the active document's project)."""
    if DRY[0]:
        return
    dte().ActiveDocument.Activate()
    dte().ExecuteCommand("Project.Properties")
    _dlg()


def props_select(*names):
    """Select a node of the page tree, or a row of the property grid, by its name: expand each parent on the way.
    Uses the SelectionItem / ExpandCollapse patterns: what a click would do, without input."""
    if DRY[0]:
        return
    d = _dlg()
    for i, n in enumerate(names):
        it = [c for c in d.descendants(control_type="TreeItem") if c.element_info.name == n]
        if not it:
            raise SystemExit(f"no tree item {n!r}")
        it = it[0]
        if i < len(names) - 1:
            try:
                it.expand()
            except Exception:
                pass
        try:
            it.select()
        except Exception:                 # property-grid rows: no SelectionItem; the LegacyIAccessible select
            from pywinauto.uia_defines import get_elem_interface
            get_elem_interface(it.element_info.element, "LegacyIAccessible").Select(3)   # TAKEFOCUS|TAKESELECTION
        time.sleep(0.9)


def props_tree():
    """Print the dialog's items (to plan a take)."""
    d = _dlg()
    for c in d.descendants():
        ei = c.element_info
        print(ei.control_type, repr(ei.name)[:70], c.rectangle())


def _dlg_hwnd(title_part):
    for h, t, _c, _r in wins_of(st()["vs_pid"]):
        if title_part in t:
            return h
    raise SystemExit(f"no '{title_part}' window of our Visual Studio")


def props_button(name, title_part="Property Pages"):
    """OK / Cancel of one of our dialogs: WM_COMMAND IDOK / IDCANCEL to that dialog (a message, not input). Other
    buttons: BM_CLICK to the child button with that text."""
    if DRY[0]:
        return
    h = _dlg_hwnd(title_part)
    if name in ("OK", "Cancel"):
        win32gui.PostMessage(h, 0x0111, 1 if name == "OK" else 2, 0)
    else:
        kids = []
        win32gui.EnumChildWindows(h, lambda c, _: kids.append(c), None)
        b = [c for c in kids if win32gui.GetClassName(c) == "Button" and win32gui.GetWindowText(c).replace("&", "") == name]
        if not b:
            raise SystemExit(f"no button {name!r}")
        win32gui.PostMessage(b[0], 0x00F5, 0, 0)          # BM_CLICK
    time.sleep(0.8)


def deps_search(text):
    """Type nothing: put text into the Macros search box (WM_SETTEXT), which filters the list."""
    if DRY[0]:
        return
    h = _dlg_hwnd("Additional Dependencies")
    kids = []
    win32gui.EnumChildWindows(h, lambda c, _: kids.append(c), None)
    lv = [c for c in kids if win32gui.GetClassName(c) == "SysListView32"][0]
    l, t, r, b = win32gui.GetWindowRect(lv)
    eds = [c for c in kids if win32gui.GetClassName(c) == "Edit" and win32gui.GetWindowRect(c)[0] == l]
    for k in range(1, len(text) + 1):             # one letter at a time, like typing, so the filter follows it
        win32gui.SendMessage(eds[0], 0x000C, 0, text[:k])
        time.sleep(0.12)


def props_edit_deps():
    """Additional Dependencies, its drop-down, <Edit...>: the Additional Dependencies dialog with Inherited values.
    The selected row's drop-down button ('Open') through its Invoke pattern, then the <Edit...> item (SelectionItem or
    LegacyIAccessible default action). No keys, no mouse."""
    if DRY[0]:
        return
    from pywinauto import Desktop
    from pywinauto.uia_defines import get_elem_interface
    d = _dlg()
    row = [c for c in d.descendants(control_type="TreeItem") if c.element_info.name == "Additional Dependencies"][0]
    top = row.rectangle().top
    btn = [c for c in d.descendants(control_type="Button") if c.element_info.name == "Open" and abs(c.rectangle().top - top) < 4]
    if not btn:
        raise SystemExit("no drop-down button on the Additional Dependencies row: see props_tree()")
    import threading

    def press(el=btn[0].element_info.element):
        import comtypes
        comtypes.CoInitialize()
        try:
            get_elem_interface(el, "LegacyIAccessible").DoDefaultAction()    # "Press": blocks while the list is open
        except Exception:
            pass
    threading.Thread(target=press, daemon=True).start()
    pid = st()["vs_pid"]
    drop = None
    for _ in range(40):
        time.sleep(0.25)
        drop = [h for h, _t, c, _r in wins_of(pid) if c.startswith("WindowsForms10.Window")]
        if drop:
            break
    if not drop:
        raise SystemExit("the drop-down did not open")
    time.sleep(0.6)
    # the item, from a separate process: this one's UI Automation is held up by the blocked press above
    code = ("import sys\nfrom pywinauto import Desktop\nfrom pywinauto.uia_defines import get_elem_interface\n"
            f"w = Desktop(backend='uia').window(handle={drop[0]})\n"
            "it = [c for c in w.descendants(control_type='ListItem') if 'Edit' in c.element_info.name][0]\n"
            "get_elem_interface(it.element_info.element, 'LegacyIAccessible').DoDefaultAction()\n")
    subprocess.run([sys.executable, "-c", code], timeout=30, creationflags=0x08000000)
    _dlg("Additional Dependencies")
    return



# ---------- steps ----------
def run(steps, log=None, t0=None):
    """One step per line:
         type <text>           (\\n = Enter; the text is typed as is, leading spaces included)
         typefile <path>       type a whole file's text
         key <combo>           ctrl+s, ctrl+shift+b, ctrl+f5, enter, del (done as automation calls, see combo())
         line <n>              go to line n, cursor at its start
         endof <n>             go to line n, cursor at its end
         sel <a> <b>           select lines a..b whole
         wait <seconds>
         mark <label>          only logged
         cps <n>               typing speed from here on
         cmd <python>          any helper from this module, e.g. cmd park()
    """
    t0 = t0 or time.time()
    cps = 14.0
    for raw in steps.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        op, _, arg = raw.partition(" ")
        if log is not None:
            log.append(f"{time.time() - t0:7.2f} {raw[:70]}")
            idx = len(log) - 1
        if op == "type":
            type_text(arg.replace("\\n", "\n"), cps)
        elif op == "typefile":
            type_text(open(arg, encoding="utf-8").read(), cps)
        elif op == "key":
            combo(arg)
        elif op == "line" or op == "endof":
            if not DRY[0]:
                sel().GotoLine(int(arg), False)
                if op == "endof":
                    sel().EndOfLine(False)
            time.sleep(0.3)
        elif op == "sel":
            a, b = map(int, arg.split())
            if not DRY[0]:
                sel().GotoLine(a, False)
                for _ in range(b - a + 1):
                    sel().LineDown(True, 1)
                    time.sleep(0.04)
        elif op == "wait":
            time.sleep(float(arg))
        elif op == "cps":
            cps = float(arg)
            CPS[0] = cps
        elif op == "click":
            raise SystemExit("click: refused (no mouse or keyboard input into Visual Studio)")
        elif op == "cmd":
            eval(arg)
        elif op == "mark":
            pass
        elif op in ("model", "after", "before", "del", "repl", "check"):
            edit(op, arg)
        if log is not None:
            log[idx] += f"   (done {time.time() - t0:.2f})"


# ---------- edits against a model of the file: line numbers are computed, never hand-counted ----------
MODEL = {"lines": None}


def _find(anchor):
    """'text' = the one line containing text; 'A >> B' = the first line containing B at or after line A;
    'ENDOFFILE' = the last line."""
    L = MODEL["lines"]
    if anchor == "ENDOFFILE":
        return len(L) - 1
    plus = 0
    m = re.match(r"^(.*) \+(\d+)$", anchor)
    if m:
        anchor, plus = m.group(1), int(m.group(2))
    return _find0(anchor) + plus


def _find0(anchor):
    L = MODEL["lines"]
    first, *rest = anchor.split(" >> ")
    hits = [i for i, ln in enumerate(L) if first in ln]
    if len(hits) != 1:
        raise SystemExit(f"anchor {first!r} found {len(hits)} times")
    i = hits[0]
    for b in rest:
        i = next(j for j in range(i, len(L)) if b in L[j])
    return i


def _txt(t):
    t = t[1:-1] if len(t) > 1 and t[0] == t[-1] == '"' else t
    return BLOCKS[t[1:]] if t.startswith("@") else t.replace("\\n", "\n")


DRY = [False]


def _goto(i, end=False):
    """Caret to line i (0-based) through Visual Studio's automation interface, as a click on that line would."""
    if DRY[0]:
        return
    sel = dte().ActiveDocument.Selection
    sel.GotoLine(i + 1, False)
    if end:
        sel.EndOfLine(False)
    time.sleep(0.35)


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
    raise SystemExit(f"no DTE for Visual Studio {pid}")


# typing options of the recording hive: what is typed is what appears (the same set lab/ep09_vs.py uses)
OPTS = {("TextEditor", "C/C++"): {"BraceCompletion": False, "IndentStyle": 0, "InsertTabs": False,
                                  "AutoListMembers": False, "AutoListParams": False},
        ("TextEditor", "C/C++ Specific"): {"MemberListCommitCharacters": "", "AutoFormatOnSemicolon": False,
                                           "AutoFormatOnClosingBrace": False, "AutoFormatOnBraceCompletion": False,
                                           "AutoFormatOnPaste2": 0, "ContinueCommentsOnEnter": False,
                                           "ContinueSingleLineComments": False, "CompleteSlashStar": False,
                                           "AddSemicolonForClassTypes": False, "InlineHintsEnabled": False,
                                           "UseTabToInsertSnippet": False, "CompleteParensInRawString": False,
                                           "FormatAfterAutoSurround": False, "DisableIncludeAutoComplete": True}}


def opts(show=False):
    d = dte()
    for (c, pg), kv in OPTS.items():
        props = d.Properties(c, pg)
        for k, v in kv.items():
            if show:
                print(c, pg, k, props.Item(k).Value)
            else:
                props.Item(k).Value = v
    print("options", "shown" if show else "set")


def lines():
    td = dte().ActiveDocument.Object("TextDocument")
    ep = td.StartPoint.CreateEditPoint()
    return ep.GetText(td.EndPoint).replace("\r\n", "\n").split("\n")


def build_state():
    sb = dte().Solution.SolutionBuild
    return sb.BuildState, sb.LastBuildInfo


def wt_windows():
    out = []

    def cb(h, _):
        if win32gui.IsWindowVisible(h) and win32gui.GetClassName(h) == "CASCADIA_HOSTING_WINDOW_CLASS":
            out.append(h)
    win32gui.EnumWindows(cb, None)
    return out


def edit(op, arg):
    """model <file>                 the file as it is in the editor now
       after <anchor> || <text>     a new line after the (unique) line containing anchor; \\n in text = more lines
       before <anchor> || <text>    the same, before it
       del <anchorA> || <anchorB>   delete lines A..B (inclusive)
       repl <anchor> || <old> || <new>   in that line, replace old (first occurrence) by new
       check <file>                 the model must equal that file"""
    L = MODEL["lines"]
    parts = arg.split(" || ")
    if op == "model":
        MODEL["lines"] = open(arg, encoding="utf-8").read().replace("\r\n", "\n").rstrip("\n").split("\n")
    elif op in ("after", "before"):
        i = _find(parts[0])
        new = _txt(parts[1]).split("\n")
        if op == "after":
            _goto(i, end=True)
            combo("esc")
            combo("enter")
            type_text("\n".join(new), CPS[0])
            MODEL["lines"] = L[:i + 1] + new + L[i + 1:]
        else:
            _goto(i)                         # GotoLine leaves the caret in column 1
            type_text("\n".join(new) + "\n", CPS[0])
            MODEL["lines"] = L[:i] + new + L[i:]
    elif op == "del":
        a, b = _find(parts[0]), _find(parts[1])
        _goto(a)
        if not DRY[0]:
            sel = dte().ActiveDocument.Selection
            for _ in range(b - a + 1):          # select the whole lines, as a drag down the margin would
                sel.LineDown(True, 1)
                time.sleep(0.06)
            time.sleep(0.6)
        combo("del")
        MODEL["lines"] = L[:a] + L[b + 1:]
    elif op == "repl":
        i = _find(parts[0])
        old, new = _txt(parts[1]), _txt(parts[2])
        col = L[i].index(old)
        ind = len(L[i]) - len(L[i].lstrip(" "))
        if not DRY[0]:
            sel = dte().ActiveDocument.Selection
            sel.MoveToLineAndOffset(i + 1, col + 1, False)
            time.sleep(0.3)
            sel.MoveToLineAndOffset(i + 1, col + 1 + len(old), True)    # select the old text, as a drag would
            time.sleep(0.6)
        type_text(new, CPS[0])
        MODEL["lines"][i] = L[i][:col] + new + L[i][col + len(old):]
    elif op == "check":
        want = open(arg, encoding="utf-8").read().replace("\r\n", "\n").rstrip("\n").split("\n")
        if want != MODEL["lines"]:
            import difflib
            print("".join(difflib.unified_diff([w + "\n" for w in want], [m + "\n" for m in MODEL["lines"]], "want", "model")))
            raise SystemExit("model differs")


CPS = [14.0]
BLOCKS = {}


def parse(path):
    """A steps file: '== take <name>' starts a take; '<<name' ... '>>' defines a block of text (used as @name)."""
    takes, cur, blk = {}, None, None
    order = []
    for ln in open(path, encoding="utf-8").read().split("\n"):
        if blk is not None:
            if ln == ">>":
                BLOCKS[blk[0]] = "\n".join(blk[1])
                blk = None
            else:
                blk[1].append(ln)
            continue
        if ln.startswith("<<"):
            blk = (ln[2:].strip(), [])
        elif ln.startswith("== take "):
            cur = ln[8:].strip()
            takes[cur] = []
            order.append(cur)
        elif cur is not None:
            takes[cur].append(ln)
    return order, takes


def replay(path, upto=None, dump=None):
    """Apply every take before `upto` to the model without typing; with dump=<dir>, write the file after each take."""
    order, takes = parse(path)
    DRY[0] = True
    try:
        for name in order:
            if name == upto:
                break
            run("\n".join(l for l in takes[name] if l.split(" ", 1)[0] in ("model", "after", "before", "del", "repl", "check")))
            if dump:
                open(os.path.join(dump, name + ".cpp"), "w", encoding="utf-8", newline="\n").write("\n".join(MODEL["lines"]))
    finally:
        DRY[0] = False
    return order, takes


def steps(path, name):
    """A take without recording (a rehearsal)."""
    order, takes = replay(path, upto=name)
    front()
    park()
    run("\n".join(takes[name]))


def dump(path, out):
    """Write the file as it is after each take (to compile every stage with cl before recording)."""
    os.makedirs(out, exist_ok=True)
    replay(path, dump=out)
    print("dumped to", out)


def take(name, path, rect=None):
    """Record one take of a steps file (the takes before it are replayed into the model first, without typing).
    rect: 'x,y,w,h' (default: the VS window)."""
    order, takes = replay(path, upto=name)
    import ep06_cap as e
    e.RAW = RAW
    front()
    park()
    x, y, w, h = map(int, rect.split(",")) if rect else capture.rect(hwnd())
    log = []
    with e.Rec(name, x, y, w, h) as r:
        TLOG[0], TLOG[1] = log, r.t0
        try:
            run("\n".join(takes[name]), log, r.t0)
        finally:
            TLOG[0] = None
        time.sleep(1.0)
    open(os.path.join(RAW, name + ".steps.txt"), "w").write("\n".join(log) + "\n")
    print("\n".join(log))


def saved(path, want):
    a = open(path, encoding="utf-8-sig").read().replace("\r\n", "\n")
    b = open(want, encoding="utf-8").read().replace("\r\n", "\n")
    if a == b:
        print("same")
        return
    import difflib
    print("".join(difflib.unified_diff(b.splitlines(True), a.splitlines(True), "want", "saved")))


def stop():
    """Close our Visual Studio the normal way (its settings hive is saved), by its own window and process id only."""
    pid = st().get("vs_pid")
    if not pid:
        return
    try:
        win32gui.PostMessage(hwnd(), 0x0010, 0, 0)        # WM_CLOSE
    except Exception:
        pass
    for _ in range(30):
        time.sleep(1)
        if not wins_of(pid):
            break
    left = wins_of(pid)
    print("stopped" if not left else f"still open: {left}")


FUN = dict(opts=opts, lines=lambda: print('\n'.join(f'{i+1:3d} {l}' for i, l in enumerate(lines()))), start=start, place=place, shot=shot, take=take, steps=steps, saved=saved, stop=stop, front=front, dump=dump)

if __name__ == "__main__":
    FUN[sys.argv[1]](*sys.argv[2:])
