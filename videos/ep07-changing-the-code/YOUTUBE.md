# YouTube package: Game Hacking from Scratch #7

**Title:** Stop Freezing Values: Change the Game's Code Instead (Game Hacking from Scratch #7)

**Thumbnail:** `thumbnail.png`

**Comment question** (spoken in the last scene; the description carries it through the studio next_block): Which game value would you go after first? Tell me in the comments.

**Description:**

Game Hacking from Scratch, Episode 7. Until now we changed values. This episode changes the instruction that writes them. In a real open-source game running offline, two bytes of code (FF 08, dec [eax]) become 90 90, and the ammo counter stops dropping with nothing frozen. Then the same change is rebuilt as a Cheat Engine script with a checkbox: a five-byte jump into new memory and back, with the original bytes restored when you untick it. Finally, a match with bots shows why that first script is wrong: the same instruction runs for every player, so the script learns to check who is firing.

📚 IN THIS EPISODE
✅ Freezing a value against changing the code that writes it
✅ NOP (90): replacing an instruction with nothing, in exactly the same number of bytes
✅ Replace with code that does nothing, and restoring the original bytes from the code list
✅ Auto Assemble and the Code injection template, read line by line: ENABLE, DISABLE, alloc, label, db, dealloc
✅ Why the hook is a five-byte jump, and why a neighbouring instruction moves into the new memory
✅ Adding the script to the cheat table and switching it on and off
✅ Shared code: one instruction, thirteen addresses, in a match with seven bots
✅ Show register states, and a compare and jump so only your own player is affected
✅ Dissect data/structures: the player object field by field

🧪 PRACTICE
Compile patchme.cpp and attach Cheat Engine to it. You and two bots fire through one function. Find the instruction that writes the ammo, replace it with NOPs, restore it, then write an enable/disable script that leaves only your own ammo alone:
https://github.com/strimpel1/gh-remake/blob/main/videos/ep07-changing-the-code/lab/patchme.cpp

🛠️ TOOLS IN THIS EPISODE (all free)
• AssaultCube 1.3.0.2, open-source shooter, single player with bots, offline: https://assault.cubers.net
• Cheat Engine 7.7, open-source memory scanner, disassembler and auto assembler: https://github.com/cheat-engine/cheat-engine
• patchme.cpp, the practice program written for this episode (link above)

⚠️ THE ONE RULE
Everything in this series is practiced on open-source games, offline, against bots, and on programs we wrote ourselves. Never on online games, never against other players. Every change in this episode is made in the memory of our own running process and is gone when the game closes; no file of the game is modified.

⏱️ CHAPTERS
0:00 Firing, and the counter stays at twenty
0:35 The instruction that takes a round
0:51 Freeze the value, or change the code?
1:07 NOP: the instruction that does nothing
1:25 Replace with code that does nothing
2:02 Restoring the original bytes
2:32 What a NOP cannot do
2:47 Auto Assemble and its template
3:13 alloc and label
3:26 The five-byte jump
4:00 DISABLE: leave no trace
4:14 Script version 1
4:42 Switching it on and off
5:16 A match with bots
5:29 One instruction, thirteen addresses
5:44 Shared code
6:02 Who is firing? The registers
6:35 Script version 2: compare, then jump
6:56 The proof
7:11 Registers and flags in injected code
7:25 Dissect data/structures
7:55 The script's one weakness
8:11 Recap
8:28 Practice
8:47 Next: Scripts That Survive an Update

▶️ New to C++? Start with the full C++ course on this channel.
🤖 Created with AI assistance.

#gamehacking #cheatengine #reverseengineering #assembly #cpp

**Tags:** game hacking, cheat engine, cheat engine tutorial, code injection, auto assembler, cheat engine script, nop, shared code, dissect data structures, x86 assembly, reverse engineering, assaultcube, c++, low level programming
