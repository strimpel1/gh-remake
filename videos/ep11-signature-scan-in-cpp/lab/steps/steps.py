"""The code-along of episode 11 as edit steps, applied to episode 10's trainer.cpp (start.cpp, copied from
videos/ep10-write-it-back/lab/trainer.cpp).

Every step is a list of edits. In the capture session Visual Studio receives them as real key presses
(lab/ep11_vs.py types them), and this file applies the same edits to text, so the file after each step is known
exactly and the typed file is checked against it. `python steps.py` writes state_<n>_<id>.cpp for every step and
checks that the last one equals final.cpp (= ../trainer.cpp).

Edits. An anchor is a whole line without its indent: "text" (must be unique), ("text", k) (its k-th occurrence),
or ("A", ">>", "B") (the first line equal to B after the line equal to A).
    ("after", anchor, text)        new lines below the anchor line
    ("before", anchor, text)       new lines above it
    ("sub", anchor, old, new)      replace one piece of that line
    ("del", anchor, n)             delete n lines, starting at the anchor line
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
PRESS = "// true once per press: the key is down now, and was not down the last time we looked"

TABLE = """\
// what the trainer knows about one program: what its code looks like, not where it is
struct Cheat {
    const wchar_t* exe;          // the process's file name
    const wchar_t* signature;    // hex bytes, ?? = any byte (episode 8)
    uint8_t patch[4];            // what to write where the signature starts
    SIZE_T size;                 // how many bytes of patch
};

const Cheat CHEATS[] = {
    // hit()'s subss and the lines after it: 4 NOPs, a hit costs nothing
    { L"findme.exe",
      L"F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 ?? ?? ?? ??",
      { 0x90, 0x90, 0x90, 0x90 }, 4 },
    // dec [eax] and the lea after it: 2 NOPs, no round is taken
    { L"ac_client.exe", L"FF 08 8D 44 24 1C", { 0x90, 0x90 }, 2 },
};
"""

PICK = """\
    const Cheat* c = nullptr;                 // the row for the program on the command line
    for (const Cheat& row : CHEATS)
        if (_wcsicmp(argv[1], row.exe) == 0) c = &row;
    if (c == nullptr) {
        printf("no signature for %ls\\n", argv[1]);
        return 1;
    }"""

CODE0 = """\
    uintptr_t code = 0;                       // where the signature is: the scan will tell us
    BYTE original[4] = {};                    // what is there, to put it back on End
