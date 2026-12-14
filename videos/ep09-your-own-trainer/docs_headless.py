"""Episode 9, remake 1: the docs stills the review asked for (OpenProcess Requirements, Module32FirstW / NextW,
Process32NextW, and the Requirements rows of GetModuleHandleW, GetLastError, FormatMessageW).

The real learn.microsoft.com pages, rendered by a headless Chrome (fresh throw-away profile: no sign-in, no history,
no extensions; nothing on the desktop, no screen lock needed). Viewport 1213 x 634 CSS pixels at scale 1.5, so a still
is 1820 x 951 like the window stills of the first session, without the window's title bar.
Writes lab/shots/ep09v2/docs/<name>.png and <name>.json ({"url", "anchor", "rects": {phrase: [x, y, w, h]}}), with the
box of every phrase measured in the page itself (only matches that are inside the still count).

    python docs_headless.py text            # print the Syntax / Return value / Requirements text of each page
    python docs_headless.py shot [names]    # take the stills
"""
import json
import re
import sys
import time
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "lab" / "shots" / "ep09v2" / "docs"
API = "https://learn.microsoft.com/en-us/windows/win32/api/"
VW, VH, DPR = 1213, 634, 1.5

PAGES = {
    "open": API + "processthreadsapi/nf-processthreadsapi-openprocess",
    "mfirst": API + "tlhelp32/nf-tlhelp32-module32firstw",
    "mnext": API + "tlhelp32/nf-tlhelp32-module32nextw",
    "pnext": API + "tlhelp32/nf-tlhelp32-process32nextw",
    "gmh": API + "libloaderapi/nf-libloaderapi-getmodulehandlew",
    "gle": API + "errhandlingapi/nf-errhandlingapi-getlasterror",
    "fmt": API + "winbase/nf-winbase-formatmessagew",
}
# still name: (page, heading or text to scroll to the top, offset in CSS px above it, phrases to box)
SHOTS = {
    "open_req": ("open", "Requirements", 40, ["processthreadsapi.h (include Windows.h on Windows Server 2003, Windows Vista, Windows 7, Windows Server 2008 Windows Server 2008 R2)", "Kernel32.lib"]),
    "mfirst_syntax": ("mfirst", "Syntax", 40, ["BOOL Module32FirstW(", "[in, out] LPMODULEENTRY32W lpme"]),
    "mfirst_ret": ("mfirst", "Return value", 40,
                   ["Returns TRUE if the first entry of the module list has been copied to the buffer or FALSE otherwise."]),
    "mfirst_req": ("mfirst", "Requirements", 40, ["tlhelp32.h", "Kernel32.lib"]),
    "mnext_req": ("mnext", "Requirements", 40, ["tlhelp32.h", "Kernel32.lib"]),
    "pnext_syntax": ("pnext", "Syntax", 40, ["BOOL Process32NextW(", "[out] LPPROCESSENTRY32W lppe"]),
    "pnext_req": ("pnext", "Requirements", 40, ["tlhelp32.h", "Kernel32.lib"]),
    "gmh_req": ("gmh", "Requirements", 40, ["libloaderapi.h (include Windows.h)", "Kernel32.lib"]),
    "gle_req": ("gle", "Requirements", 40, ["errhandlingapi.h (include Windows.h)", "Kernel32.lib"]),
    "fmt_req": ("fmt", "Requirements", 40, ["winbase.h (include Windows.h)", "Kernel32.lib"]),
}

TEXT_JS = """() => (document.querySelector('main') || document.body).innerText"""
_OLD_TEXT_JS = """() => {
  const out = [];
  for (const h of document.querySelectorAll('main h2')) {
    if (!['Syntax', 'Parameters', 'Return value', 'Requirements', 'Remarks'].includes(h.textContent.trim())) continue;
    let t = '', n = h.nextElementSibling;
    while (n && n.tagName !== 'H2') { t += n.innerText + '\\n'; n = n.nextElementSibling; }
    out.push('## ' + h.textContent.trim() + '\\n' + t.trim());
  }
  return out.join('\\n\\n');
}"""

SCROLL_JS = """([what, off]) => {
  const h = [...document.querySelectorAll('main h2')].find(e => e.textContent.trim() === what);
  if (!h) return 'not found';
  window.scrollTo(0, 0);
  window.scrollBy(0, h.getBoundingClientRect().top - off);
  return 'ok ' + Math.round(window.scrollY);
}"""

