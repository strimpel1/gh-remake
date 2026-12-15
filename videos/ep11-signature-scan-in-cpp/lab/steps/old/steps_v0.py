"""The code-along of episode 11 as edit steps, applied to episode 10's trainer (start.cpp).

Every step is a list of edits that Visual Studio receives as real key presses in the capture session
(lab/ep11_vs.py in the repo's lab folder types them), and that this file applies to text, so the file on disk
after each step is known exactly. `python steps.py` writes state_<n>_<id>.cpp for every step and checks that the
last one equals ../trainer.cpp.

Edits (anchor = the whole line, without its indent; (anchor, k) = its k-th occurrence):
    ("after", anchor, text)        new lines below the anchor line
    ("before", anchor, text)       new lines above it
    ("sub", anchor, old, new)      replace one piece of that line
    ("del", anchor, n)             delete n lines, starting at the anchor line
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent

INCLUDES = """\
#include <cstdint>      // uint8_t, uintptr_t: integers with an exact size
"""

TABLE = """\

// What the trainer knows about each program: no address, only what the code looks like.
struct Cheat {
    const wchar_t* exe;
    const wchar_t* signature;   // hex bytes, ?? = any byte (episode 8)
    uint8_t patch[4];           // what to write where the signature starts
    size_t size;                // how many bytes of patch
};

const Cheat CHEATS[] = {
    {L"findme.exe",
     L"F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 ?? ?? ?? ??",
     {0x90, 0x90, 0x90, 0x90}, 4},
    {L"ac_client.exe", L"FF 08 8D 44 24 1C", {0x90, 0x90}, 2},
};"""

PICK = """\
    const Cheat* c = nullptr;                   // the row named on the command line
    for (const Cheat& x : CHEATS)
        if (argc > 1 && _wcsicmp(argv[1], x.exe) == 0) c = &x;
    if (c == nullptr) {
        printf("usage: trainer.exe findme.exe or ac_client.exe [signature]\\n");
        return 1;
    }"""

PARSE = """\
// "F3 0F ?? C8" -> bytes F3 0F 00 C8 and mask "xx?x" (x: must match, ?: any byte)
bool parse_signature(const std::wstring& text,
                     std::vector<uint8_t>& bytes, std::string& mask) {
    size_t i = 0;
    while (i < text.size()) {
        if (text[i] == L' ') { i++; continue; }            // skip the spaces between words
        size_t end = text.find(L' ', i);                    // a word ends at the next space
        if (end == std::wstring::npos) end = text.size();   // ... or at the end of the text
        std::wstring word = text.substr(i, end - i);
        i = end;
        if (word == L"??") {                                // a wildcard: any byte matches
            bytes.push_back(0);
            mask += '?';
            continue;
        }
        size_t used = 0;
        unsigned long value = 0;
        try {
            value = std::stoul(word, &used, 16);    // base 16: "C8" -> 200
        } catch (...) {                         // no hex digit at all: stoul throws
            used = 0;
        }
        if (word.size() != 2 || used != 2) {
            printf("not a byte: %ls\\n", word.c_str());
            return false;
        }
        bytes.push_back((uint8_t)value);
        mask += 'x';
    }
    return !bytes.empty();
}
"""

STD = """\
#include <string>       // std::string, std::wstring, std::stoul
#include <vector>       // std::vector: an array that can grow while the program runs"""

USE_PARSE = """\
    bool scan_only = argc > 2;                  // your own signature: scan, patch nothing
    std::vector<uint8_t> bytes;
    std::string mask;
    if (!parse_signature(scan_only ? argv[2] : c->signature, bytes, mask)) return 1;
    for (size_t i = 0; i < bytes.size(); i++) printf("%02X ", bytes[i]);
    printf("\\nmask %s, %zu bytes\\n", mask.c_str(), bytes.size());
"""

READ_ALL = """\
    std::vector<uint8_t> all(size + 0x1000);        // the whole module, and one page more
    SIZE_T got = 0;
    if (!ReadProcessMemory(h, (LPCVOID)base, all.data(), all.size(), &got))
        fail("ReadProcessMemory");
    printf("asked for %zX bytes, got %zX\\n", all.size(), got);"""

QUERY = """\
    MEMORY_BASIC_INFORMATION mbi = {};
    if (VirtualQueryEx(h, (LPCVOID)(base + size), &mbi, sizeof(mbi)) == 0)
        fail("VirtualQueryEx");
    printf("after the module: state %lX\\n", mbi.State);"""

SCAN = """\
// Every address from start to end in the other process where the signature matches.
std::vector<uintptr_t> scan(HANDLE h, uintptr_t start, uintptr_t end,
                            const std::vector<uint8_t>& bytes, const std::string& mask) {
    std::vector<uintptr_t> found;
    uintptr_t addr = start;
    while (addr < end) {
        MEMORY_BASIC_INFORMATION mbi = {};
        if (VirtualQueryEx(h, (LPCVOID)addr, &mbi, sizeof(mbi)) == 0) {
            fail("VirtualQueryEx");
            break;
        }
        uintptr_t region_end = (uintptr_t)mbi.BaseAddress + mbi.RegionSize;
        if (region_end > end) region_end = end;
        printf("  +%-6llX size %6llX  state %5lX  protect %3lX",
               (unsigned long long)(addr - start), (unsigned long long)(region_end - addr),
               mbi.State, mbi.Protect);
        printf("\\n");
        addr = region_end;
    }
    return found;
}
"""

