# YouTube package: Game Hacking from Scratch #12

**Title:** Build a Real Trainer: Hotkeys, Toggles and a Clean Exit (Game Hacking from Scratch #12)

**Thumbnail:** `thumbnail.png`

**Comment question** (spoken in the last scene; the description carries it through the studio next_block): Which way out did you test first, and did it put every byte back? Tell me in the comments.

**Description:**

Game Hacking from Scratch, Episode 12. The trainers of episodes 10 and 11 put the game's bytes back only on End: close the window with the X, and the patch stays in the game. Today the C++ trainer gets a structure that cannot forget: a Process class that owns the handle, read and write templates sized to the game's pointers, a Patch that puts the original bytes back in its destructor, and a console control handler, so the X, Ctrl+C and End all end it the same clean way. A status line shows every hotkey, and a cheat whose signature is not found exactly once switches itself off. Proof on our practice target and in AssaultCube, read back by a second program.

Which way out did you test first, and did it put every byte back? Tell me in the comments.

📚 IN THIS EPISODE
✅ The problem: episode 10's trainer, closed with the X, leaves 90 90 in the game (ExitProcess skips the restore)
✅ The leftover patch breaks the next run: the signature is found 0 times and the cheat switches itself off
✅ RAII: leaving a scope runs the destructor (closing brace, return, break)
✅ class Process: OpenProcess in the constructor, CloseHandle in the destructor, five rights, each for a call
✅ read and write as templates; walk with uint32_t for the 32-bit game, uint64_t for the target
✅ class Patch: saves the original bytes, puts them back in its destructor; destroyed before the handle closes
✅ SetConsoleCtrlHandler: the handler runs on a new thread, stops the loop, waits, returns TRUE; trainer.log after the X
✅ Proof: the X, Ctrl+C and the game quitting first, on the target and in AssaultCube, checked with peek.exe

🧪 PRACTICE
Build with build.bat (MSVC, 64-bit), start target.exe, run trainer.exe target.exe and turn F8 on. Leave three ways: End, Ctrl+C, the window's X. After each, read trainer.log and run peek.exe target.exe 100D 2: it must read FF C8. Then change the last byte of F8's signature in trainer.cpp (41 14 to 41 15) and build again: the status line must say not found, and F6 and F7 must still work.
https://github.com/strimpel1/gh-remake/blob/main/videos/ep12-a-trainer-worth-keeping/lab/trainer.cpp
The whole lab folder (target.cpp, trainer.cpp, peek.cpp, build.bat and the real output of every run):
https://github.com/strimpel1/gh-remake/tree/main/videos/ep12-a-trainer-worth-keeping/lab

🛠️ TOOLS IN THIS EPISODE (all free)
• AssaultCube 1.3.0.2, open-source shooter, single player, offline: https://assault.cubers.net
• Visual Studio Community, for the MSVC C++ compiler (cl) that build.bat uses: https://visualstudio.microsoft.com
• target.cpp (episode 10's practice target), trainer.cpp and peek.cpp, the programs written for this series (links above)

⚠️ THE ONE RULE
Everything in this series is practiced on open-source games, offline, and on programs we wrote ourselves. Never on online games, never against other players. The trainer in this episode reads and changes only the memory of a running offline game on your own PC, puts the original bytes back however it is closed, and never touches the game's files on disk.

⏱️ CHAPTERS
0:00 Closed with the X: the bytes go back
0:26 Today: a trainer you can close
0:54 The problem: episode 10's trainer, closed
1:15 Why the X ends the process at once
1:34 The leftover patch breaks the next run
1:55 One cheat off, the rest on
2:16 Exactly one, or switched off
2:29 Leaving a scope runs destructors (RAII)
2:54 class Process: it owns the handle
3:14 Five rights, each for a call
3:35 Templates: read and walk
3:57 class Patch: remembers, restores
4:12 on() and off()
4:30 Declared after, destroyed first
4:48 A handler for the X
5:08 main: register, run, done
5:25 After the X: trainer.log
5:40 One status line
5:53 A fresh target: freeze and patch
6:14 The X, with the patch on
6:30 The log, and a second opinion
6:48 Ctrl+C: the same handler
7:01 The game quits first
7:14 AssaultCube: the same trainer
7:32 F7: the freeze
7:48 F8: the patch
8:03 The X, in the game
8:24 Recap
8:43 Practice
9:07 Next: the same trainer in Python

▶️ New to C++? Start with the full C++ course on this channel.
🤖 Created with AI assistance.

#gamehacking #cpp #reverseengineering #winapi #raii

**Tags:** game hacking, c++ trainer, external trainer c++, raii, destructor, setconsolectrlhandler, console control handler, ctrl_close_event, writeprocessmemory, readprocessmemory, templates c++, signature scanning, nop patch, assaultcube, winapi, game hacking tutorial, c++, low level programming