# boxes of each phrase that is fully inside the viewport, in screenshot pixels (first visible match)
RECTS_JS = """(phrases) => {
  const out = {};
  const walk = document.createTreeWalker(document.querySelector('main') || document.body, NodeFilter.SHOW_TEXT);
  const nodes = []; let all = '';
  while (walk.nextNode()) { nodes.push([walk.currentNode, all.length]); all += walk.currentNode.nodeValue; }
  const norm = s => s.replace(/\\s+/g, ' ');
  for (const ph of phrases) {
    out[ph] = null;
    // search on the text with whitespace runs kept as they are, but compare normalised
    let from = 0;
    while (true) {
      const flat = all;   // positions in the raw text
      let i = -1;
      for (let k = from; k <= flat.length - ph.length; k++) {
        if (flat[k] !== ph[0]) continue;
        // match allowing any whitespace run for a space in the phrase
        let a = k, b = 0;
        while (b < ph.length && a < flat.length) {
          if (/\\s/.test(ph[b])) { if (!/\\s/.test(flat[a])) break; while (a < flat.length && /\\s/.test(flat[a])) a++; while (b < ph.length && /\\s/.test(ph[b])) b++; }
          else if (flat[a] === ph[b]) { a++; b++; } else break;
        }
        if (b === ph.length) { i = k; var end = a; break; }
      }
      if (i < 0) break;
      const loc = p => { let j = nodes.length - 1; while (nodes[j][1] > p) j--; return [nodes[j][0], p - nodes[j][1]]; };
      const [sa, so] = loc(i), [ea, eo] = loc(end - 1);
      const r = document.createRange(); r.setStart(sa, so); r.setEnd(ea, eo + 1);
      const q = r.getBoundingClientRect();
      if (q.width > 0 && q.top >= 0 && q.bottom <= window.innerHeight) {
        out[ph] = [q.left, q.top, q.width, q.height].map(v => Math.round(v * window.devicePixelRatio));
        break;
      }
      from = i + 1;
    }
  }
  return out;
}"""


def browser(pw):
    b = pw.chromium.launch(channel="chrome", headless=True, args=["--lang=en-US"])
    c = b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=DPR, locale="en-US",
                      color_scheme="light", timezone_id="UTC")
    return b, c.new_page()


def main():
    from playwright.sync_api import sync_playwright
    mode, only = sys.argv[1], sys.argv[2:]
    with sync_playwright() as pw:
        b, pg = browser(pw)
        cur = None
        if mode == "text":
            for name, url in PAGES.items():
                if only and name not in only:
                    continue
                pg.goto(url, wait_until="networkidle")
                t = pg.evaluate(TEXT_JS)
                keep = []
                for sec in re.split(r"\n(?=(?:Syntax|Parameters|Return value|Remarks|Requirements|See also)\n)", t):
                    if sec.split("\n", 1)[0] in ("Syntax", "Return value", "Requirements"):
                        keep.append(sec.strip())
                print(f"==================== {name}  {url}\n" + "\n\n".join(keep) + "\n")
        else:
            for name, (page, head, off, phrases) in SHOTS.items():
                if only and name not in only:
                    continue
                url = PAGES[page]
                if url != cur:
                    pg.goto(url, wait_until="networkidle")
                    time.sleep(1.5)
                    # the left table of contents collapsed, as in the window stills of the first session
                    btn = pg.locator('button[data-bi-name="toc-collapse"]')
                    if btn.count() and btn.first.is_visible():
                        btn.first.click()
                        time.sleep(0.8)
                    cur = url
                print(name, pg.evaluate(SCROLL_JS, [head, off]))
                time.sleep(0.8)
                pg.screenshot(path=str(OUT / f"{name}.png"))
                rects = pg.evaluate(RECTS_JS, phrases)
                (OUT / f"{name}.json").write_text(json.dumps({"url": url, "anchor": head, "rects": rects,
                                                              "client": None, "headless": f"{VW}x{VH} at {DPR}x"},
                                                             indent=1), encoding="utf-8")
                miss = [k for k, v in rects.items() if not v]
                print("   ", "MISSING: " + str(miss) if miss else "all phrases boxed")
        b.close()


if __name__ == "__main__":
    main()
