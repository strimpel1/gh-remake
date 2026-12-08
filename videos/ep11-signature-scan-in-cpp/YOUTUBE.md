# YouTube package: Game Hacking from Scratch #11

**Title:** Find Code by Its Bytes From Your Own Program (Game Hacking from Scratch #11)

**Thumbnail:** `thumbnail.png`

**Comment question** (spoken in the last scene; the description carries it through the studio next_block): Which byte of a signature would you turn into a wildcard first, and why? Tell me in the comments.

**Description:**

Game Hacking from Scratch, Episode 11. Last time our C++ trainer patched the game at an address we typed in, and an update can move that address. Today the trainer finds the code itself, by its bytes: episode 8's signature, searched from our own program, the way Cheat Engine did it for us. We turn a pattern like "F3 0F 5C C8 ?? ??" into bytes and a list of which ones count, ask Windows where every region of the module starts and ends with VirtualQueryEx, read each readable region in one piece, and patch only when there is exactly one result. Proof: the same trainer.exe, not rebuilt, patches Find Me build 1 and build 2, whose code sits at different places, and then finds AssaultCube's dec [eax] by six bytes alone.

Which byte of a signature would you turn into a wildcard first, and why? Tell me in the comments.

📚 IN THIS EPISODE
✅ Why a fixed address belongs to one build, and why the bytes survive an update
✅ Episode 8's signature: 23 bytes, the last four of them wildcards
✅ parse(): text into bytes plus a "known" list, where ?? means any byte
✅ match_at(): every known byte must be equal, a wildcard matches anything
✅ The module's base and size from episode 9's module snapshot (modBaseAddr, modBaseSize)
✅ A module is several regions: execute read, read only, read write
✅ The mistake build: reading in 64 KB pieces runs past the module and ReadProcessMemory fails with error 299
✅ VirtualQueryEx, region by region: committed and readable, one read per region, then jump to the region's end
✅ One more right on the handle: PROCESS_QUERY_INFORMATION, as Microsoft's documentation asks
✅ The search: every position, every hit an address in the other program
✅ Exactly one result, or touch nothing: the short pattern finds two and the trainer refuses
✅ One trainer, two builds: Find Me build 1 patched at +102A, build 2 at +108A
✅ AssaultCube: FF 08 alone finds 54, the six bytes FF 08 8D 44 24 1C find exactly one, at ac_client.exe+C73EF
✅ The patch and End in the game: the magazine stays at 20, then counts down again

🧪 PRACTICE
Build the lab programs with build.bat (MSVC, 64-bit), start build1\findme.exe, then run the trainer with a signature of your own in quotes, for example: trainer.exe findme.exe "F3 0F 5C C8 ?? ??". It scans, lists every place it finds, and patches nothing. Find a signature for the subss of sprint() that gives exactly one result in build 1 and in build 2. "findme.exe answer" tells you where it really is.
https://github.com/strimpel1/gh-remake/blob/main/videos/ep11-signature-scan-in-cpp/lab/trainer.cpp
https://github.com/strimpel1/gh-remake/blob/main/videos/ep11-signature-scan-in-cpp/lab/findme.cpp
https://github.com/strimpel1/gh-remake/blob/main/videos/ep11-signature-scan-in-cpp/lab/build.bat
The whole lab folder (findme.cpp, trainer.cpp, build.bat and the real output of every run in the video):
https://github.com/strimpel1/gh-remake/tree/main/videos/ep11-signature-scan-in-cpp/lab

🛠️ TOOLS IN THIS EPISODE (all free)
• AssaultCube 1.3.0.2, open-source shooter, single player, offline: https://assault.cubers.net
• Visual Studio Community, for the MSVC C++ compiler (cl) that build.bat uses: https://visualstudio.microsoft.com
• findme.cpp (episode 8's practice program) and trainer.cpp, the programs written for this series (links above)

⚠️ THE ONE RULE
Everything in this series is practiced on open-source games, offline, and on programs we wrote ourselves. Never on online games, never against other players. The trainer in this episode reads and changes only the memory of a running offline game on your own PC, puts the original bytes back when it quits with End, and never touches the game's files on disk.

⏱️ CHAPTERS
0:00 My trainer, with no address in it
0:16 Today: find it by its bytes
0:43 Episode 8: the code moved
1:00 The bytes did not move
1:20 Four jobs
1:38 Job 1: text into bytes
1:59 parse() in C++
2:17 match_at(): one place
2:31 Job 2: the module's base and size
2:46 A module is several regions
3:04 Reading 64 KB at a time: error 299
3:23 One bad page fails the call
3:39 Job 3: VirtualQueryEx, region by region
3:59 One more right: PROCESS_QUERY_INFORMATION
4:14 The scan of Find Me
4:31 Job 4: every position
4:44 Exactly one, or nothing
5:02 Two results: nothing is patched
5:18 Build 1: found, then patched
5:37 End: the bytes back
5:50 Build 2: the same trainer
6:21 AssaultCube: episode 8's six bytes
6:38 FF 08 alone: 54 results
7:00 Six bytes: exactly one
7:23 The patch, in the game
7:38 End, in the game
7:52 No address anywhere
8:10 Recap
8:30 Practice
8:52 Next: a trainer worth keeping

▶️ New to C++? Start with the full C++ course on this channel.
🤖 Created with AI assistance.

#gamehacking #cpp #reverseengineering #winapi #signaturescanning

**Tags:** game hacking, signature scanning, pattern scanning c++, aob scan, array of bytes scan, virtualqueryex, readprocessmemory, memory regions, external trainer c++, wildcard signature, cheat engine aob, nop patch, assaultcube, winapi, game hacking tutorial, c++, low level programming
