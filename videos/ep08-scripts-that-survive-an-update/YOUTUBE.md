# YouTube package: Game Hacking from Scratch #8

**Title:** Why Your Cheat Engine Script Breaks After an Update (Game Hacking from Scratch #8)

**Thumbnail:** `thumbnail.png`

**Comment question** (spoken in the last scene; the description carries it through the studio next_block): Which value would your first trainer change? Tell me in the comments.

**Description:**

Game Hacking from Scratch, Episode 8. A Cheat Engine script tied to an address is tied to one build of the program. Here a practice program gets an update, the old script writes its no-ops over the wrong instruction, and the program dies with an illegal instruction. The fix is a signature: an array of bytes that finds the code by what it looks like, with wildcards on the bytes that change when the program is rebuilt. Before that, floats: the instructions that load, multiply and store them, in a real open-source game running offline and in our own program, where a damage multiplier is hiding in plain sight. At the end, episode 7's ammo script for the game is rewritten to find its code by a signature.

📚 IN THIS EPISODE
✅ Floats in code: XMM registers, movss, mulss, addss and subss, and the older FPU family (fld, fstp)
✅ What writes to the player's position in AssaultCube: load, calculate, store
✅ Finding a damage multiplier in the code and halving the damage with it
✅ Why a script for a fixed address breaks when the program is rebuilt, and what the crash looks like
✅ Array of byte scans in Cheat Engine, and why Writable must not be ticked for code
✅ Wildcards (??): which bytes change in a rebuild (call and jump targets, addresses of globals) and which do not
✅ How long a signature must be: add bytes until exactly one result is left
✅ aobscanmodule and registersymbol: one script that works in both builds
✅ Cheat Engine's AOB Injection template, and what to check in the signature it picks
✅ Episode 7's ammo script for AssaultCube, found by a signature
✅ What a signature cannot survive, and what to do then

🧪 PRACTICE
Build findme.cpp twice with build_both.bat: build 1, and build 2 after the "update". Write a signature that finds the subss of sprint() exactly once in both builds. "findme.exe answer" prints where it really is in each build, so you can check your result:
https://github.com/strimpel1/gh-remake/blob/main/videos/ep08-scripts-that-survive-an-update/lab/findme.cpp
The whole lab folder (findme.cpp, build_both.bat and both builds' output):
https://github.com/strimpel1/gh-remake/tree/main/videos/ep08-scripts-that-survive-an-update/lab

🛠️ TOOLS IN THIS EPISODE (all free)
• AssaultCube 1.3.0.2, open-source shooter, single player, offline: https://assault.cubers.net
• Cheat Engine 7.7, open-source memory scanner, disassembler and auto assembler: https://github.com/cheat-engine/cheat-engine
• findme.cpp and build_both.bat, the practice program written for this episode (link above)

⚠️ THE ONE RULE
Everything in this series is practiced on open-source games, offline, and on programs we wrote ourselves. Never on online games, never against other players. Every change in this episode is made in the memory of our own running process and is gone when the program closes; no file of the game is modified.

⏱️ CHAPTERS
0:00 The script worked yesterday
0:13 Find the code by its bytes, not its address
0:38 Floats have their own instructions
0:57 What writes to the player's position?
1:15 Load, calculate, store
1:34 The older family: the FPU
1:47 findme.exe, the practice program
2:04 What writes to the health?
2:21 The multiplier inside hit()
2:41 Half the damage
2:59 A script for one fixed address
3:14 Build 1: the script works
3:25 The update: build 2
3:35 The same address, a different instruction
3:55 Four no-ops in the wrong place
4:10 Illegal instruction
4:23 The address moved, the bytes did not
4:40 Array of byte scan
4:59 Build 2: found zero. What changed?
5:19 Wildcards: ?? is any byte
5:38 Which bytes change in a rebuild?
5:53 How long should a signature be?
6:09 aobscanmodule and registersymbol
6:28 One script, both builds
6:42 The AOB Injection template
6:57 AssaultCube: two bytes are not enough
7:14 Six bytes, exactly one result
7:26 Episode 7's script, by signature
7:42 Ticked and unticked
7:59 When the code itself changes
8:16 Recap: the Cheat Engine track
8:33 Practice
8:51 Next: your own trainer in C++

▶️ New to C++? Start with the full C++ course on this channel.
🤖 Created with AI assistance.

#gamehacking #cheatengine #reverseengineering #assembly #cpp

**Tags:** game hacking, cheat engine, cheat engine tutorial, aob scan, array of bytes, aob injection, cheat engine script, signature scanning, floats in assembly, movss, sse, x86 assembly, reverse engineering, assaultcube, c++, low level programming
