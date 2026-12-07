# YouTube package: Game Hacking from Scratch #10

**Title:** Infinite Ammo From Your Own C++ Program: WriteProcessMemory (Game Hacking from Scratch #10)

**Thumbnail:** `thumbnail.png`

**Comment question** (spoken in the last scene; the description carries it through the studio next_block): Freeze or patch: which would you use for the health, and why? Tell me in the comments.

**Description:**

Game Hacking from Scratch, Episode 10. Last time our own C++ program could only read a game. Today it writes, in the two ways Cheat Engine showed us in episodes 6 and 7: first by freezing the value, writing the magazine back again and again from a loop, then by changing the game's code, turning the two bytes of the instruction that takes a round into two NOPs. All with hotkeys, while the game has the focus. And when the trainer quits, it puts every byte back. First on a practice program, Target, that prints its own ammo and its own code bytes, so every step can be checked. Then on a real open-source game running offline.

📚 IN THIS EPISODE
✅ Two ways to keep the ammo: freeze the value, or change the code
✅ A walk function that follows the pointer chain [[[ac_client.exe+17E0A8]+364]+14] fresh every time, one read per pair of brackets, and why: a weapon switch moves the end of the chain
✅ OpenProcess with four rights, each for a call we make: PROCESS_VM_READ, PROCESS_VM_WRITE, PROCESS_VM_OPERATION and SYNCHRONIZE
✅ The real failure when one right is missing: VirtualProtectEx and WriteProcessMemory both fail with error 5, access denied
✅ WriteProcessMemory: handle, address, variable, size
✅ GetAsyncKeyState: a hotkey that works while the game has the focus, one press per toggle
✅ The freeze loop, and its weakness: the game still takes the round, the HUD flickers between 19 and 20
✅ Episode 7's patch from C++: dec [eax] at ac_client.exe+C73EF, FF 08 to 90 90
✅ VirtualProtectEx to PAGE_EXECUTE_READWRITE, the write, the old protection back, FlushInstructionCache, and the bytes read back
✅ What happened on this PC without VirtualProtectEx, and why the trainer does it the documented way anyway
✅ Freeze or patch: what each one costs (one instruction serves every player, bots too)
✅ End: put the original bytes back before quitting
✅ WaitForSingleObject with a timeout of 0: noticing that the game has closed

🧪 PRACTICE
Build the lab programs with build.bat (MSVC, 64-bit), start target.exe, then run "trainer.exe target.exe" and try F7 and F8: Target's own screen shows the ammo and the two code bytes, so you can check every step. Then add F6 to the trainer: freeze the health at player+10. Press H in target.exe (a hit takes 10): the health must stay at 100.
https://github.com/strimpel1/gh-remake/blob/main/videos/ep10-write-it-back/lab/target.cpp
https://github.com/strimpel1/gh-remake/blob/main/videos/ep10-write-it-back/lab/trainer.cpp
https://github.com/strimpel1/gh-remake/blob/main/videos/ep10-write-it-back/lab/build.bat
The whole lab folder (target.cpp, trainer.cpp, build.bat, the disassembly of fire() and the real output of every run in the video):
https://github.com/strimpel1/gh-remake/tree/main/videos/ep10-write-it-back/lab

🛠️ TOOLS IN THIS EPISODE (all free)
• AssaultCube 1.3.0.2, open-source shooter, single player, offline: https://assault.cubers.net
• Visual Studio Community, for the MSVC C++ compiler (cl) that build.bat uses: https://visualstudio.microsoft.com
• target.cpp and trainer.cpp, the programs written for this episode (links above)

⚠️ THE ONE RULE
Everything in this series is practiced on open-source games, offline, and on programs we wrote ourselves. Never on online games, never against other players. The trainer in this episode changes only the memory of a running offline game on your own PC, puts the original bytes back when it quits, and never touches the game's files on disk.

⏱️ CHAPTERS
0:00 My own program, keeping the magazine full
0:15 Today: write it back
0:36 Two ways to keep the ammo
0:54 Two targets, and fire() in Target
1:20 What the trainer knows
1:42 walk(): one read per pair of brackets
2:00 The chain, by hand
2:20 Why fresh every time
2:40 OpenProcess: four rights
3:02 One right missing: error 5
3:21 Freeze: WriteProcessMemory in a loop
3:39 A hotkey: GetAsyncKeyState
3:59 Freeze, on the target
4:19 Freeze, in the game
4:40 The weakness of a freeze
4:59 The code that takes the round
5:19 VirtualProtectEx: make it writable
5:35 Write, protection back, flush
5:52 The patch, on the target
6:12 Without VirtualProtectEx
6:30 The patch, in the game
6:47 Freeze or patch?
7:04 End: put the bytes back
7:23 End, in the game
7:36 The game closed first
7:59 Recap
8:18 Practice
8:40 Next: find code by its bytes

▶️ New to C++? Start with the full C++ course on this channel.
🤖 Created with AI assistance.

#gamehacking #cpp #reverseengineering #winapi #writeprocessmemory

**Tags:** game hacking, writeprocessmemory, c++ game hacking, external trainer c++, infinite ammo, virtualprotectex, flushinstructioncache, getasynckeystate, openprocess access rights, process_vm_operation, nop patch, freeze value, pointer chain, winapi, assaultcube, game hacking tutorial, c++, low level programming
