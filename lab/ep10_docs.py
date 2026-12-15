"""Episode 10 (code-along) docs captures: the real Microsoft Learn pages in a clean Chrome window.

    python ep10_docs.py start                       # Chrome in app mode (no tabs, no address bar, no profile, no
                                                    # extensions), its own throw-away profile, remote debugging on 9333
    python ep10_docs.py go <url>                    # open a page
    python ep10_docs.py zoom 1.5                    # page zoom (CSS zoom of the article is NOT used: Chrome's own zoom)
    python ep10_docs.py top "<text>" [dy]           # scroll so the first heading/element with that text is at the top (+dy px)
    python ep10_docs.py shot <name>                 # screenshot of the page area (client area of the window) -> shots/ep10/docs/<name>.png
                                                    # and <name>.boxes.json: screen boxes of marked texts (see mark)
    python ep10_docs.py box <name> "<text>" ...     # adds the pixel boxes of those texts (as they are on screen now) to <name>.boxes.json
    python ep10_docs.py stop                        # closes that Chrome (by its own process id only)

Everything here reads public documentation pages. Nothing personal is on screen: a fresh profile, app mode, and the
crop is the page area only. Hold the screen lock (lab/lock.py acquire screen ep10-write-it-back) while it runs.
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
sys.path.insert(0, os.path.join(D, "..", "videos", "tools"))
import capture  # noqa: E402

RAW = os.path.join(D, "shots", "ep10v2", "docs")
os.makedirs(RAW, exist_ok=True)
STATE = os.path.join(RAW, "state.json")
PROFILE = os.path.join(os.environ["TEMP"], "gh-ep10-chrome")
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"
PORT = 9333
X, Y, W, H = 40, 40, 1940, 1300           # the window, physical pixels, on the primary monitor


def st(**kw):
    d = json.load(open(STATE)) if os.path.exists(STATE) else {}
    if kw:
        d.update(kw)
        json.dump(d, open(STATE, "w"), indent=1)
    return d


def hwnd():
    pid = st()["pid"]
    hits = []

    def cb(h, _):
        if win32gui.IsWindowVisible(h) and win32gui.GetClassName(h).startswith("Chrome_WidgetWin"):
            _, p = win32process.GetWindowThreadProcessId(h)
            if p == pid and capture.rect(h)[2] > 400:
                hits.append(h)
    win32gui.EnumWindows(cb, None)
    return hits[0]


def start(url="https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-writeprocessmemory"):
    p = subprocess.Popen([CHROME, f"--user-data-dir={PROFILE}", "--no-first-run", "--no-default-browser-check", "--disable-extensions",
                          "--disable-sync", "--disable-features=Translate,PrivacySandboxSettings4", "--lang=en-US",
                          f"--remote-debugging-port={PORT}", f"--window-position={X},{Y}", f"--window-size={W},{H}", f"--app={url}"])
    time.sleep(4)
    # the browser process is the one listening; find it by the profile dir on its command line
    out = subprocess.run(["powershell", "-NoProfile", "-Command",
                          "Get-CimInstance Win32_Process -Filter \"Name='chrome.exe'\" | Where-Object { $_.CommandLine -like '*gh-ep10-chrome*' -and "
                          "$_.CommandLine -notlike '*--type=*' } | Select-Object -ExpandProperty ProcessId"], capture_output=True, text=True).stdout.split()
    st(pid=int(out[0]))
    h = hwnd()
    print("chrome", out[0], h, capture.rect(h), capture.rect(h, client=True))


def page():
    from playwright.sync_api import sync_playwright
    pw = sync_playwright().start()
    b = pw.chromium.connect_over_cdp(f"http://127.0.0.1:{PORT}")
    pg = b.contexts[0].pages[0]
    return pw, pg


def go(url):
    pw, pg = page()
    pg.goto(url, wait_until="networkidle")
    time.sleep(1)
    print(pg.title())
    pw.stop()


def ev(js):
    pw, pg = page()
    r = pg.evaluate(js)
    pw.stop()
    print(r)
    return r


def zoom(z):
    """Chrome's own zoom: Ctrl+0, then Ctrl+Plus presses (110, 125, 150, 175 ...)."""
    capture.front(hwnd())
    u = ctypes.windll.user32
    steps = {"1": 0, "1.1": 1, "1.25": 2, "1.5": 3, "1.75": 4, "2": 5}[z]
    for vk, n in ((0x30, 1), (0xBB, steps)):
        for _ in range(n):
            u.keybd_event(0x11, 0, 0, 0)
            u.keybd_event(vk, 0, 0, 0)
            u.keybd_event(vk, 0, 2, 0)
            u.keybd_event(0x11, 0, 2, 0)
            time.sleep(0.3)


FIND = """([t, dy]) => {
  const els = [...document.querySelectorAll('main h1, main h2, main h3, main h4, main p, main pre, main td, main dt, main li, main strong, main code, main th')];
  const e = els.find(x => x.textContent.replace(/\\s+/g, ' ').trim().startsWith(t)) || els.find(x => x.textContent.includes(t));
  if (!e) return null;
  window.scrollTo(0, window.scrollY + e.getBoundingClientRect().top - (dy || 0));
  return window.scrollY;
}"""

BOX = """(ts) => {
  const out = {};
  const walker = document.createTreeWalker(document.querySelector('main') || document.body, NodeFilter.SHOW_TEXT);
  const nodes = [];
  while (walker.nextNode()) nodes.push(walker.currentNode);
  for (const t of ts) {
    for (const n of nodes) {
      const i = n.textContent.indexOf(t);
      if (i < 0) continue;
      const r = document.createRange(); r.setStart(n, i); r.setEnd(n, i + t.length);
      const b = r.getBoundingClientRect();
      if (b.width === 0 || b.bottom < 0 || b.top > window.innerHeight) continue;
      out[t] = [b.left, b.top, b.width, b.height].map(v => v * window.devicePixelRatio);
      break;
    }
  }
  return out;
}"""


