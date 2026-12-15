"""Episode 11 (code-along remake): screenshots of the real documentation pages, in a clean Chrome window
(ep11_vs.py web: its own empty profile, app mode, so no tabs, bookmarks, profile icon or extensions).
Hold the screen lock. Writes lab/shots/ep11v2/d_*.png and d_urls.txt (which page each shot is).

    python ep11_docs.py            # every page
    python ep11_docs.py d_vq_syntax d_mbi_state   # only these shots
"""
import json
import os
import sys
import time

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import ep11_vs as v  # noqa: E402

LEARN = "https://learn.microsoft.com/en-us/windows/win32/"
CPPREF = "https://en.cppreference.com/w/cpp/"
SHOTS = [
    # name, url, scroll target (text on the page, or a CSS selector), offset from the top of the window
    ("d_stoul", CPPREF + "string/basic_string/stoul", "Defined in header", 20),
    ("d_stoul_params", CPPREF + "string/basic_string/stoul", "#Parameters", 40),
    ("d_stoul_exc", CPPREF + "string/basic_string/stoul", "#Exceptions", 40),
    ("d_string", CPPREF + "string/basic_string", "Defined in header", 20),
    ("d_string_w", CPPREF + "string/basic_string", "@std::basic_string<wchar_t>", 400),
    ("d_vector", CPPREF + "container/vector", "Defined in header", 20),
    ("d_modentry", LEARN + "api/tlhelp32/ns-tlhelp32-moduleentry32w", "#syntax", 20),
    ("d_modentry_members", LEARN + "api/tlhelp32/ns-tlhelp32-moduleentry32w", "The base address of the module in the context", 160),
    ("d_rpm_param", LEARN + "api/memoryapi/nf-memoryapi-readprocessmemory", "A pointer to a buffer that receives the contents", 200),
    ("d_rpm_ret", LEARN + "api/memoryapi/nf-memoryapi-readprocessmemory", "If the function succeeds, the return value is nonzero", 160),
    ("d_vq_search", "https://learn.microsoft.com/en-us/search/?terms=VirtualQueryEx", "VirtualQueryEx function", 300),
    ("d_vq_syntax", LEARN + "api/memoryapi/nf-memoryapi-virtualqueryex", "#syntax", 20),
    ("d_vq_params", LEARN + "api/memoryapi/nf-memoryapi-virtualqueryex", "A handle to the process whose memory information is queried", 120),
    ("d_vq_ret", LEARN + "api/memoryapi/nf-memoryapi-virtualqueryex", "The return value is the actual number of bytes", 160),
    ("d_vq_remarks", LEARN + "api/memoryapi/nf-memoryapi-virtualqueryex", "provides information about a region of consecutive pages", 140),
    ("d_vq_req", LEARN + "api/memoryapi/nf-memoryapi-virtualqueryex", "Minimum supported client", 220),
    ("d_mbi", LEARN + "api/winnt/ns-winnt-memory_basic_information", "#syntax", 20),
    ("d_mbi_members", LEARN + "api/winnt/ns-winnt-memory_basic_information", "A pointer to the base address of the region of pages.", 120),
    ("d_mbi_state", LEARN + "api/winnt/ns-winnt-memory_basic_information", "The state of the pages in the region", 120),
    ("d_prot", LEARN + "memory/memory-protection-constants", "Enables execute access to the committed region of pages", 200),
    ("d_prot_ro", LEARN + "memory/memory-protection-constants", "Disables all access to the committed region of pages", 140),
    ("d_prot_guard", LEARN + "memory/memory-protection-constants", "Pages in the region become guard pages", 160),
]


