"""Episode 10 docs stills and the search flipbook, from the real Microsoft Learn pages, in Chrome without a window.

    python ep10_docs_hl.py pages              # every page: a full-page PNG (1280 CSS px wide at 1.5x = 1920 px) and
                                              # <name>.boxes.json: the page-pixel box of every phrase build.py marks
    python ep10_docs_hl.py search             # the search on learn.microsoft.com, typed one key at a time: one PNG per
                                              # step plus search.steps.json (what was on screen when), for prep_clips.py

The pages are the live public pages, rendered by the installed Google Chrome (Playwright, channel "chrome") with a
fresh profile: no tabs, no address bar, no extensions, nobody signed in. Nothing here needs the screen lock: no window
is opened on the desktop. Output: lab/shots/ep10v2/docs/.
"""
import json
import os
import sys
import time

D = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(D, "shots", "ep10v2", "docs")
os.makedirs(OUT, exist_ok=True)
VW, VH, DPR = 1280, 720, 1.5
API = "https://learn.microsoft.com/en-us/windows/win32/api/"
PAGES = {
    "wpm": (API + "memoryapi/nf-memoryapi-writeprocessmemory",
            ["WriteProcessMemory function (memoryapi.h)", "BOOL WriteProcessMemory(", "[in]  HANDLE  hProcess,",
             "[in]  LPVOID  lpBaseAddress,", "[in]  LPCVOID lpBuffer,", "[in]  SIZE_T  nSize,",
             "[out] SIZE_T  *lpNumberOfBytesWritten", "The handle must have PROCESS_VM_WRITE and PROCESS_VM_OPERATION access to the process.",
             "If lpNumberOfBytesWritten is NULL, the parameter is ignored.",
             "If the function succeeds, the return value is nonzero.", "If the function fails, the return value is 0 (zero). To get extended error information, call GetLastError.",
             "The function fails if the requested write operation crosses into an area of the process that is inaccessible.",
             "Before data transfer occurs, the system verifies that all data in the base address and memory of the specified size is accessible for write access, and if it is not accessible, the function fails.",
             "memoryapi.h (include Windows.h)", "onecore.lib", "Kernel32.dll",
             "Minimum supported client", "A handle to the process memory to be modified."]),
    "rpm": (API + "memoryapi/nf-memoryapi-readprocessmemory",
            ["BOOL ReadProcessMemory(", "[in]  LPCVOID lpBaseAddress,", "[out] LPVOID  lpBuffer,"]),
    "rights": ("https://learn.microsoft.com/en-us/windows/win32/procthread/process-security-and-access-rights",
               ["PROCESS_VM_OPERATION (0x0008)", "Required to perform an operation on the address space of a process (see VirtualProtectEx and WriteProcessMemory).",
                "PROCESS_VM_READ (0x0010)", "PROCESS_VM_WRITE (0x0020)", "Required to write to memory in a process using WriteProcessMemory.",
                "PROCESS_QUERY_LIMITED_INFORMATION (0x1000)",
                "Required to retrieve certain information about a process (see GetExitCodeProcess, GetPriorityClass, IsProcessInJob, QueryFullProcessImageName)."]),
    "gaks": (API + "winuser/nf-winuser-getasynckeystate",
             ["SHORT GetAsyncKeyState(", "[in] int vKey", "Virtual Key Codes",
              "The most significant bit of the return value is set if the specified key is currently down.",
              "but the value is unreliable", "should not be relied upon", "For backward compatibility,",
              "winuser.h (include Windows.h)", "User32.lib", "User32.dll", "Minimum supported client"]),
    "vk": ("https://learn.microsoft.com/en-us/windows/win32/inputdev/virtual-key-codes",
           ["VK_END", "VK_F7", "VK_F8", "0x23", "0x76", "0x77"]),
    "vpe": (API + "memoryapi/nf-memoryapi-virtualprotectex",
            ["VirtualProtectEx function (memoryapi.h)",
             "Changes the protection on a region of committed pages in the virtual address space of a specified process.",
             "BOOL VirtualProtectEx(", "[in]  HANDLE hProcess,", "[in]  LPVOID lpAddress,", "[in]  SIZE_T dwSize,",
             "[in]  DWORD  flNewProtect,", "[out] PDWORD lpflOldProtect",
             "The handle must have the PROCESS_VM_OPERATION access right.", "For more information, see Process Security and Access Rights.",
             "a 2-byte range straddling a page boundary causes the protection attributes of both pages to be changed",
             "memory protection constants", "If this parameter is NULL or does not point to a valid variable, the function fails.",
             "FlushInstructionCache once the code has been set in place", "If the function succeeds, the return value is nonzero.", "If the function fails, the return value is zero. To get extended error information, call GetLastError.", "memoryapi.h (include Windows.h, Memoryapi.h)", "onecore.lib", "Kernel32.dll", "Minimum supported client"]),
    "memprot": ("https://learn.microsoft.com/en-us/windows/win32/memory/memory-protection-constants",
                ["PAGE_EXECUTE_READ", "0x20", "An attempt to write to the committed region results in an access violation.##2",
                 "PAGE_EXECUTE_READWRITE", "0x40", "Enables execute, read-only, or read/write access to the committed region of pages."]),
    "fic": (API + "processthreadsapi/nf-processthreadsapi-flushinstructioncache",
            ["BOOL FlushInstructionCache(", "[in] HANDLE  hProcess,", "[in] LPCVOID lpBaseAddress,", "[in] SIZE_T  dwSize",
             "The CPU cannot detect the change, and may execute the old code it cached.", "If the function succeeds, the return value is nonzero.", "If the function fails, the return value is zero. To get extended error information, call GetLastError.", "Applications should call",
             "processthreadsapi.h (include Windows.h)", "Kernel32.lib", "Kernel32.dll", "Minimum supported client"]),
    "gecp": (API + "processthreadsapi/nf-processthreadsapi-getexitcodeprocess",
             ["BOOL GetExitCodeProcess(", "[in]  HANDLE  hProcess,", "[out] LPDWORD lpExitCode",
              "PROCESS_QUERY_INFORMATION or PROCESS_QUERY_LIMITED_INFORMATION", "the status returned is STILL_ACTIVE", "This function returns immediately.", "If the function succeeds, the return value is nonzero.", "If the function fails, the return value is zero. To get extended error information, call GetLastError.", 
              "should not use STILL_ACTIVE (259) as an error code", "processthreadsapi.h (include Windows.h on", "Kernel32.lib", "Kernel32.dll", "Minimum supported client"]),
    # the calls episode 9's four functions make, kept in the trainer: their Requirements rows (REQ below)
    "openprocess": (API + "processthreadsapi/nf-processthreadsapi-openprocess", []),
    "ctsnap": (API + "tlhelp32/nf-tlhelp32-createtoolhelp32snapshot", []),
    "p32first": (API + "tlhelp32/nf-tlhelp32-process32firstw", []),
    "p32next": (API + "tlhelp32/nf-tlhelp32-process32nextw", []),
    "m32first": (API + "tlhelp32/nf-tlhelp32-module32firstw", []),
    "m32next": (API + "tlhelp32/nf-tlhelp32-module32nextw", []),
    "closehandle": (API + "handleapi/nf-handleapi-closehandle", []),
    "gle": (API + "errhandlingapi/nf-errhandlingapi-getlasterror", []),
    "fmw": (API + "winbase/nf-winbase-formatmessagew", []),
    "sleep": (API + "synchapi/nf-synchapi-sleep", []),
}

