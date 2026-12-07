# YouTube package: Game Hacking from Scratch #9

**Title:** Read a Game's Memory From Your Own C++ Program (Game Hacking from Scratch #9)

**Thumbnail:** `thumbnail.png`

**Comment question** (spoken in the last scene; the description carries it through the studio next_block): What would you add to your reader first: the reserve ammo, the armor, or your position? Tell me in the comments.

**Description:**

Game Hacking from Scratch, Episode 9. No Cheat Engine this time: a small C++ program of our own finds a game, opens it and reads its health and ammo live, with four Windows calls. First on a practice program, Target, that prints its own addresses, so every number the reader prints can be checked. Then on a real open-source game running offline, through the pointer chain from episode 6, one read per pair of brackets. On the way, the classic mistake of a 64-bit program reading a 32-bit game: an 8-byte variable for a 4-byte pointer, the garbage address it builds, and what GetLastError says about it.

📚 IN THIS EPISODE
✅ The four jobs behind every memory reader: find the process, open it, find its base, read
✅ CreateToolhelp32Snapshot, Process32FirstW and Process32NextW: finding a process by its file name and keeping its process ID
✅ OpenProcess with one right, PROCESS_VM_READ, and running as the normal user
✅ Module32FirstW and modBaseAddr: where the EXE is loaded, and why TH32CS_SNAPMODULE32 is needed when a 64-bit program looks at a 32-bit game
✅ Base plus offset: the same program at a different base after a rebuild
✅ ReadProcessMemory: handle, address, variable, size
✅ A static pointer to a heap player, read from another program and checked against the target's own screen
✅ The 8-byte pointer mistake in a 32-bit game, the garbage address it builds, and the fix: uint32_t
✅ GetLastError and FormatMessage: error 998 and error 299, in Windows' own words
✅ The pointer chain [[[ac_client.exe+17E0A8]+364]+14] evaluated by hand, then read live while playing
✅ The errors you will meet: the game not running, the wrong name (window title versus file name), the game closing

🧪 PRACTICE
Build the lab programs with build.bat (MSVC, 64-bit), start target.exe, then run "reader.exe target.exe": every number must match Target's own screen. Then make the reader print the coins at player+18 (Target shows the right answer), and in the game, the reserve ammo at player+11C (the HUD shows it).
https://github.com/strimpel1/gh-remake/blob/main/videos/ep09-your-own-trainer/lab/target.cpp
https://github.com/strimpel1/gh-remake/blob/main/videos/ep09-your-own-trainer/lab/reader.cpp
https://github.com/strimpel1/gh-remake/blob/main/videos/ep09-your-own-trainer/lab/build.bat
The whole lab folder (target.cpp, reader.cpp, modules.cpp, build.bat and the real output of every run in the video):
https://github.com/strimpel1/gh-remake/tree/main/videos/ep09-your-own-trainer/lab

🛠️ TOOLS IN THIS EPISODE (all free)
• AssaultCube 1.3.0.2, open-source shooter, single player, offline: https://assault.cubers.net
• Visual Studio Community, for the MSVC C++ compiler (cl) that build.bat uses: https://visualstudio.microsoft.com
• target.cpp, reader.cpp and modules.cpp, the programs written for this episode (links above)

⚠️ THE ONE RULE
Everything in this series is practiced on open-source games, offline, and on programs we wrote ourselves. Never on online games, never against other players. The reader in this episode only reads: it opens the game with PROCESS_VM_READ and cannot change a byte of it.

⏱️ CHAPTERS
0:00 My own program, reading the game
0:16 No Cheat Engine this time
0:39 Four jobs, four Windows calls
0:56 Two targets: a practice program and the game
1:08 Target: a static pointer to a heap player
1:26 1. Find the process: CreateToolhelp32Snapshot
1:45 Compare the file name, keep the process ID
1:59 2. OpenProcess with PROCESS_VM_READ
2:18 Least access, not elevated
2:36 3. Where is it loaded? Module32FirstW
2:57 Why TH32CS_SNAPMODULE32?
3:17 Base + offset
3:36 4. ReadProcessMemory
3:51 Reading the target
4:10 Every number matches
4:26 Two programs, one memory
4:40 The target's pointer: 8 bytes
4:57 The same code, pointed at the game
5:17 The 8-byte pointer mistake
5:33 4 bytes of pointer + 4 bytes of whatever is next
5:56 GetLastError: error 998
6:11 The fix: uint32_t
6:25 Health 100, magazine 20
6:40 The pointer chain, read by hand
7:05 Live, while I play
7:21 Not running? Wrong name?
7:41 The game closed: error 299
7:53 Recap
8:11 Practice
8:34 Next: WriteProcessMemory

▶️ New to C++? Start with the full C++ course on this channel.
🤖 Created with AI assistance.

#gamehacking #cpp #reverseengineering #winapi #readprocessmemory

**Tags:** game hacking, readprocessmemory, c++ game hacking, external trainer c++, winapi, openprocess, createtoolhelp32snapshot, module base address, pointer chain, getlasterror, 32-bit vs 64-bit pointers, wow64, assaultcube, game hacking tutorial, c++, low level programming
