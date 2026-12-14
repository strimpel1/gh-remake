# Episode 9 lab: read a game's memory from your own C++ program

The code typed in the episode (Visual Studio Community 2026, empty C++ projects in `C:\gh\target` and `C:\gh\reader`,
x64, Debug, Unicode), and the real output of every run shown on screen.

| File | What it is |
|---|---|
| `target.cpp` | Target: the practice program. Prints its process id, base, the offset of `g_player` and its health and ammo; H and F change them |
| `reader_target.cpp` | The reader as it was for Target (`g_player` at `target.exe+1E4D0` in our build: use the offset YOUR Target prints) |
| `reader.cpp` | The reader for AssaultCube 1.3.0.2, after the fix: `uint32_t` pointers, `[[[ac_client.exe+17E0A8]+364]+14]` |
| `modules.cpp` | The `TH32CS_SNAPMODULE` versus `TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32` test (7 modules versus 95) |
| `build.bat` | Builds all of them with cl, 64-bit, from this folder |
| `*.out.txt` | The real output of the runs in the episode (your process ids and heap addresses will differ) |
| `solutions/` | Answers for practice levels 2 and 3. Try first |

Run order: start `target.exe`, then `reader_target.exe target.exe` (with your own offset). For the game: start
AssaultCube offline, then `reader.exe ac_client.exe`. The reader only reads (`PROCESS_VM_READ`).