# The Requirements table's rows (Header, Library, DLL, ...): box of the whole row and the value's text, as "req:<row>".
REQ = """() => {
  const out = {};
  const h = document.querySelector('h2#requirements');
  if (!h) return out;
  let el = (h.nextElementSibling ? h : h.parentElement).nextElementSibling;   // Learn wraps each h2 in a div
  while (el && el.tagName !== 'TABLE' && !el.querySelector('table')) el = el.nextElementSibling;
  if (!el) return out;
  const t = el.tagName === 'TABLE' ? el : el.querySelector('table');
  const tr0 = t.getBoundingClientRect();
  out['req:table'] = {box: [tr0.left, tr0.top + window.scrollY, tr0.width, tr0.height].map(v => Math.round(v * window.devicePixelRatio)), text: ''};
  for (const tr of t.querySelectorAll('tr')) {
    const c = tr.querySelectorAll('td, th');
    if (c.length < 2) continue;
    const r = tr.getBoundingClientRect();
    out['req:' + c[0].innerText.trim()] = {box: [r.left, r.top + window.scrollY, r.width, r.height].map(v => Math.round(v * window.devicePixelRatio)),
                                           text: c[1].innerText.trim().replace(/\s+/g, ' ')};
  }
  return out;
}"""

# The text of one section (h2 id), to copy exact phrases from: python ep10_docs_hl.py text <page> <section id>
SECTION = """(id) => {
  const h = document.querySelector('h2#' + id);
  if (!h) return null;
  let s = '', el = (h.nextElementSibling ? h : h.parentElement).nextElementSibling;
  while (el && el.tagName !== 'H2' && !el.querySelector('h2')) { s += el.innerText + String.fromCharCode(10); el = el.nextElementSibling; }
  return s;
}"""

