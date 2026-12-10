# YouTube package: Game Hacking from Scratch #12

**Title:** Build a Real Trainer: Hotkeys, Toggles and a Clean Exit (Game Hacking from Scratch #12)

**Thumbnail:** `thumbnail.png`

**Comment question** (spoken in the last scene; the description carries it through the studio next_block): Which way out did you test first, and did it put every byte back? Tell me in the comments.

**Description:**

Game Hacking from Scratch, Episode 12. The trainers of episodes 10 and 11 put the game's bytes back only when you press End. Close the window with the X and the patch stays in the game, and the next run cannot even find its code. Today we give the C++ trainer a structure that cannot forget: a Process class that owns the handle, read and write templates sized to the game's pointers, a Patch that saves the original bytes and puts them back in its destructor, and a console control handler, so closing the window, Ctrl+C and End all end the trainer the same clean way. Every cheat sits on one status line with its hotkey, and a cheat whose signature is not found exactly once switches itself off and says so. Proof on our practice target and in AssaultCube: the trainer's window closed with the X, and a second program reads the original bytes back.

Which way out did you test first, and did it put every byte back? Tell me in the comments.

📚 IN THIS EPISODE
✅ The problem: episode 10's trainer, closed with the X, leaves 90 90 in the game
✅ Why: the default console handler calls ExitProcess, and the restore code never runs
✅ The leftover patch breaks the next run: the signature is found 0 times, and the cheat switches itself off
✅ RAII: a destructor runs at the closing brace, on a return, on a break
✅ class Process: OpenProcess in the constructor, CloseHandle in the destructor, no copies
✅ Five rights on the handle, each for a call; the checker peek.exe asks for PROCESS_VM_READ alone
✅ read and write as templates: sizeof(T) bytes; walk with uint32_t for the 32-bit game, uint64_t for the target
✅ class Patch: saves the original bytes, puts them back in its destructor, reads them back
✅ Destruction order: declared after the Process, so every patch is undone while the handle is still open
✅ SetConsoleCtrlHandler: the handler runs on a new thread, stops the loop, waits, returns TRUE
✅ Why the trainer writes trainer.log after the X: console functions may not work while the window closes
✅ One status line with every hotkey: off, ON or not found
✅ Proof on the target: the X, Ctrl+C, and the game quitting first
✅ AssaultCube: F7 freezes the magazine, F8 patches dec [eax], the X puts FF 08 back, peek reads it

🧪 PRACTICE
Build the lab programs with build.bat (MSVC, 64-bit), start target.exe, run trainer.exe target.exe and turn F8 on. Leave the trainer three ways: End, Ctrl+C, and the window's X. After each one, read trainer.log and run peek.exe target.exe 100D 2: it must read FF C8. Then change the last byte of F8's signature in trainer.cpp (41 14 becomes 41 15) and build again: the status line must say not found, and F6 and F7 must still work.
https://github.com/strimpel1/gh-remake/blob/main/videos/ep12-a-trainer-worth-keeping/lab/trainer.cpp
https://github.com/strimpel1/gh-remake/blob/main/videos/ep12-a-trainer-worth-keeping/lab/target.cpp
https://github.com/strimpel1/gh-remake/blob/main/videos/ep12-a-trainer-worth-keeping/lab/peek.cpp
https://github.com/strimpel1/gh-remake/blob/main/videos/ep12-a-trainer-worth-keeping/lab/build.bat
The whole lab folder (target.cpp, trainer.cpp, peek.cpp, build.bat and the real output of every run in the video):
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
1:16 Why the X ends the process at once
1:35 The leftover patch breaks the next run
1:56 One cheat off, the rest on
2:17 Exactly one, or switched off
2:30 Destructors always run (RAII)
2:55 class Process: it owns the handle
3:15 Five rights, each for a call
3:36 Templates: read and walk
3:58 class Patch: remembers, restores
4:13 on() and off()
4:31 Declared after, destroyed first
4:49 A handler for the X
5:08 main: register, run, done
5:26 After the X: trainer.log
5:40 One status line
5:53 A fresh target: freeze and patch
6:17 The X, with the patch on
6:33 The log, and a second opinion
6:50 Ctrl+C: the same handler
7:03 The game quits first
7:17 AssaultCube: the same trainer
7:35 F7: the freeze
7:51 F8: the patch
8:05 The X, in the game
8:27 Recap
8:46 Practice
9:09 Next: the same trainer in Python

▶️ New to C++? Start with the full C++ course on this channel.
🤖 Created with AI assistance.

#gamehacking #cpp #reverseengineering #winapi #raii

**Tags:** game hacking, c++ trainer, external trainer c++, raii, destructor, setconsolectrlhandler, console control handler, ctrl_close_event, writeprocessmemory, readprocessmemory, templates c++, signature scanning, nop patch, assaultcube, winapi, game hacking tutorial, c++, low level programming