SEARCH = """\
        bool readable = mbi.State == MEM_COMMIT
                     && !(mbi.Protect & (PAGE_NOACCESS | PAGE_GUARD));
        if (!readable) {
            printf("  skipped\\n");
            addr = region_end;
            continue;
        }
        std::vector<uint8_t> buf(region_end - addr);    // room for the whole region
        if (!ReadProcessMemory(h, (LPCVOID)addr, buf.data(), buf.size(), nullptr)) {
            fail("ReadProcessMemory");
            addr = region_end;
            continue;
        }
        size_t before = found.size();
        for (size_t i = 0; i + bytes.size() <= buf.size(); i++) {   // every start
            bool match = true;
            for (size_t k = 0; k < bytes.size(); k++) {          // every byte
                if (mask[k] == 'x' && buf[i + k] != bytes[k]) {
                    match = false;
                    break;
                }
            }
            if (match) found.push_back(addr + i);
        }
        printf("  %zu found\\n", found.size() - before);"""

LIST = """\
    std::vector<uintptr_t> found = scan(h, base, base + size, bytes, mask);
    for (size_t i = 0; i < found.size() && i < 8; i++)
        printf("  found at +%llX\\n", (unsigned long long)(found[i] - base));
    if (found.size() > 8) printf("  ... and %zu more\\n", found.size() - 8);"""

ONE = """\
    if (found.size() != 1) {                        // exactly one, or we touch nothing
        printf("%zu results, not exactly one: nothing is patched\\n", found.size());
        CloseHandle(h);
        return 1;
    }
    uintptr_t code = found[0];
    printf("exactly one: %ls+%llX\\n", c->exe, (unsigned long long)(code - base));
    if (scan_only) {
        CloseHandle(h);
        return 0;
    }"""

STEPS = [
    # 1. the table: an address becomes a signature; main takes the program's name from the command line
    ("table", [
        ("after", "#include <cstdio>", INCLUDES.rstrip("\n")),
        ("after", '#pragma comment(lib, "user32")      // GetAsyncKeyState is in user32', TABLE),
        ("sub", "int wmain() {", "int wmain() {", "int wmain(int argc, wchar_t** argv) {"),
        ("after", "int wmain(int argc, wchar_t** argv) {", PICK),
        ("sub", 'DWORD pid = find_pid(L"ac_client.exe");', 'L"ac_client.exe"', "c->exe"),
        ("sub", 'printf("ac_client.exe is not running\\n");', 'printf("ac_client.exe is not running\\n");',
         'printf("%ls is not running\\n", c->exe);'),
        ("sub", 'uintptr_t base = module_base(pid, L"ac_client.exe");', 'L"ac_client.exe"', "c->exe"),
    ]),
    # 2. the parser, typed without its headers first (the build fails: that is the lesson)
    ("parse", [
        ("before", "// Make the code writable, write, put the old protection back, flush.", PARSE),       # below fail()
    ]),
    # 3. the headers, from the reference pages
    ("headers", [
        ("after", "#include <cstdint>      // uint8_t, uintptr_t: integers with an exact size", STD),
    ]),
    # 4. use the parser in main and print what it made
    ("useparse", [
        ("after", "}", USE_PARSE, "pick"),
    ]),
    # 5. the module's size: MODULEENTRY32W.modBaseSize through an [out] pointer
    ("size", [
        ("sub", "uintptr_t module_base(DWORD pid, const wchar_t* name) {", "name)", "name, DWORD* size)"),
        ("after", "base = (uintptr_t)me.modBaseAddr;", "                *size = me.modBaseSize;             // the module's size in memory, in bytes"),
        ("before", "uintptr_t base = module_base(pid, c->exe);", "    DWORD size = 0;"),
        ("sub", "uintptr_t base = module_base(pid, c->exe);", "c->exe)", "c->exe, &size)"),
        ("after", "uintptr_t base = module_base(pid, c->exe, &size);",
         '    printf("%ls: base %llX, size %lX\\n", c->exe, (unsigned long long)base, size);'),
    ]),
    # 6. the experiment: the whole module in one read, plus one page
    ("readall", [
        ("after", 'printf("%ls: base %llX, size %lX\\n", c->exe, (unsigned long long)base, size);', READ_ALL),
    ]),
    # 7. ask Windows what is after the module: VirtualQueryEx (and the right its page asks for)
    ("query", [
        ("sub", "| SYNCHRONIZE, FALSE, pid);", "| SYNCHRONIZE", "| PROCESS_QUERY_INFORMATION | SYNCHRONIZE"),
        ("after", 'printf("asked for %zX bytes, got %zX\\n", all.size(), got);', QUERY),
    ]),
    # 8. the experiment goes; the region walk comes in
    ("regions", [
        ("del", "std::vector<uint8_t> all(size + 0x1000);        // the whole module, and one page more", 9),
        ("before", "// Make the code writable, write, put the old protection back, flush.", SCAN),        # below parse_signature()
        ("after", 'printf("%ls: base %llX, size %lX\\n", c->exe, (unsigned long long)base, size);',
         "    std::vector<uintptr_t> found = scan(h, base, base + size, bytes, mask);"),
    ]),
    # 9. read each readable region and search it
    ("search", [
        ("del", 'printf("\\n");', 1, "scan"),
        ("after", "mbi.State, mbi.Protect);", "\n" + SEARCH),
        ("del", "std::vector<uintptr_t> found = scan(h, base, base + size, bytes, mask);", 1),
        ("after", 'printf("%ls: base %llX, size %lX\\n", c->exe, (unsigned long long)base, size);', LIST),
    ]),
    # 10. exactly one, and patch what was found
    ("patch", [
        ("sub", "// trainer.cpp, episode 10: F8 turns dec [eax] into two NOPs, End puts the bytes back.",
         "episode 10: F8 turns dec [eax] into two NOPs", "episode 11: finds the code by its bytes, F8 patches it"),
        ("del", "uintptr_t code = base + 0xC73EF;                // dec [eax]: the address we typed in", 1),
        ("after", 'if (found.size() > 8) printf("  ... and %zu more\\n", found.size() - 8);', ONE),
        ("sub", "BYTE original[2] = {};", "BYTE original[2] = {};", "BYTE original[4] = {};"),
        ("sub", "ReadProcessMemory(h, (LPCVOID)code, original, 2, nullptr);", ", 2,", ", c->size,"),
        ("del", "const BYTE nops[2] = {0x90, 0x90};", 1),
        ("sub", "if (write_code(h, code, patched ? original : nops, 2)) patched = !patched;",
         "nops, 2)", "c->patch, c->size)"),
        ("sub", "show_code(h, code, 2);", "2)", "c->size)"),
        ("sub", "if (patched && write_code(h, code, original, 2)) show_code(h, code, 2);", "original, 2)", "original, c->size)"),
        ("sub", "if (patched && write_code(h, code, original, c->size)) show_code(h, code, 2);", "code, 2)", "code, c->size)"),
        ("sub", 'printf("the game has closed\\n");', '"the game has closed\\n"', '"%ls has closed\\n", c->exe'),
    ]),
]