BOX = """(ts) => {
  const out = {};
  const root = document.querySelector('main') || document.body;
  const norm = s => s.replace(/\\s+/g, ' ');
  for (const tt of ts) {
    const [t, nth] = tt.split('##');      // "text##2": its second occurrence
    const want = nth ? parseInt(nth) : 1;
    // the text may span several text nodes (links, <code>): search the element text, then map back to a Range
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT);
    const nodes = []; let all = '';
    while (walker.nextNode()) { const n = walker.currentNode; nodes.push([n, all.length]); all += n.textContent; }
    const flat = all.replace(/\\s/g, ' ');
    let i = -1;
    for (let q = 0; q < want; q++) i = flat.indexOf(t, i + 1);
    if (i < 0) {   // whitespace-insensitive: collapse runs of spaces on both sides
      const map = []; let c = '';
      for (let k = 0; k < flat.length; k++) { if (flat[k] === ' ' && c.endsWith(' ')) continue; map.push(k); c += flat[k]; }
      const j = c.indexOf(norm(t)); if (j < 0) continue;
      i = map[j]; var end = map[j + norm(t).length - 1] + 1;
    } else { var end = i + t.length; }
    const at = (pos) => { for (let k = nodes.length - 1; k >= 0; k--) if (nodes[k][1] <= pos) return [nodes[k][0], pos - nodes[k][1]]; };
    const r = document.createRange();
    const [a, ao] = at(i), [b, bo] = at(end - 1);
    r.setStart(a, ao); r.setEnd(b, bo + 1);
    const rects = [...r.getClientRects()].filter(q => q.width > 0);
    out[tt] = rects.map(q => [q.left, q.top + window.scrollY, q.width, q.height].map(v => Math.round(v * window.devicePixelRatio)));
  }
  return out;
}"""


def browser(pw):
    return pw.chromium.launch(channel="chrome", headless=True, args=["--lang=en-US"])


def ctx(b):
    return b.new_context(viewport={"width": VW, "height": VH}, device_scale_factor=DPR, locale="en-US",
                         color_scheme="light", timezone_id="UTC")


def settle(pg):
    pg.wait_for_load_state("networkidle")
    time.sleep(1.5)


def pages(*only):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = browser(pw)
        c = ctx(b)
        pg = c.new_page()
        for name, (url, texts) in PAGES.items():
            if only and name not in only:
                continue
            pg.goto(url)
            settle(pg)
            pg.screenshot(path=os.path.join(OUT, name + ".png"), full_page=True)
            boxes = pg.evaluate(BOX, texts)
            req = pg.evaluate(REQ)
            for k_, v_ in req.items():
                boxes[k_] = [v_["box"]]
            json.dump({"url": url, "title": pg.title(), "dpr": DPR, "boxes": boxes, "req": {k_: v_["text"] for k_, v_ in req.items()}},
                      open(os.path.join(OUT, name + ".boxes.json"), "w"), indent=1)
            miss = [t for t in texts if t not in boxes]
            print(name, pg.title(), "missing:" if miss else "all phrases found", miss or "")
        b.close()


def search():
    """learn.microsoft.com, the search box in the header, WriteProcessMemory typed, Enter, the first result clicked."""
    from playwright.sync_api import sync_playwright
    steps, n = [], [0]
    with sync_playwright() as pw:
        b = browser(pw)
        c = ctx(b)
        pg = c.new_page()

        def snap(what, hold):
            f = f"search_{n[0]:03d}.png"
            pg.screenshot(path=os.path.join(OUT, f))
            steps.append({"png": f, "what": what, "hold": hold})
            n[0] += 1

        pg.goto("https://learn.microsoft.com/en-us/windows/win32/")
        settle(pg)
        snap("windows app development docs", 1.2)
        opener = pg.locator("button[aria-label='Open search']").filter(visible=True).first
        opener.hover()
        time.sleep(0.4)
        snap("the search button", 0.6)
        opener.click()
        time.sleep(0.8)
        box = pg.locator("input[aria-label='Search']").filter(visible=True).first
        box.click()
        time.sleep(0.5)
        snap("search box", 0.5)
        for ch in "WriteProcessMemory":
            box.type(ch)
            time.sleep(0.25)
            snap("typed " + ch, 0.11)
        time.sleep(1.2)
        snap("suggestions", 0.8)
        box.press("Enter")
        settle(pg)
        snap("results", 2.0)
        first = pg.locator("a:has-text('WriteProcessMemory function')").first
        print("first result:", first.inner_text(), first.get_attribute("href"))
        first.hover()
        time.sleep(0.4)
        snap("hover first result", 0.6)
        first.click()
        settle(pg)
        snap("the page", 2.0)
        print("landed on", pg.url, pg.title())
        b.close()
    json.dump(steps, open(os.path.join(OUT, "search.steps.json"), "w"), indent=1)


def text(name, *ids):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        b = browser(pw)
        pg = ctx(b).new_page()
        pg.goto(PAGES[name][0])
        settle(pg)
        for i in ids:
            print(f"--- {name} #{i}\n{pg.evaluate(SECTION, i)}")
        print("--- req", json.dumps({k_: v_["text"] for k_, v_ in pg.evaluate(REQ).items()}))
        b.close()


if __name__ == "__main__":
    {"pages": pages, "search": search, "text": text}[sys.argv[1]](*sys.argv[2:])