"""

PARSE = """\
// "F3 0F ?? C8" -> bytes F3 0F 00 C8, mask "xx?x" (x: must match, ?: any byte)
bool parse_signature(const std::wstring& text, std::vector<uint8_t>& bytes, std::string& mask)
{
    size_t i = 0;
    while (i < text.size()) {
        if (text[i] == L' ') { i++; continue; }            // skip the spaces between words
        size_t end = text.find(L' ', i);                    // a word ends at the next space
        if (end == std::wstring::npos) end = text.size();   // ... or at the end of the text
        std::wstring word = text.substr(i, end - i);
        i = end;
        if (word == L"??") {                                // any byte matches here
            bytes.push_back(0);
            mask += '?';
            continue;
        }
        size_t used = 0;
        unsigned long value = 0;
        try {
            value = std::stoul(word, &used, 16);    // base 16: "C8" -> 200
        } catch (...) {                             // no hex digit at all: stoul throws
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
#include <string>     // std::string, std::wstring, std::stoul
#include <vector>     // std::vector: an array that can grow while the program runs"""

USE_PARSE = """\
    bool scan_only = argc > 2;                // your own signature: scan, patch nothing
    std::vector<uint8_t> bytes;
    std::string mask;
    if (!parse_signature(scan_only ? argv[2] : c->signature, bytes, mask)) return 1;
    for (size_t i = 0; i < bytes.size(); i++) printf("%02X ", bytes[i]);
    printf("\\nmask %s, %zu bytes\\n", mask.c_str(), bytes.size());
"""

LOADED = 'printf("%ls is loaded at %llX, size %lX\\n", argv[1], base, size);'

READ_ALL = """\
    std::vector<uint8_t> all(size + 0x1000);    // the whole module, and one page more
    SIZE_T got = 0;
    if (!ReadProcessMemory(h, (LPCVOID)base, all.data(), all.size(), &got))
        print_error("ReadProcessMemory");
    printf("asked for %zX bytes, got %zX\\n", all.size(), got);"""

QUERY = """\
    MEMORY_BASIC_INFORMATION mbi = {};
    if (VirtualQueryEx(h, (LPCVOID)(base + size), &mbi, sizeof(mbi)) == 0)
        print_error("VirtualQueryEx");
    printf("after the module: state %lX\\n", mbi.State);"""

SCAN = """\
// every address from start to end in that process where the signature matches
std::vector<uintptr_t> scan(HANDLE h, uintptr_t start, uintptr_t end,
                            const std::vector<uint8_t>& bytes, const std::string& mask)
{
    std::vector<uintptr_t> found;
    uintptr_t addr = start;
    while (addr < end) {
        MEMORY_BASIC_INFORMATION mbi = {};
        if (VirtualQueryEx(h, (LPCVOID)addr, &mbi, sizeof(mbi)) == 0) {
            print_error("VirtualQueryEx");
            break;
        }
        uintptr_t region_end = (uintptr_t)mbi.BaseAddress + mbi.RegionSize;
        if (region_end > end) region_end = end;
        printf("  +%-6llX size %6llX  state %5lX  protect %3lX",
               addr - start, region_end - addr, mbi.State, mbi.Protect);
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
        if (!read(h, addr, buf.data(), buf.size())) {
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

SCANCALL = "    std::vector<uintptr_t> found = scan(h, base, base + size, bytes, mask);"

LIST = """\
    for (size_t i = 0; i < found.size() && i < 8; i++) printf("  found at +%llX\\n", found[i] - base);
    if (found.size() > 8) printf("  ... and %zu more\\n", found.size() - 8);"""

ONE = """\
    if (found.size() != 1) {                  // exactly one, or we touch nothing
        printf("%zu results, not exactly one: nothing is patched\\n", found.size());
        CloseHandle(h);
        return 1;
    }
    uintptr_t code = found[0];
    printf("exactly one: +%llX\\n", code - base);
    if (scan_only) {
        CloseHandle(h);
        return 0;
    }
    BYTE original[4] = {};
    read(h, code, original, c->size);         // what is there now, to put it back on End
"""

READBACK = """\
    printf("  the code now reads");
    for (SIZE_T i = 0; i < n; i++) printf(" %02X", now[i]);
    printf("\\n");"""

def lines(block, a, b=None):
    """Lines a..b (1-based, inclusive) of a block, joined: a piece of one block typed in one take."""
    L = block.rstrip("\n").split("\n")
    return "\n".join(L[a - 1:b])


T_ = TABLE.rstrip("\n").split("\n")
P_ = PARSE.rstrip("\n").split("\n")
S_ = SCAN.rstrip("\n").split("\n")

# One step = one take = one scene of the video (the scene id is the step id).
STEPS = [
    # keep the patch, drop the freeze: the Target table, walk() and the ammo part of the loop go
    ("oldline", [
        ("del", "// what the trainer knows about one target", 30),
        ("del", "Target t = TARGET;", 2),
        ("del", "uintptr_t code = base + t.code;", 7),
        ("sub", 'printf("F7 freeze   F8 NOP   End: put it back and quit\\n");', "F7 freeze   ", ""),
        ("sub", "bool freeze = false, patched = false;", "freeze = false, ", ""),
        ("del", "int held = 0;", 3),
        ("del", "uintptr_t at = walk(h, base, t);    // fresh, every time", 24),
    ]),
    ("table", [("before", PRESS, lines(TABLE, 1, 4) + "\n")]),
    ("uint8", [("after", T_[3], lines(TABLE, 5, 7))]),
    ("rows", [("after", ("struct Cheat {", ">>", "};"), "\n" + lines(TABLE, 9, 16))]),
    ("argv", [("before", "DWORD pid = find_pid(argv[1]);", PICK)]),
    ("usage", [
        ("sub", 'printf("usage: trainer.exe target.exe, or ac_client.exe\\n");', "target.exe, or ac_client.exe",
         'findme.exe, or ac_client.exe [\\"signature\\"]'),
        ("after", 'printf("%ls is loaded at %llX\\n", argv[1], base);', "\n" + CODE0.rstrip("\n")),
        ("sub", "if (pressed(VK_F8) && code_ok) {", "code_ok", "code != 0"),
        ("sub", "patched = write_code(h, code, NOPS);", "NOPS", "c->patch"),
        ("sub", "patched = !write_code(h, code, t.original);", "t.original", "original"),
        ("sub", "write_code(h, code, t.original);", "t.original", "original"),
    ]),
    # the parser, typed without its headers (the build fails: that is the lesson)
    ("parsehead", [("before", PRESS, lines(PARSE, 1, 4) + "\n")]),
    ("split", [("after", P_[3], lines(PARSE, 5, 10))]),
    ("wild", [("after", P_[9], lines(PARSE, 11, 15))]),
    ("stoulcode", [("after", (P_[10], ">>", "}"), lines(PARSE, 16, 17))]),
    ("stoulexc", [("after", P_[16], lines(PARSE, 18, 22))]),
    ("stoulcheck", [("after", ("try {", ">>", "}"), lines(PARSE, 23, 31))]),
    # the headers, from the reference pages; the build inside the same take
    ("includes", [("after", "#include <cstdint>", STD)]),
    ("useparse", [("after", ('printf("no signature for %ls\\n", argv[1]);', ">>", "}"), USE_PARSE.rstrip("\n") + "\n")]),
    # the module's size: MODULEENTRY32W.modBaseSize through an [out] pointer
    ("sizecode", [
        ("sub", "// job 3: where is the module loaded in that process?", "process?", "process, and how big is it?"),
        ("sub", "uintptr_t module_base(DWORD pid, const wchar_t* name)", "name)", "name, DWORD* size)"),
        ("after", "base = (uintptr_t)me.modBaseAddr;",
         "                *size = me.modBaseSize;    // the module's size in memory, in bytes"),
        ("before", "uintptr_t base = module_base(pid, argv[1]);", "    DWORD size = 0;"),
        ("sub", "uintptr_t base = module_base(pid, argv[1]);", "argv[1])", "argv[1], &size)"),
        ("sub", 'printf("%ls is loaded at %llX\\n", argv[1], base);', '%llX\\n", argv[1], base)',
         '%llX, size %lX\\n", argv[1], base, size)'),
    ]),
    # the experiment: the whole module in one read, plus one page
    ("readcode", [("after", LOADED, READ_ALL)]),
    # what is after the module? VirtualQueryEx, and the right its page asks for
    ("querycode", [
        ("sub", "| PROCESS_QUERY_LIMITED_INFORMATION;   // GetExitCodeProcess", "INFORMATION;", "INFORMATION "),
        ("after", "| PROCESS_QUERY_LIMITED_INFORMATION    // GetExitCodeProcess",
         "                 | PROCESS_QUERY_INFORMATION;           // VirtualQueryEx"),
        ("after", 'printf("asked for %zX bytes, got %zX\\n", all.size(), got);', QUERY),
    ]),
    # the experiment goes; the region walk comes in
    ("delexp", [("del", "std::vector<uint8_t> all(size + 0x1000);    // the whole module, and one page more", 9)]),
    ("scanhead", [("before", PRESS, lines(SCAN, 1, 5) + "\n")]),
    ("scanloop", [("after", S_[4], lines(SCAN, 6, 12))]),
    ("regionend", [("after", (S_[8], ">>", "}"), lines(SCAN, 13, 21))]),
    ("scancall", [("after", LOADED, "\n" + SCANCALL)]),
    # read each readable region and search it
    ("readable", [
        ("del", (S_[1], ">>", 'printf("\\n");'), 1),
        ("after", S_[15], lines(SEARCH, 1, 8)),
    ]),
    ("buf", [("after", ("if (!readable) {", ">>", "}"), lines(SEARCH, 9, 13))]),
    ("loops", [("after", ("if (!read(h, addr, buf.data(), buf.size())) {", ">>", "}"), lines(SEARCH, 14, 17))]),
    ("loopcard", [("after", SEARCH.split("\n")[16], lines(SEARCH, 18, 22))]),
    ("pushfound", [("after", ("match = false;", ">>", "}", "+1"), lines(SEARCH, 23, 25))]),
    ("listcode", [("after", SCANCALL, LIST)]),
    # exactly one, and patch what was found
    ("onecode", [("after", LIST.split("\n")[1], lines(ONE, 1, 5))]),
    ("onecode2", [
        ("del", "uintptr_t code = 0;                       // where the signature is: the scan will tell us", 3),
        ("after", ('printf("%zu results, not exactly one: nothing is patched\\n", found.size());', ">>", "}"),
         lines(ONE, 6, 13)),
        ("sub", "if (pressed(VK_F8) && code != 0) {", " && code != 0", ""),
    ]),
    # write_code learns n bytes
    ("wcode", [
        ("sub", "// two bytes into the target's code: make the page writable, write, old protection back, flush",
         "// two bytes", "// n bytes"),
        ("sub", "bool write_code(HANDLE h, uintptr_t at, const BYTE* bytes)", "bytes)", "bytes, SIZE_T n)"),
        ("sub", "if (!VirtualProtectEx(h, (LPVOID)at, 2, PAGE_EXECUTE_READWRITE, &old)) {", "at, 2,", "at, n,"),
        ("sub", "bool ok = WriteProcessMemory(h, (LPVOID)at, bytes, 2, nullptr);", "bytes, 2,", "bytes, n,"),
        ("sub", "VirtualProtectEx(h, (LPVOID)at, 2, old, &was);     // the old protection back", "at, 2,", "at, n,"),
        ("sub", "FlushInstructionCache(h, (LPCVOID)at, 2);          // the CPU may hold the old code", "at, 2)", "at, n)"),
        ("sub", "BYTE now[2] = {};", "now[2]", "now[4]"),
        ("sub", "read(h, at, now, 2);", "now, 2)", "now, n)"),
        ("del", 'printf("  the code now reads %02X %02X\\n", now[0], now[1]);', 1),
        ("after", "read(h, at, now, n);", READBACK),
        ("sub", "patched = write_code(h, code, c->patch);", "c->patch)", "c->patch, c->size)"),
        ("sub", "patched = !write_code(h, code, original);", "original)", "original, c->size)"),
        ("sub", "write_code(h, code, original);", "original)", "original, c->size)"),
    ]),
]


def find(lines, anchor):  # noqa: F811
    if isinstance(anchor, tuple) and len(anchor) > 2 and anchor[1] == ">>":
        i = find(lines, anchor[0])
        rest = list(anchor[1:])
        while rest:
            op = rest.pop(0)
            if op == "+1":
                i += 1
                continue
            b = rest.pop(0).strip()
            i = next(j for j in range(i + 1, len(lines)) if lines[j].strip() == b)
        return i
    if isinstance(anchor, tuple):
        a, k = anchor
    else:
        a, k = anchor, None
    a = a.strip()
    hits = [i for i, l in enumerate(lines) if l.strip() == a]
    if k is None:
        if len(hits) != 1:
            raise SystemExit(f"anchor {anchor!r}: {len(hits)} hits")
        return hits[0]
    return hits[k - 1]


def apply(text, ops, log=None):
    """Apply edits; return the new text. log gets (kind, line index (0-based, before the edit), arg) for the typist."""
    lines = text.split("\n")
    for op in ops:
        kind = op[0]
        i = find(lines, op[1])
        if kind in ("after", "before"):
            new = op[2].split("\n")
            at = i + 1 if kind == "after" else i
            if log is not None:
                log.append((kind, i, op[2]))
            lines[at:at] = new
        elif kind == "sub":
            col = lines[i].index(op[2])
            if log is not None:
                log.append(("sub", i, (col, op[2], op[3], len(lines[i]))))
            lines[i] = lines[i][:col] + op[3] + lines[i][col + len(op[2]):]
        elif kind == "del":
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
    st = states()
    for n, (sid, text, _) in enumerate(st):
        (HERE / f"state_{n:02d}_{sid}.cpp").write_text(text, encoding="utf-8")
        print(n, sid, len(text.splitlines()), "lines")
    final = (HERE / "final.cpp").read_text(encoding="utf-8")
    print("last state == final.cpp:", st[-1][1].rstrip("\n") == final.rstrip("\n"))
