"""Episode 10 input that can never land in someone else's window (owner rule, 2026-12-14, EPISODES.md > Captures).

  * Visual Studio is driven only through its automation interface (ep10_vs.py: EnvDTE of the devenv this job started):
    no keystrokes at all.
  * Consoles this job started (Target, the plain cmd prompts) get their keys with WriteConsoleInput on their own
    console input buffer: no keystrokes through the global keyboard either.
  * What can only be a real key press (the trainer reads GetAsyncKeyState; the game reads its own keyboard) goes
    through key(): before every key down it checks GetForegroundWindow() is one of OUR windows (handle and process id).
    If it is not, the take stops (FocusLost). Focus is never forced back.
  * front() brings one of our windows forward without tapping Alt (capture.front taps Alt into whatever has focus).
"""
import ctypes
import time
from ctypes import wintypes

import win32gui
import win32process

u = ctypes.windll.user32
k32 = ctypes.windll.kernel32


class FocusLost(SystemExit):
    pass


def pid_of(h):
    return win32process.GetWindowThreadProcessId(h)[1]


def fg():
    h = u.GetForegroundWindow()
    return h, (pid_of(h) if h else 0)


def ours(allowed):
    """allowed: {hwnd: pid}. True only if the foreground window is one of them, with the same process id."""
    h, p = fg()
    return h in allowed and allowed[h] == p


def guard(allowed, what):
    if not ours(allowed):
        h, p = fg()
        t = win32gui.GetWindowText(h) if h else ""
        raise FocusLost(f"STOPPED before {what}: the foreground window is {h} (pid {p}, {t[:40]!r}), not ours "
                        f"{sorted(allowed)}. Nothing was sent.")


FALLBACK = [None]      # set by ep10_session: our VS to the front through its automation model
_IN_FB = [False]


def front(h, allowed_now=None):
    """Our window to the front. allowed_now: if given, the current foreground must already be one of ours
    (inside a take we switch only between our own windows; we never take focus back from someone else)."""
    if allowed_now is not None:
        guard(allowed_now, f"switching to window {h}")
    if win32gui.IsIconic(h):
        win32gui.ShowWindow(h, 9)
    for _attempt in range(2):          # Windows sometimes refuses the first switch; nothing is sent either way
        fh = u.GetForegroundWindow()
        if fh == h:
            break
        me = k32.GetCurrentThreadId()
        other = u.GetWindowThreadProcessId(fh, None) if fh else 0
        if other and other != me:
            u.AttachThreadInput(me, other, True)
        try:
            u.BringWindowToTop(h)
            u.SetForegroundWindow(h)
        finally:
            if other and other != me:
                u.AttachThreadInput(me, other, False)
        time.sleep(0.5)
    if u.GetForegroundWindow() != h and FALLBACK[0] and not _IN_FB[0]:
        # from our consoles Windows refuses the switch (AttachThreadInput to conhost fails with error 87):
        # go through our Visual Studio (it checks that the foreground is one of our windows), then on from there
        _IN_FB[0] = True
        try:
            FALLBACK[0]()
            if h != u.GetForegroundWindow():
                return front(h)
        finally:
            _IN_FB[0] = False
    if u.GetForegroundWindow() != h:
        raise FocusLost(f"STOPPED: could not bring window {h} to the front")


def key(vk, allowed, what, hold=0.06, ext=False, mods=()):
    """One real key press, only while one of our windows has focus. Modifiers (VK codes) are held around it.
    The key-up is always sent (a stuck key would be worse), but nothing goes down unless the check passes."""
    guard(allowed, what)
    sc = u.MapVirtualKeyW(vk, 0)
    for m in mods:
        guard(allowed, what)
        u.keybd_event(m, u.MapVirtualKeyW(m, 0), 0, 0)
        time.sleep(0.02)
    guard(allowed, what)
    u.keybd_event(vk, sc, 1 if ext else 0, 0)
    time.sleep(hold)
    u.keybd_event(vk, sc, (1 if ext else 0) | 2, 0)
    for m in reversed(mods):
        time.sleep(0.02)
        u.keybd_event(m, u.MapVirtualKeyW(m, 0), 2, 0)
    time.sleep(0.03)


# ---------- console input without the keyboard ----------
class KEY_EVENT_RECORD(ctypes.Structure):
    _fields_ = [("bKeyDown", wintypes.BOOL), ("wRepeatCount", wintypes.WORD), ("wVirtualKeyCode", wintypes.WORD),
                ("wVirtualScanCode", wintypes.WORD), ("uChar", wintypes.WCHAR), ("dwControlKeyState", wintypes.DWORD)]


class INPUT_RECORD(ctypes.Structure):
    class _E(ctypes.Union):
        _fields_ = [("KeyEvent", KEY_EVENT_RECORD), ("pad", ctypes.c_byte * 16)]
    _fields_ = [("EventType", wintypes.WORD), ("Event", _E)]


def _rec(ch, down):
    r = INPUT_RECORD()
    r.EventType = 1
    ke = r.Event.KeyEvent
    ke.bKeyDown = down
    ke.wRepeatCount = 1
    if ch == "\r":
        vk = 0x0D
    else:
        vk = u.VkKeyScanW(ord(ch)) & 0xFF
        if vk == 0xFF:
            vk = 0
    ke.wVirtualKeyCode = vk
    ke.wVirtualScanCode = u.MapVirtualKeyW(vk, 0) if vk else 0
    ke.uChar = ch
    ke.dwControlKeyState = 0
    return r


def conin(pid, text, cps=12.0, enter=True):
    """Type text into the console of process pid (Target, or a cmd prompt we started) by writing key events into
    that console's input buffer. '\\n' or enter=True gives Enter. Needs no focus and touches no other window."""
    k32.FreeConsole()
    if not k32.AttachConsole(int(pid)):
        raise SystemExit(f"cannot attach to the console of {pid}")
    try:
        k32.CreateFileW.restype = wintypes.HANDLE
        h = k32.CreateFileW("CONIN$", 0xC0000000, 3, None, 3, 0, None)
        if not h or h == wintypes.HANDLE(-1).value:
            raise SystemExit("no CONIN$")
        seq = text.replace("\n", "\r") + ("\r" if enter else "")
        n = wintypes.DWORD()
        for ch in seq:
            arr = (INPUT_RECORD * 2)(_rec(ch, True), _rec(ch, False))
            k32.WriteConsoleInputW(wintypes.HANDLE(h), arr, 2, ctypes.byref(n))
            time.sleep(1.0 / cps if ch != "\r" else 0.3)
        k32.CloseHandle(wintypes.HANDLE(h))
    finally:
        k32.FreeConsole()
        # back to our parent's console: without one, every console program we start next (ffmpeg, tasklist) gets
        # a new console, and Windows Terminal opens a window for it that takes the foreground
        k32.AttachConsole(ctypes.c_uint32(-1).value)
