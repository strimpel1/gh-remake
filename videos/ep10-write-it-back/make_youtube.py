"""Writes YOUTUBE.md, with the chapter times taken from SCRIPT.md (written by build.py).   Run: python make_youtube.py
Checks: description at most 4650 UTF-8 bytes (5000 after studio's next_block, with a margin), no < or >, chapters at least 10 s apart, first at 0:00."""
import re
from pathlib import Path

import narration

HERE = Path(__file__).resolve().parent
GH = "https://github.com/strimpel1/gh-remake/blob/main/videos/ep10-write-it-back/lab"
TITLE = "Infinite Ammo From Your Own C++ Program: WriteProcessMemory (Game Hacking from Scratch #10)"
QUESTION = "Freeze or patch: which would you use for the health, and why? Tell me in the comments."

# chapter title for the scene that starts it
CHAPTERS = [
    ("cold", "Our own program, keeping the magazine full"),
    ("lasttime", "Last time, and two ways to keep the ammo"),
    ("targetprog", "Target: the practice program"),
    ("project", "The project, and what we keep from episode 9"),
    ("struct1", "A struct for each target"),
    ("walk1", "walk(): follow the pointer chain"),
    ("main1", "The loop, and the first run"),
    ("wpm_find", "Reading the WriteProcessMemory docs"),
    ("trywrite", "First write: error 5, access denied"),
    ("rights", "Access rights: VM_WRITE and VM_OPERATION"),
    ("freezeidea", "A hotkey: GetAsyncKeyState docs"),
    ("pressed1", "pressed(): bool, static, & 0x8000"),
    ("built", "Why did it link? user32.lib and LNK2019"),
    ("tfreeze", "The freeze, on Target and in the game"),
    ("thecode", "Patching the code: two NOPs"),
    ("honest", "What the page does not explain"),
    ("vpe_find", "VirtualProtectEx and the protection constants"),
    ("fic", "FlushInstructionCache"),
    ("wc1", "write_code(): an out parameter"),
    ("tpatch", "The patch, on Target and in the game"),
    ("compare", "Freeze or patch?"),
    ("endkey", "End: put the bytes back"),
    ("closeq", "GetExitCodeProcess: the game closed first"),
    ("recap", "How to do it yourself: a checklist"),
    ("practice1", "Practice, three levels"),
    ("next", "Next: find code by its bytes"),
]

DESC = """Game Hacking from Scratch, Episode 10. Last time our C++ program could only read a game. Today it writes, and you type every line with me. Every Windows function the trainer calls gets its Requirements table on Microsoft Learn: the header and the library. For the five new ones (WriteProcessMemory, GetAsyncKeyState, VirtualProtectEx, FlushInstructionCache, GetExitCodeProcess) we also read the syntax, every [in] and [out] parameter, the return value and the access rights. We freeze the ammo, patch the game's code, and put every byte back on quit: first on Target, a practice program that prints its own numbers, then on an open-source game, offline.

📚 IN THIS EPISODE
✅ A struct per target, const values, and walk(): the pointer chain, read fresh
✅ WriteProcessMemory from its page; error 5 and the rights it needs
✅ GetAsyncKeyState: the top bit (0x8000), virtual-key codes, one press per toggle
✅ bool, static, & and && explained as they are typed
✅ Why it linked: a project's default libraries; the real LNK2019 with plain cl, and both fixes: user32.lib on the command line, or #pragma comment(lib, "user32")
✅ The freeze, and its weakness
✅ Episode 7's patch in C++: VirtualProtectEx, old protection back, FlushInstructionCache
✅ End puts the bytes back; GetExitCodeProcess notices the game closing

🧪 PRACTICE (three levels)
1. Open an empty Console App and the docs, and write this trainer again without the lab file. Check it on Target: F7, F8, End.
2. Make F7 beep: a high tone for on, a low one for off, with Beep. We never read its page: find its header, library and DLL yourself. Answer: lab/solutions/trainer_beep.cpp
3. In the game, add F6 to freeze the reserve ammo at player+11C. Reload: the reserve must stay. Answer: lab/solutions/trainer_reserve.cpp
{GH}/trainer.cpp
The lab folder (build.bat, solutions, real outputs):
{GHTREE}

📖 DOCS PAGES IN THIS EPISODE
• WriteProcessMemory: https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-writeprocessmemory
• Process access rights: https://learn.microsoft.com/en-us/windows/win32/procthread/process-security-and-access-rights
• GetAsyncKeyState: https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-getasynckeystate
• Virtual-key codes: https://learn.microsoft.com/en-us/windows/win32/inputdev/virtual-key-codes
• VirtualProtectEx: https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-virtualprotectex
• Memory protection constants: https://learn.microsoft.com/en-us/windows/win32/memory/memory-protection-constants
• FlushInstructionCache: https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-flushinstructioncache
• GetExitCodeProcess: https://learn.microsoft.com/en-us/windows/win32/api/processthreadsapi/nf-processthreadsapi-getexitcodeprocess

🛠️ TOOLS (all free)
• Visual Studio Community 2026, C++ desktop: https://visualstudio.microsoft.com
• AssaultCube 1.3.0.2, open-source shooter, offline: https://assault.cubers.net

⚠️ THE ONE RULE
Everything in this series is practiced on open-source games, offline, and on programs we wrote ourselves. Never on online games, never against other players. The trainer only touches an offline game on your own PC, and puts every byte back.

⏱️ CHAPTERS
{CHAPTERS}

▶️ New to C++? Start with the full C++ course on this channel.
🤖 Created with AI assistance.

#gamehacking #cpp #winapi #writeprocessmemory #reverseengineering"""

TAGS = ("game hacking, writeprocessmemory, c++ game hacking, external trainer c++, microsoft docs, winapi tutorial, "
        "getasynckeystate, virtualprotectex, flushinstructioncache, getexitcodeprocess, openprocess access rights, "
        "process_vm_operation, lnk2019, pragma comment lib, user32.lib, nop patch, infinite ammo, assaultcube, visual studio c++")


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
    desc = DESC.replace("{GH}", GH).replace("{GHTREE}", GH.replace("/blob/", "/tree/")).replace("{CHAPTERS}", chap)
    n = len(desc.encode("utf-8"))
    assert n <= 4650, n   # studio.py package adds the episode's next_block (~320 bytes) under the first paragraph
    out = f"""# YouTube package: Game Hacking from Scratch #10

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