HI = {'d_stoul': 'Defined in header|std::size_t* pos = nullptr, int base = 10 );',
      'd_stoul_params': 'the string to convert|address of an integer to store the number of characters processed|the number base',
      'd_stoul_exc': 'if no conversion could be performed',
      'd_string': 'Defined in header|std::basic_string<wchar_t>',
      'd_vector': 'Defined in header|The elements are stored contiguously',
      'd_modentry': 'BYTE    *modBaseAddr;|DWORD   modBaseSize;',
      'd_modentry_members': 'The base address of the module in the context of the owning process.|The size of the module, in bytes.',
      'd_rpm_param': '[out] lpNumberOfBytesRead|A pointer to a variable that receives the number of bytes transferred into the specified buffer.',
      'd_rpm_ret': 'The function fails if the requested read operation crosses into an area of the process that is inaccessible.|If the function fails, the return value is 0 (zero).',
      'd_vq_syntax': '[in]           HANDLE                    hProcess,|[in, optional] LPCVOID                   lpAddress,|[out]          PMEMORY_BASIC_INFORMATION lpBuffer,|[in]           SIZE_T                    dwLength',
      'd_vq_params': 'The handle must have been opened with the PROCESS_QUERY_INFORMATION access right|This value is rounded down to the next page boundary.',
      'd_vq_ret': 'The return value is the actual number of bytes returned in the information buffer.|If the function fails, the return value is zero.',
      'd_vq_remarks': 'provides information about a region of consecutive pages beginning at a specified address that share the following attributes:|The function returns the attributes and the size of the region of pages with matching attributes, in bytes.',
      'd_vq_req': 'memoryapi.h (include Windows.h, Memoryapi.h)|onecore.lib|Kernel32.dll',
      'd_vq_search': 'VirtualQueryEx function (memoryapi.h) - Win32 apps',
      'd_string_w': 'std::wstring|std::basic_string<wchar_t>',
      'd_mbi': 'PVOID  BaseAddress;|SIZE_T RegionSize;|DWORD  State;|DWORD  Protect;',
      'd_mbi_members': 'A pointer to the base address of the region of pages.|The size of the region beginning at the base address in which all pages have identical attributes, in bytes.',
      'd_mbi_state': 'MEM_COMMIT|MEM_FREE|Indicates free pages not accessible to the calling process and available to be allocated.',
      'd_prot': 'PAGE_EXECUTE_READ|PAGE_EXECUTE_READWRITE',
      'd_prot_ro': 'PAGE_NOACCESS|Disables all access to the committed region of pages.|PAGE_READONLY|Enables read-only or read/write access to the committed region of pages.',
      'd_prot_guard': 'PAGE_GUARD|Guard pages thus act as a one-time access alarm.'}


def main(only):
    v.web(SHOTS[0][1])
    time.sleep(3)
    cur = None
    log = []
    for name, url, target, off in SHOTS:
        if only and name not in only:
            continue
        if url != cur:
            v.webgo(url)
            cur = url
            time.sleep(1.5)
        v.webscroll(target, str(off))
        time.sleep(1.0)
        v.webshot(name)
        if name in HI:
            v.webrects(name, HI[name])
        log.append(f"{name}  {url}  (scrolled to: {target})")
    with open(os.path.join(v.RAW, "d_urls.txt"), "a", encoding="utf-8") as f:
        f.write("\n".join(log) + "\n")


SCROLL_JS = """([what, off]) => {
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


def headless(only, width=1280, height=720, dpr=1.5):
    """The same pages without a window: Chrome renders each page off screen at width x height CSS pixels, scale dpr
    (1920 x 1080 images). What it draws is the page's own content, the same as a window's client area. No screen
    lock needed. Fresh profile every run: no history, no sign-in, no extensions."""
    from playwright.sync_api import sync_playwright
    log = []
    with sync_playwright() as pw:
        b = pw.chromium.launch(executable_path=v.CHROME, headless=True)
        ctx = b.new_context(viewport={"width": width, "height": height}, device_scale_factor=dpr, locale="en-US")
        pg = ctx.new_page()
        cur = None
        for name, url, target, off in SHOTS:
            if only and name not in only:
                continue
            if url != cur:
                pg.goto(url, wait_until="networkidle")
                time.sleep(1.5)
                cur = url
            pg.evaluate("window.scrollTo(0, 0)")
            if target.startswith("@"):      # a phrase anywhere in the text (it may span several elements)
                r = pg.evaluate(v.RECTS_JS, [target[1:]])[target[1:]]
                pg.evaluate(f"window.scrollBy(0, {r[0][1] / dpr - off})")
                print(name, "phrase", r[0])
            else:
                print(name, pg.evaluate(SCROLL_JS, [target, off]))
            time.sleep(0.8)
            pg.screenshot(path=os.path.join(v.RAW, name + ".png"))
            if name in HI:
                r = pg.evaluate(v.RECTS_JS, HI[name].split("|"))
                json.dump(r, open(os.path.join(v.RAW, name + ".rects.json"), "w"), indent=1)
                miss = [k for k, val in r.items() if not val]
                if miss:
                    print("  not on screen:", miss)
            log.append(f"{name}  {url}  (scrolled to: {target}; headless Chrome {width}x{height} at {dpr}x)")
        b.close()
    with open(os.path.join(v.RAW, "d_urls.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join(log) + "\n")


if __name__ == "__main__":
    if sys.argv[1:2] == ["headless"]:
        headless(sys.argv[2:])
    else:
        main(sys.argv[1:])
