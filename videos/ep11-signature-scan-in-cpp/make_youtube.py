"""Writes YOUTUBE.md, with the chapter times taken from SCRIPT.md (written by build.py).   Run: python make_youtube.py
Checks: description at most 4650 UTF-8 bytes (studio.py package adds next_block), no < or >, chapters at least 10.5 s
apart, first at 0:00, last line "Created with AI assistance"."""
import re
from pathlib import Path

import narration

HERE = Path(__file__).resolve().parent
TITLE = "Find Code by Its Bytes From Your Own Program (Game Hacking from Scratch #11)"
QUESTION = "Which byte of a signature would you turn into a wildcard first, and why? Tell me in the comments."

# chapter title for the scene that starts it
CHAPTERS = [
    ("cold", "A trainer with no address in it"),
    ("moved", "Episode 8: the code moved, the bytes did not"),
    ("open", "Episode 10's project"),
    ("table", "A table of signatures"),
    ("run0", "First run"),
    ("parsecard", "Text into bytes and a mask"),
    ("stouldoc", "std::stoul on cppreference"),
    ("builderr", "The build fails: a missing header"),
    ("useparse", "Parsing, for real"),
    ("modentry", "The module's size"),
    ("readidea", "One read for the whole module: error 299"),
    ("vqsyntax", "VirtualQueryEx on Microsoft Learn"),
    ("querycode", "What is after the module?"),
    ("delexp", "Walking the regions"),
    ("protdoc", "Memory protection constants"),
    ("readable", "Reading and searching each region"),
    ("runshort", "Two results, then one"),
    ("onecode", "Exactly one, then patch"),
    ("fb1", "Find Me build 1 and build 2"),
    ("gtwo", "AssaultCube: FF 08 alone, then six bytes"),
    ("gpatch", "The patch in the game"),
    ("noaddr", "No address anywhere"),
    ("recap", "How to do it yourself"),
    ("practice", "Practice"),
    ("next", "Next: a trainer worth keeping"),
]

DESC = """Game Hacking from Scratch, Episode 11. We write a signature scanner in C++, in Visual Studio, line by line, starting from episode 10's trainer. Every Windows function gets its page on Microsoft Learn first (syntax, what goes in, what comes out, the return value, the remarks, the header and the library) and every standard library piece its page on cppreference. The build fails on purpose when a header is missing, and a read fails for real when it runs past the module: we read the error, then the page that explains it. Proof: the same trainer.exe, not rebuilt, patches Find Me build 1 and build 2, then finds AssaultCube's dec [eax] by six bytes alone.

Which byte of a signature would you turn into a wildcard first, and why? Tell me in the comments.

📚 IN THIS EPISODE
✅ A table of cheats with no address in it: a struct, uint8_t, a row per program
✅ Parsing "F3 0F 5C C8 ?? ??" into bytes and a mask: find, substr, std::stoul in base 16
✅ Why std::vector and not an array, and what std::stoul throws (and the try / catch for it)
✅ The first compiler error: wstring is not a member of std, fixed from cppreference
✅ MODULEENTRY32W.modBaseSize through an [out] pointer
✅ The module plus one page in one ReadProcessMemory: error 299, and why
✅ VirtualQueryEx and MEMORY_BASIC_INFORMATION: state, protection, region size
✅ Walking the regions, reading only what can be read, searching with the mask
✅ Exactly one result, or touch nothing
✅ Find Me build 1 at +102A, build 2 at +108A, AssaultCube at +C73EF

🧪 PRACTICE
1. Close the video, start an empty project and write the scanner again with only the docs open.
2. Scan the whole process, not only the module (GetSystemInfo). My answer: lab/solutions/scan_all.cpp
3. Find a signature for the subss of sprint() that gives exactly one result in build 1 and build 2: trainer.exe findme.exe "your bytes". Check it with findme.exe answer.
https://github.com/strimpel1/gh-remake/tree/main/videos/ep11-signature-scan-in-cpp/lab

📖 THE PAGES WE READ
VirtualQueryEx: https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-virtualqueryex
MEMORY_BASIC_INFORMATION: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-memory_basic_information
Memory protection constants: https://learn.microsoft.com/en-us/windows/win32/memory/memory-protection-constants
ReadProcessMemory: https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-readprocessmemory
MODULEENTRY32W: https://learn.microsoft.com/en-us/windows/win32/api/tlhelp32/ns-tlhelp32-moduleentry32w
std::stoul: https://en.cppreference.com/w/cpp/string/basic_string/stoul
std::basic_string (std::wstring): https://en.cppreference.com/w/cpp/string/basic_string
std::vector: https://en.cppreference.com/w/cpp/container/vector

🛠️ TOOLS (all free)
• Visual Studio Community 2026 (C++ desktop workload): https://visualstudio.microsoft.com
• AssaultCube 1.3.0.2, open-source, single player, offline: https://assault.cubers.net

⚠️ THE ONE RULE
Everything in this series is practiced on open-source games, offline, and on programs we wrote ourselves. Never on online games, never against other players. The trainer reads and changes only the memory of a running offline game on your own PC, puts the original bytes back on End, and never touches the game's files.

#gamehacking #cpp #reverseengineering

⏱️ CHAPTERS
{CHAPTERS}

▶️ New to C++? Start with the full C++ course on this channel.
🤖 Created with AI assistance."""

TAGS = ("game hacking, signature scan, pattern scan c++, aob scan, array of bytes, virtualqueryex, memory_basic_information, "
        "readprocessmemory, moduleentry32w, std::stoul, std::vector, memory protection constants, external trainer c++, "
        "assaultcube, visual studio c++, microsoft docs, winapi tutorial, reverse engineering")


def main():
    ids = [s for s, _ in narration.N]
    rows = re.findall(r"^(\d+)\. \(([\d.]+)–([\d.]+)\)", (HERE / "SCRIPT.md").read_text(encoding="utf-8"), re.M)
    assert len(rows) == len(ids), (len(rows), len(ids))
    start = {sid: float(a) for sid, (_, a, _) in zip(ids, rows)}
    total = float(rows[-1][2])
    times = [0.0 if i == 0 else start[sid] for i, (sid, _) in enumerate(CHAPTERS)]
    for a, b in zip(times, times[1:] + [total]):
        assert b - a >= 10.5, (a, b)
    chap = "\n".join(f"{int(t) // 60}:{int(t) % 60:02d} {name}" for t, (_, name) in zip(times, CHAPTERS))
    desc = DESC.replace("{CHAPTERS}", chap)
    n = len(desc.encode("utf-8"))
    assert n <= 4650, n   # studio.py package adds the episode's next_block under the first paragraph
    assert desc.rstrip().rstrip(".").endswith("Created with AI assistance")
    out = f"""# YouTube package: Game Hacking from Scratch #11

**Title:** {TITLE}

**Thumbnail:** `thumbnail.png`

**Comment question** (spoken in the last scene; the description carries it through the studio next_block): {QUESTION}

**Description:**

{desc}

**Tags:** {TAGS}
"""
    assert "<" not in out and ">" not in out
    (HERE / "YOUTUBE.md").write_text(out, encoding="utf-8")
    print("YOUTUBE.md: description", n, "bytes;", len(CHAPTERS), "chapters; length", f"{int(total) // 60}:{int(total) % 60:02d}")


if __name__ == "__main__":
    main()