def top(text, dy="80"):
    pw, pg = page()
    r = pg.evaluate(FIND, [text, int(dy)])
    time.sleep(0.6)
    pw.stop()
    print("scrollY", r)


def box(name, *texts):
    pw, pg = page()
    b = pg.evaluate(BOX, list(texts))
    pw.stop()
    f = os.path.join(RAW, name + ".boxes.json")
    d = json.load(open(f)) if os.path.exists(f) else {}
    d.update({k: [round(v) for v in vals] for k, vals in b.items()})
    json.dump(d, open(f, "w"), indent=1)
    missing = [t for t in texts if t not in b]
    print(name, d, "MISSING:" if missing else "", missing or "")


def shot(name):
    h = hwnd()
    capture.front(h)
    win32gui.SetCursorPos((X + W + 200, Y + 200))       # the mouse away from the page (no hover effects)
    time.sleep(0.6)
    capture.grab(*capture.rect(h, client=True), os.path.join(RAW, name + ".png"))


def rec(name, steps):
    """Record the page area while running steps: w:<s>, top:<text>, go:<url>, type:<text>, key:<enter|pgdn>, wheel:<n>."""
    sys.path.insert(0, D)
    import ep06_cap as e
    h = hwnd()
    capture.front(h)
    win32gui.SetCursorPos((X + W + 200, Y + 200))
    x, y, w, hh = capture.rect(h, client=True)
    e.RAW = RAW
    log = []
    with e.Rec(name, x, y, w, hh) as r:
        for s in steps.split(" ;; "):
            op, _, arg = s.partition(":")
            log.append(f"{time.time() - r.t0:7.2f} {s}")
            if op == "w":
                time.sleep(float(arg))
            elif op == "top":
                top(arg)
            elif op == "go":
                go(arg)
            elif op == "click":
                cx, cy = map(int, arg.split(","))
                win32gui.SetCursorPos((x + cx, y + cy))
                time.sleep(0.4)
                ctypes.windll.user32.mouse_event(2, 0, 0, 0, 0)
                ctypes.windll.user32.mouse_event(4, 0, 0, 0, 0)
                time.sleep(0.3)
                win32gui.SetCursorPos((X + W + 200, Y + 200))
            elif op == "type":
                typ(arg)
            elif op == "key":
                vk = {"enter": 0x0D, "pgdn": 0x22, "down": 0x28}[arg]
                ctypes.windll.user32.keybd_event(vk, 0, 0, 0)
                ctypes.windll.user32.keybd_event(vk, 0, 2, 0)
            elif op == "smooth":
                smooth(*arg.split("|"))
            log[-1] += f"   (done {time.time() - r.t0:.2f})"
        time.sleep(1.0)
    open(os.path.join(RAW, name + ".steps.txt"), "w").write("\n".join(log) + "\n")
    print("\n".join(log))


def smooth(text, secs="1.5", dy="80"):
    """Scroll smoothly (in small steps) until the element with that text is at the top."""
    pw, pg = page()
    target = pg.evaluate("""([t, dy]) => {
      const els = [...document.querySelectorAll('main h1, main h2, main h3, main h4, main p, main pre, main td, main dt, main li, main strong, main th')];
      const e = els.find(x => x.textContent.replace(/\\s+/g, ' ').trim().startsWith(t)) || els.find(x => x.textContent.includes(t));
      return e ? window.scrollY + e.getBoundingClientRect().top - dy : null; }""", [text, int(dy)])
    y0 = pg.evaluate("window.scrollY")
    n = int(float(secs) * 30)
    for i in range(1, n + 1):
        f = i / n
        f = f * f * (3 - 2 * f)
        pg.evaluate(f"window.scrollTo(0, {y0 + (target - y0) * f})")
        time.sleep(1 / 30)
    pw.stop()


def typ(text, cps=9):
    u = ctypes.windll.user32
    for ch in text:
        send_unicode(ch)
        time.sleep(1 / cps)


class KI(ctypes.Structure):
    _fields_ = [("wVk", ctypes.c_ushort), ("wScan", ctypes.c_ushort), ("dwFlags", ctypes.c_ulong), ("time", ctypes.c_ulong),
                ("dwExtraInfo", ctypes.c_size_t)]


class INPUT(ctypes.Structure):
    class _U(ctypes.Union):
        _fields_ = [("ki", KI), ("pad", ctypes.c_byte * 32)]
    _anonymous_ = ("u",)
    _fields_ = [("type", ctypes.c_ulong), ("u", _U)]


def send_unicode(ch):
    for flags in (4, 4 | 2):          # KEYEVENTF_UNICODE, then | KEYUP
        i = INPUT(type=1)
        i.ki = KI(0, ord(ch), flags, 0, 0)
        ctypes.windll.user32.SendInput(1, ctypes.byref(i), ctypes.sizeof(INPUT))


def stop():
    pid = st().get("pid")
    if pid:
        subprocess.run(["taskkill", "/F", "/T", "/PID", str(pid)], capture_output=True)
    print("stopped")


FUN = dict(start=start, go=go, ev=ev, zoom=zoom, top=top, box=box, shot=shot, rec=rec, smooth=smooth, stop=stop)

if __name__ == "__main__":
    FUN[sys.argv[1]](*sys.argv[2:])
