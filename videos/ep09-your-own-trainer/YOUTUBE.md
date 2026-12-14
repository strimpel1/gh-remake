# YouTube package: Game Hacking from Scratch #9

**Title:** Read a Game's Memory From Your Own C++ Program (Game Hacking from Scratch #9)

**Thumbnail:** `thumbnail.png`

**Comment question** (spoken in the last scene): Which docs page confused you most? Tell me in the comments.

**Description:**

Game Hacking from Scratch, Episode 9. A code-along from File, New Project: every line of a memory reader typed in Visual Studio, and every Windows function looked up on Microsoft Learn first. For each one we read the syntax, every parameter type, the return value, and the Requirements table: which header to include and which library to link. A real missing-include error gets fixed from that table, and GetLastError tells us what went wrong each time: error 5, error 998, error 299. First on a practice program of our own, Target, that prints its own addresses so every number can be checked. Then on an open-source game running offline, through the pointer chain from episode 6.

📚 IN THIS EPISODE
✅ An empty C++ project: x64, Debug, the Unicode character set, wmain and wide strings
✅ Reading a docs page: Syntax, Parameters, Return value, Requirements (header, library, DLL)
✅ DWORD, HANDLE, BOOL, LPCVOID, SIZE_T, uintptr_t: what each type really is
✅ CreateToolhelp32Snapshot, Process32FirstW and Process32NextW: find a process by its file name
✅ The compile error from a missing tlhelp32.h, and Linker, Input: where kernel32.lib comes from
✅ OpenProcess with one right, PROCESS_VM_READ; GetLastError and FormatMessageW
✅ Module32FirstW: the EXE's base address, and why TH32CS_SNAPMODULE32 matters (7 modules versus 95)
✅ ReadProcessMemory: handle, address, buffer, size; onecore.lib or kernel32.lib, checked with dumpbin
✅ The 8-byte pointer mistake in a 32-bit game, error 998, and the fix: uint32_t
✅ Episode 6's pointer chain, one read per pair of brackets, live while playing

🧪 PRACTICE, THREE LEVELS
1. Build Target and the reader again from an empty project, with only the docs open.
2. Print the game's full path with QueryFullProcessImageNameW: find its header, library and access right yourself.
3. Read the reserve ammo at player+11C.
The code typed in the video, the real output of every run, and build.bat (MSVC, 64-bit):
https://github.com/strimpel1/gh-remake/tree/main/videos/ep09-your-own-trainer/lab
Answers for levels 2 and 3 (try first):
https://github.com/strimpel1/gh-remake/tree/main/videos/ep09-your-own-trainer/lab/solutions

🛠️ TOOLS IN THIS EPISODE (all free)
• Visual Studio Community, with the Desktop development with C++ workload: https://visualstudio.microsoft.com
• Microsoft Learn, the Win32 API docs: https://learn.microsoft.com/en-us/windows/win32/api/
• AssaultCube 1.3.0.2, open-source shooter, single player, offline: https://assault.cubers.net

⚠️ THE ONE RULE
Everything in this series is practiced on open-source games, offline, and on programs we wrote ourselves. Never on online games, never against other players. The reader in this episode only reads: it opens the game with PROCESS_VM_READ and cannot change a byte of it.

⏱️ CHAPTERS
0:00 The finished reader, next to the game
0:39 Four jobs Cheat Engine did for us
1:09 An empty project: x64, Debug, Unicode
2:12 Target, typed line by line
3:25 Your first docs page: GetCurrentProcessId, DWORD
4:37 uintptr_t, casts and printf formats
5:49 Build and run Target
6:21 The reader: arguments, wmain, wide strings
7:26 Job 1: find the function in the docs
8:57 find_pid: PROCESSENTRY32W, dwSize, do while
11:38 A real compile error, fixed from Requirements
12:17 Which library? Linker, Input
12:42 Job 2: OpenProcess, PROCESS_VM_READ, BOOL
13:51 GetLastError and FormatMessageW
14:56 A real failure: error 5
15:22 Job 3: MODULEENTRY32W and the base address
17:10 Job 4: ReadProcessMemory, LPCVOID, SIZE_T
18:11 onecore.lib or kernel32.lib? dumpbin
18:33 The read loop
19:53 Two programs, one memory
20:13 Pointing the reader at the game
21:09 Error 998: the 8-byte pointer mistake
21:55 The fix: uint32_t
22:30 Episode 6's chain, read live
22:55 SNAPMODULE32, tested
23:18 The game closes: error 299
23:30 How to do it yourself
23:52 Practice, three levels

▶️ New to C++? Start with the full C++ course on this channel.
🤖 Created with AI assistance.

#gamehacking #cpp #reverseengineering #winapi #readprocessmemory

**Tags:** game hacking, readprocessmemory, c++ game hacking, winapi tutorial, visual studio c++, msdn documentation, openprocess, createtoolhelp32snapshot, module base address, pointer chain, getlasterror, 32-bit vs 64-bit pointers, assaultcube, game hacking tutorial, c++, code along