def find(lines, anchor, near=None):
    if isinstance(anchor, tuple):
        a, k = anchor
    else:
        a, k = anchor, 1
    a = a.strip()
    start = 0
    if near:                                  # search from a named place on
        if near == "pick":
            start = next(i for i, l in enumerate(lines) if l.strip() == "return 1;" and "usage" in lines[i - 1])
        else:
            start = next(i for i, l in enumerate(lines) if l.startswith("std::vector<uintptr_t> scan("))
    hits = [i for i, l in enumerate(lines) if i >= start and l.strip() == a]
    if near == "pick":
        hits = [i for i in hits if i > start][:1]
    if near == "scan":
        hits = hits[:1]
    if len(hits) < k or (not near and not isinstance(anchor, tuple) and len(hits) != 1):
        raise SystemExit(f"anchor {anchor!r}: {len(hits)} hits")
    return hits[k - 1]


def apply(text, ops, log=None):
    """Apply edits; return the new text. log (a list) gets (op, line_index_0based, extra) for the typist."""
    lines = text.split("\n")
    for op in ops:
        kind = op[0]
        if kind in ("after", "before"):
            near = op[3] if len(op) > 3 else None
            i = find(lines, op[1], near)
            new = op[2].split("\n")
            at = i + 1 if kind == "after" else i
            if log is not None:
                log.append((kind, i, op[2]))
            lines[at:at] = new
        elif kind == "sub":
            i = find(lines, op[1])
            if op[2] == "" and op[3] == "":
                continue
            col = lines[i].index(op[2])
            if log is not None:
                log.append(("sub", i, (col, op[2], op[3], len(lines[i]))))
            lines[i] = lines[i][:col] + op[3] + lines[i][col + len(op[2]):]
        elif kind == "del":
            near = op[3] if len(op) > 3 else None
            i = find(lines, op[1], near)
            if log is not None:
                log.append(("del", i, op[2]))
            del lines[i:i + op[2]]
    return "\n".join(lines)


def states():
    text = (HERE / "start.cpp").read_text(encoding="utf-8")
    out = [("start", text, [])]
    for sid, ops in STEPS:
        log = []
        text = apply(text, ops, log)
        out.append((sid, text, log))
    return out


if __name__ == "__main__":
    for n, (sid, text, _) in enumerate(states()):
        (HERE / f"state_{n:02d}_{sid}.cpp").write_text(text, encoding="utf-8")
        print(n, sid, len(text.splitlines()), "lines")
