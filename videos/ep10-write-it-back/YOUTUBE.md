# YouTube package: Game Hacking from Scratch #10

**Title:** Infinite Ammo From Your Own C++ Program: WriteProcessMemory (Game Hacking from Scratch #10)

**Thumbnail:** `thumbnail.png`

**Comment question** (spoken in the last scene; the description carries it through the studio next_block): Freeze or patch: which would you use for the health, and why? Tell me in the comments.

**Description:**

Game Hacking from Scratch, Episode 10. Last time our C++ program could only read a game. Today it writes, and you type every line with me. Every Windows function the trainer calls gets its Requirements table on Microsoft Learn: the header and the library. For the five new ones (WriteProcessMemory, GetAsyncKeyState, VirtualProtectEx, FlushInstructionCache, GetExitCodeProcess) we also read the syntax, every [in] and [out] parameter, the return value and the access rights. We freeze the ammo, patch the game's code, and put every byte back on quit: first on Target, a practice program that prints its own numbers, then on an open-source game, offline.

📚 IN THIS EPISODE
✅ A struct per target, const values, and walk(): the pointer chain read fresh every time
✅ WriteProcessMemory from its page; error 5 and the access rights it really needs
✅ GetAsyncKeyState: the top bit (0x8000), virtual-key codes, one press per toggle
✅ bool, static, & and && explained the first time they are typed
✅ Why it linked: a project's default libraries; the real LNK2019 with plain cl, and both fixes: user32.lib on the command line, or #pragma comment(lib, "user32")
✅ The freeze, and its weakness
✅ Episode 7's patch from C++ with VirtualProtectEx, the old protection back, FlushInstructionCache
✅ End puts the bytes back; GetExitCodeProcess notices the game closing

🧪 PRACTICE (three levels)
1. Open an empty Console App and the docs, and write this trainer again without the lab file. Check it on Target: F7, F8, End.
2. Make F7 beep: a high tone for on, a low one for off, with Beep. We never read its page: find its header, library and DLL yourself. Answer: lab/solutions/trainer_beep.cpp
3. In the game, add F6 to freeze the reserve ammo at player+11C. Reload: the reserve must stay. Answer: lab/solutions/trainer_reserve.cpp
https://github.com/strimpel1/gh-remake/blob/main/videos/ep10-write-it-back/lab/trainer.cpp
https://github.com/strimpel1/gh-remake/blob/main/videos/ep10-write-it-back/lab/target.cpp
The lab folder (build.bat, solutions, real outputs):
https://github.com/strimpel1/gh-remake/tree/main/videos/ep10-write-it-back/lab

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
0:00 Our own program, keeping the magazine full
0:38 Last time, and two ways to keep the ammo
1:23 Target: the practice program
1:46 The project, and what we keep from episode 9
2:55 A struct for each target
4:39 walk(): follow the pointer chain
5:45 The loop, and the first run
6:52 Reading the WriteProcessMemory docs
8:31 First write: error 5, access denied
9:09 Access rights: VM_WRITE and VM_OPERATION
10:19 A hotkey: GetAsyncKeyState docs
11:54 pressed(): bool, static, & 0x8000
13:16 Why did it link? user32.lib and LNK2019
15:06 The freeze, on Target and in the game
15:48 Patching the code: two NOPs
17:04 What the page does not explain
17:21 VirtualProtectEx and the protection constants
18:46 FlushInstructionCache
19:07 write_code(): an out parameter
20:27 The patch, on Target and in the game
20:57 Freeze or patch?
21:17 End: put the bytes back
21:38 GetExitCodeProcess: the game closed first
23:30 How to do it yourself: a checklist
23:52 Practice, three levels
24:34 Next: find code by its bytes

▶️ New to C++? Start with the full C++ course on this channel.
🤖 Created with AI assistance.

#gamehacking #cpp #winapi #writeprocessmemory #reverseengineering

**Tags:** game hacking, writeprocessmemory, c++ game hacking, external trainer c++, microsoft docs, winapi tutorial, getasynckeystate, virtualprotectex, flushinstructioncache, getexitcodeprocess, openprocess access rights, process_vm_operation, lnk2019, pragma comment lib, user32.lib, nop patch, infinite ammo, assaultcube, visual studio c++
