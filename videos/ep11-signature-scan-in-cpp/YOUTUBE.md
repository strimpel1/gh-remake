# YouTube package: Game Hacking from Scratch #11

**Title:** Find Code by Its Bytes From Your Own Program (Game Hacking from Scratch #11)

**Thumbnail:** `thumbnail.png`

**Comment question** (spoken in the last scene; the description carries it through the studio next_block): Which byte of a signature would you turn into a wildcard first, and why? Tell me in the comments.

**Description:**

Game Hacking from Scratch, Episode 11. We write a signature scanner in C++, in Visual Studio, line by line, starting from episode 10's trainer. Every Windows function gets its page on Microsoft Learn first (syntax, what goes in, what comes out, the return value, the remarks, the header and the library) and every standard library piece its page on cppreference. The build fails on purpose when a header is missing, and a read fails for real when it runs past the module: we read the error, then the page that explains it. Proof: the same trainer.exe, not rebuilt, patches Find Me build 1 and build 2, then finds AssaultCube's dec [eax] by six bytes alone.

Which byte of a signature would you turn into a wildcard first, and why? Tell me in the comments.

📚 IN THIS EPISODE
✅ A table of cheats with no address in it: a struct, uint8_t, a row per program
✅ Parsing "F3 0F 5C C8 ?? ??" into bytes and a mask: find, substr, std::stoul in base 16
✅ Why std::vector and not an array, and what std::stoul throws (and the try / catch for it)
✅ The first compiler error: wstring is not a member of std, fixed from cppreference
✅ MODULEENTRY32W.modBaseSize through an [out] pointer
✅ The module plus one page in one ReadProcessMemory: error 299, and why
✅ VirtualQueryEx and MEMORY_BASIC_INFORMATION: state, protection, region size
✅ Walking the regions, reading only what can be read, searching with the mask
✅ Exactly one result, or touch nothing
✅ Find Me build 1 at +102A, build 2 at +108A, AssaultCube at +C73EF

🧪 PRACTICE
1. Close the video, start an empty project and write the scanner again with only the docs open.
2. Scan the whole process, not only the module (GetSystemInfo). My answer: lab/solutions/scan_all.cpp
3. Find a signature for the subss of sprint() that gives exactly one result in build 1 and build 2: trainer.exe findme.exe "your bytes". Check it with findme.exe answer.
https://github.com/strimpel1/gh-remake/tree/main/videos/ep11-signature-scan-in-cpp/lab

📖 THE PAGES WE READ
VirtualQueryEx: https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-virtualqueryex
MEMORY_BASIC_INFORMATION: https://learn.microsoft.com/en-us/windows/win32/api/winnt/ns-winnt-memory_basic_information
Memory protection constants: https://learn.microsoft.com/en-us/windows/win32/memory/memory-protection-constants
ReadProcessMemory: https://learn.microsoft.com/en-us/windows/win32/api/memoryapi/nf-memoryapi-readprocessmemory
MODULEENTRY32W: https://learn.microsoft.com/en-us/windows/win32/api/tlhelp32/ns-tlhelp32-moduleentry32w
std::stoul: https://en.cppreference.com/w/cpp/string/basic_string/stoul
std::basic_string (std::wstring): https://en.cppreference.com/w/cpp/string/basic_string
std::vector: https://en.cppreference.com/w/cpp/container/vector

🛠️ TOOLS (all free)
• Visual Studio Community 2026 (C++ desktop workload): https://visualstudio.microsoft.com
• AssaultCube 1.3.0.2, open-source, single player, offline: https://assault.cubers.net

⚠️ THE ONE RULE
Everything in this series is practiced on open-source games, offline, and on programs we wrote ourselves. Never on online games, never against other players. The trainer reads and changes only the memory of a running offline game on your own PC, puts the original bytes back on End, and never touches the game's files.

#gamehacking #cpp #reverseengineering

⏱️ CHAPTERS
0:00 A trainer with no address in it
0:42 Episode 8: the code moved, the bytes did not
1:40 Episode 10's project
2:20 A table of signatures
3:56 First run
4:11 Text into bytes and a mask
6:01 std::stoul on cppreference
7:07 The build fails: a missing header
8:04 Parsing, for real
9:00 The module's size
9:49 One read for the whole module: error 299
10:54 VirtualQueryEx on Microsoft Learn
12:18 What is after the module?
13:07 Walking the regions
14:20 Memory protection constants
14:41 Reading and searching each region
16:28 Two results, then one
17:01 Exactly one, then patch
17:56 Find Me build 1 and build 2
18:43 AssaultCube: FF 08 alone, then six bytes
19:32 The patch in the game
19:54 No address anywhere
20:11 How to do it yourself
20:44 Practice
21:32 Next: a trainer worth keeping

▶️ New to C++? Start with the full C++ course on this channel.
🤖 Created with AI assistance.

**Tags:** game hacking, signature scan, pattern scan c++, aob scan, array of bytes, virtualqueryex, memory_basic_information, readprocessmemory, moduleentry32w, std::stoul, std::vector, memory protection constants, external trainer c++, assaultcube, visual studio c++, microsoft docs, winapi tutorial, reverse engineering
