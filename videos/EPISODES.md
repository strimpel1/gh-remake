# Game Hacking from Scratch: how an episode is made

The long YouTube series of this repo. One folder per episode: `videos/epNN-<slug>/`. Episodes 1 and 2 are the reference:
read `ep01-bytes-behind-the-health-bar/build.py` and `ep02-why-the-address-changes/build.py` before writing a new one.

## The format the owner chose

- **One continuous video, 7 to 9 minutes.** No lesson title cards, no chapter cards, no mini-game, no recap of "lesson 1.2".
  One short title scene after the cold open, then straight teaching, scene after scene, each one carrying the thought on.
- **Clear and straightforward.** One idea per scene, 8 to 20 seconds of narration per scene, about 30 to 40 scenes.
- **Real captures wherever one is possible:** the open-source game running offline, the real tool attached to it, the
  real output of a small program written for the episode. Diagrams (cells, cards, tiles) explain; captures prove.
- **Every episode ends with** a recap scene, a practice scene (a program the viewer compiles, or a task in the practice
  game) and a "next time" scene that teases the next episode by its real title.
- The look is the kit's: pale teal paper, dark teal ink, orange accents. Do not restyle it.

## The season

| # | Folder | Title on YouTube | Source: site lessons (1-8) or curriculum units (9+) | Teases next as |
|---|---|---|---|---|
| 1 | `ep01-bytes-behind-the-health-bar` | What 100 Health Really Looks Like in Memory | 1.1, 1.2 | Why the Address Changes |
| 2 | `ep02-why-the-address-changes` | Why the Health Address Changes Every Restart | 1.3, 1.4 | Read One Line of Assembly |
| 3 | `ep03-read-one-line-of-assembly` | The One Line of Assembly That Takes Your Ammo | 1.5 reading assembly, 1.7 stack and calling conventions | Inside the Files |
| 4 | `ep04-inside-the-files` | 9999 Gold With a Hex Editor, and What Is Inside an EXE | 1.6 hex editing files, 1.8 PE, processes and WinAPI | Your First Memory Scan |
| 5 | `ep05-your-first-memory-scan` | How to Find a Value in a Game's Memory with Cheat Engine | 2.1 first scan, 2.2 scan types and unknown values | Finding the Pointer |
| 6 | `ep06-finding-the-pointer` | How to Find a Pointer in a Game You Have Never Seen | 2.3 finding pointers, 2.4 cheat tables and hotkeys | Changing the Code |
| 7 | `ep07-changing-the-code` | Stop Freezing Values: Change the Game's Code Instead | 2.5 code injection and scripts, 2.6 shared code and structures | Scripts That Survive an Update |
| 8 | `ep08-scripts-that-survive-an-update` | Why Your Cheat Engine Script Breaks After an Update | 2.7 floats and multipliers, 2.8 AOB and updating scripts | Your own trainer, in C++ (end of the Cheat Engine track) |
| 9 | `ep09-your-own-trainer` **REMAKE: code-along (v1 rejected 2026-12-13)** | Read a Game's Memory From Your Own C++ Program | §4 brief "ep09" below | Write It Back |
| 10 | `ep10-write-it-back` **REMAKE: code-along (v1 rejected 2026-12-13)** | Infinite Ammo From Your Own C++ Program: WriteProcessMemory | §4 brief "ep10" below | Scan for a Signature in C++ |
| 11 | `ep11-signature-scan-in-cpp` **REMAKE: code-along (v1 rejected 2026-12-13)** | Find Code by Its Bytes From Your Own Program | §4 brief "ep11" below | A Trainer Worth Keeping |
| 12 | `ep12-a-trainer-worth-keeping` **REMAKE: code-along (v1 rejected 2026-12-13)** | Build a Real Trainer: Hotkeys, Toggles and a Clean Exit | §4 brief "ep12" below | The Same Trainer in Python |
| 13 | `ep13-the-same-trainer-in-python` | The Same Trainer in Python: Same Four Windows Calls | §4 brief "ep13" below | Every Player in the Match |
| 14 | `ep14-every-player-in-the-match` | Read Every Player in the Match: the Entity List | §4 brief "ep14" below | Reverse engineering tools: x64dbg (start of the next arc) |

Episodes 1-8: the lesson texts are in `site/_source/01-foundations/` and `site/_source/02-cheat-engine/` (Hebrew). Use them
for what to cover and in what order; write the English narration fresh. Episodes 9 and later have no site lesson: the
brief under "Arc 3" below says what to cover, and the curriculum unit it names (`CURRICULUM.md`) is the source of the
topic only, never of facts: every fact is verified on our own captures and programs as for any episode. An episode may
assume everything earlier episodes taught, and nothing else. Titles follow the pattern
`"<Concrete promise or question> (Game Hacking from Scratch #N)"`. A title in the table is a working title: the producer
may sharpen it, then writes the final one back into the table.

## The one rule of the series (never break it)

Practice only on open-source games played **offline** and on programs written for the episode. Never an online game,
never other players, nothing about getting past an anti-cheat. Episode 1 says this out loud; later episodes show it by
example. If a lesson's source text goes beyond that, leave that part out.

The owner extended it on 2026-12-07 for the full curriculum (sections 0-15): everything offline, on open-source,
intentionally vulnerable or purpose-built practice targets only. Malware content is analysis and defence, never a
deployable sample. Nothing is built to beat a live anti-cheat or to defraud a real service; the few later units that
would need that are made as "how it works" episodes on our own targets, not dropped. If one specific episode would still
cross into real operational harm, the producer stops and flags that episode to the owner instead of making it.

## Arc 3: your own trainer (episodes 9-14)

### CODE-ALONG FORMAT (owner, 2026-12-13): this overrides "The format the owner chose" for every coding episode

The first versions of episodes 9-12 were rejected by the owner after release scheduling: "a very shallow coding tutorial,
focused too much on the trainer creation itself". A viewer finished episode 9 and could not do its practice: they did
not know which headers or libraries to include and had never been shown a Microsoft docs page. "I don't like skiddy
scripters, I'm here to teach people real skill instead of copy pasting." The old uploads are private and off the
schedule (kept, not deleted); episodes 9-12 are remade in this format, and 13 onward are made in it.

**The trainer is the vehicle; programming is the lesson.** A viewer who finishes the episode can write the program
again from an empty project, without our lab file open, and can read the docs page of a Windows function they have
never seen.

- **Length 15 to 25 minutes**, still one continuous video (no lesson cards). About 60 to 110 scenes. The length is a guide, not a
  gate (owner, 2026-12-14): never spend a pass trimming because an episode runs a little over.
- **On screen, a mix:** real captures of Visual Studio (Community 2026, `devenv.exe`) and of the Microsoft Learn page
  in a browser for setup, docs and real errors; the kit's animated cards for explaining one line or one type at a time.
- **Start from an empty project the viewer can reproduce** (episode 9 does it in full; later episodes show it in a few
  seconds and say "same as episode 9"): New Project, the template, the x64 / Debug configuration, the character set
  (Unicode), where the .exe ends up, how to run it with arguments (Debugging > Command Arguments, or from a terminal).
- **Every new Windows function gets a docs beat**, on the real learn.microsoft.com page: how you find it (search the
  function name), the syntax block, each parameter we pass and why, the `[in]` / `[out]` markers, the Return value
  section (what success and failure look like: `NULL` for OpenProcess, `INVALID_HANDLE_VALUE` for
  CreateToolhelp32Snapshot, `0`/FALSE for ReadProcessMemory, and "call GetLastError"), the Remarks lines that matter,
  and the **Requirements table: Header and Library**, which is how you know what to `#include` and what to link.
  Say honestly what the page says (verified 2026-12-13: ReadProcessMemory's page lists Library `onecore.lib`, the
  toolhelp functions `Kernel32.lib`; a default project links `kernel32.lib`, which also has ReadProcessMemory, so it
  links without adding anything; show Linker > Input > Additional Dependencies once). Structures get their own page
  (PROCESSENTRY32W's `dwSize`: "If you do not initialize dwSize, Process32First fails").
- **Every Windows type and C++ construct is explained the first time it is typed**: `DWORD`, `BOOL` vs `bool`, `HANDLE`,
  `LPCVOID` / `LPVOID` (the `LP` and `C` in the name), `SIZE_T`, `wchar_t` / `L"..."`, the `W` and `A` versions and
  `UNICODE`, `= {}`, `sizeof`, `do ... while`, the cast to `LPCVOID`, `uintptr_t` vs `uint32_t`, printf formats used.
- **Code is written on screen line by line, in the order a programmer writes it**, compiled and run often (after each
  job, not once at the end). Real compiler and linker errors are part of the lesson: at least one real missing-include
  error (e.g. `CreateToolhelp32Snapshot` without `<tlhelp32.h>`: read the real error text, then fix it from the
  Requirements table) and one real runtime failure read through GetLastError. Never stage an error the narration
  pretends was an accident: say "watch what happens if we leave it out".
- **The practice is doable with only what the episode showed**, and has three levels: (1) rebuild the program from an
  empty project with the docs open (the lab file is the answer key, not the starting point); (2) a small extension that
  needs one docs page the episode did NOT read, named in the description (e.g. print the process's full path with
  `QueryFullProcessImageNameW`: find its header, library and access right yourself); (3) the game task. `lab/` holds
  the finished file and, for level 2, `solutions/`.
- **The recap is a "how to do it yourself" checklist**, not a list of function names: search the docs, read the return
  value, include the header, check the library, set dwSize, ask GetLastError.
- **Course-site notes for these episodes are a written code-along**: every code block from the video, annotated, the docs
  links, the Requirements of each function as a small table.
- Captures of Visual Studio and the browser: editor font large enough to read at 1080p (zoom 140-170 %), one file on
  screen, crop to the window. **Nothing personal may appear**: hide the VS account name/avatar (top right), use a
  neutral project path (e.g. `C:\gh\reader`), a clean browser window with no bookmarks bar, profile picture, other
  tabs or extensions. Look at every frame's corners. Typing may be automated (SendInput) at a believable speed; turn
  off auto brace completion / IntelliSense commit so what is typed is what appears.
- The reviewer checks all of the above, plus: could a beginner who only watched this episode (and earlier ones) write
  the program? List every line on screen that was never explained.


Curriculum section 4 (External Trainers). The Cheat Engine track ended with "until now Cheat Engine did all of this for
us"; this arc writes each of those jobs ourselves, in C++, one per episode, and every episode ends with a trainer that
works. The CSGO units of section 4 (radar, triggerbot, anti-flash) are about an online game with an anti-cheat: their
techniques are taught here on AssaultCube offline with bots, the rest of them is left out.

Things every episode of the arc shares:
- **Two targets.** Our own practice program first (exact numbers, nothing hidden), then AssaultCube 1.3.0.2 offline,
  with the offsets in `lab/README.md` (player pointer `ac_client.exe+17E0A8`, health `+EC`, magazine via
  `[[[ac_client.exe+17E0A8]+364]+14]`, `dec [eax]` at `ac_client.exe+C73EF`). Re-verify each one with `lab/peek.py`.
- **AssaultCube is 32-bit, the trainer is built 64-bit** (`build.bat`). Pointers read from the game are 4 bytes:
  `uint32_t`, never `uintptr_t`. Episode 9 shows this mistake happening once, on screen, and fixes it.
- **The trainer source is the practice program.** It lives in `videos/epNN-*/lab/`, compiles with `build.bat`, and its
  real output (`<name>.out.txt`) is captured next to it. Code cards show the real file; a shortened card says so.
- **Least access.** `OpenProcess` asks only for the rights the episode uses, and the narration says which and why.
  The trainer runs as the normal user, like Cheat Engine did in this series.
- Captures: the trainer's console next to the game or the practice program, with Cheat Engine open only when its
  value is the proof.

Briefs (what to cover; the producer decides the scenes):
- **ep09 `ep09-your-own-trainer`: read memory.** Find the process by name (`CreateToolhelp32Snapshot`,
  `Process32FirstW`/`NextW`) and its PID; `OpenProcess` with `PROCESS_VM_READ` (plus `PROCESS_QUERY_LIMITED_INFORMATION`
  if used); the module's base (`Module32FirstW`, `TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32` from a 64-bit trainer);
  `ReadProcessMemory` of the player pointer, then the health and the magazine, printed live while you play. The errors a
  viewer will hit (game not running, wrong process name, the 8-byte pointer mistake) and `GetLastError`. Practice: a
  small target program with a static pointer to a heap player, and the reader for it; then point the reader at the game.
- **ep10 `ep10-write-it-back`: write memory.** A function that walks a pointer chain fresh every time (episode 6's
  `[[[base+17E0A8]+364]+14]`), `WriteProcessMemory` to the magazine, a hotkey with `GetAsyncKeyState`. Freezing from a
  loop against changing the code: episode 7's `FF 08` to `90 90` done from C++, which needs `VirtualProtectEx` (code is
  not writable, episode 8 said so), then the old protection back, `FlushInstructionCache`, and the original bytes back
  when the trainer quits. Notice the game closing (`GetExitCodeProcess` or `WaitForSingleObject(h, 0)`).
- **ep11 `ep11-signature-scan-in-cpp`: scan for bytes.** Episode 8's signature from our own program: parse
  `"F3 0F 5C C8 ?? ??"` into bytes and a mask, read the module's memory region by region (`VirtualQueryEx`; a read across
  an uncommitted page fails), search, and accept only exactly one result. Proof: the same trainer patches `findme.exe`
  build 1 and build 2 (episode 8's practice program, reused), then AssaultCube's `dec [eax]` by its six bytes.
- **ep12 `ep12-a-trainer-worth-keeping`: structure.** The C++ that makes the trainer safe to leave running: a `Process`
  class owning the handle (RAII), `read<T>`/`write<T>` templates, a `Patch` that remembers the original bytes and puts
  them back in its destructor, `SetConsoleCtrlHandler` so closing the console restores the game, a status line with every
  toggle and its hotkey, and a cheat that switches itself off with a message when its signature is not found.
- **ep13 `ep13-the-same-trainer-in-python`: same calls, another language.** `ctypes` and `kernel32`: `OpenProcess`,
  `ReadProcessMemory`, `WriteProcessMemory`, `c_uint32` for the game's 4-byte pointers. The point of the episode: the
  language changes, the four Windows calls underneath do not. One scene shows the same calls in C# (`DllImport`) without
  building a C# trainer. Python is the practice program (`lab/trainer.py`, standard library only).
- **ep14 `ep14-every-player-in-the-match`: the entity list.** A match with bots, offline. Find the player count (a value
  that changes when a bot is added or removed) and the list of player pointers next to it, read each bot's name, health,
  team and position (Dissect data/structures from episode 7 to name the fields), and print them as a table in the
  trainer; end with a top-down text radar of where every bot stands relative to you. Bots only: nothing in the episode
  is used against or about real players.

## Next arcs (draft, not in the season table yet)

The director adds them to the table, one arc at a time, when the table runs out. Each arc gets briefs like Arc 3's
before its first episode is made.
- **Arc 4, reverse engineering tools (curriculum section 3), about 5 episodes:** x64dbg on our own program and on the
  game (breakpoints, stepping, the call stack); Ghidra (open source) reading episode 3's ammo function without running
  it: strings, cross-references, the decompiler; ReClass.NET rebuilding the player class and exporting it as a C++
  struct for the trainer; RTTI and vtables (only if AssaultCube's binary really has RTTI: check first); the Visual
  Studio debugger on our own trainer.
- **Arc 5 onward:** sections 5 (DLL injection), 6 (hooking, pattern scanning, calling functions), 7 (overlays and
  menus) and 8 (features on practice games), then 9-15, under the extended rule above. Section 11 (anti-cheat and
  anti-debug) and 13 (malware) are "how it works" and analysis episodes on our own programs and purpose-built samples.

## Steps

1. **Script and captures together.** Decide the scenes, then capture exactly what each one needs (see `lab/README.md`).
   Verify every number against the live process (`lab/peek.py`) or the program's real output before it goes on screen.
2. **Practice program** in `videos/epNN-*/lab/`: small, compiles with MSVC
   (`python -c "import subprocess;print(subprocess.run(['cmd','/c',r'D:\AI\cpp-course\probes\win\build.bat','file.cpp'],capture_output=True,text=True).stdout)"`
   run in that folder), output saved next to it as `<name>.out.txt`. `.exe` files are gitignored.
3. **Scaffold:** copy `AGENTS.md`, `CLAUDE.md`, `hyperframes.json`, `package.json`, `meta.json` from `ep02-*` and replace the
   episode name in the last two. Captures go in `assets/shots/` (PNG) and `assets/clips/` (MP4).
4. **`build.py`** with `videos/tools/kit.py`: `Scene(id, narration, body=..., js=...)`. `<<word>>` in js is the moment that word
   is spoken. `python build.py` voices it (Azure, cached) and writes the HyperFrames project and `SCRIPT.md`.
   Do not edit `kit.py` for one episode; put episode-specific helpers in its `build.py`.
5. **Check:** `npm run check` must end with `Check passed` and 0 errors. Then
   `npx --yes hyperframes@0.9.61 snapshot --at <times>` and look at a frame from **every** scene. Fix overflow, overlap
   and anything unreadable.
6. **Render:** `npm run render` (about 7 minutes). Then measure the mp4 (see "Before you call it done").
7. **`YOUTUBE.md`** like episode 1's: title, description (what the episode shows, "IN THIS EPISODE" bullets, practice
   link, tools with links, the one rule, chapters with timestamps taken from `SCRIPT.md`), tags. No `<` or `>` anywhere.
8. **`thumbnail.png`** (1920x1080): same look as `ep01-*/thumbnail.png`. Its text says the half of the idea the title
   does not say.

## Captures

- Everything is in `lab/README.md`: starting the game, Cheat Engine without elevation, the Lua command channel,
  screenshots and recordings by window, and the verified AssaultCube 1.3.0.2 offsets. Add what you verify to that file.
- The screen is shared. Take the lock before any capture session and release it after:
  `python lab/lock.py acquire screen <your-episode>` ... `python lab/lock.py release screen <your-episode>`.
  Close the game and Cheat Engine before you release it.
- **Automated typing must never reach another window** (owner, 2026-12-14: the typing script sometimes typed into
  the owner's Claude Code terminal). SendInput goes to whatever window has focus. Prefer inserting text through Visual
  Studio automation (EnvDTE COM of the devenv PID you started: `TextSelection.Insert` / `TypeText`), which needs no
  keyboard focus. If SendInput is unavoidable, check `GetForegroundWindow()` is your own window (HWND and PID) before
  every small chunk and every Enter / Ctrl / F-key, and stop the take the moment it is not. Never force focus back.
- **The shared code-along tool is `lab/codealong.py`** (from 2026-12-14; generalised from ep12_vs.py):
  `python lab/codealong.py --ep <episode folder> <command> ...`. The episode folder holds `codealong.json` (project
  path, source file, exe, tools folder, raw shots folder, VS hive, Chrome port; defaults derive from the episode
  number) and `lab/steps/steps.py` with `states()` (id, full text, edit log) for every step. Code goes into Visual
  Studio through EnvDTE, console input through WriteConsoleInputW, docs pages through a clean Chrome; SendInput only
  for game and hotkey keys, foreground-checked. Do not write a new per-episode input tool: extend `codealong.py`
  (keep it episode-neutral) and say so in the report. `ep11_vs.py` is retired (keyboard typing); `ep10_vs.py` +
  `ep10_input.py` were made safe and stay for episode 10's `vs_steps.txt` only.
- **`PROGRESS.md` handoff, one per episode** (copy `videos/PROGRESS_TEMPLATE.md`). Work is split into phases (script,
  captures, build+render, review fixes); each phase may be a fresh agent with a short brief, so the producer updates
  PROGRESS.md after every finished step, with exact next commands and every verified number. A fresh agent reads
  PROGRESS.md and EPISODES.md, not the previous transcript.
- Crop every capture to the tool's own window and **look at it** before use. Nothing else on the desktop may appear.
- **The Visual Studio account picture is in every VS recording, whatever the hive** (found in the ep10 v2 review,
  2026-12-15). A `/rootsuffix` hive (GhRec, Gh12, `codealong.py`'s `Gh<NN>`) has its own settings but not its own
  sign-in: the account comes from the per-user keychain that every hive shares (`%LOCALAPPDATA%\.IdentityService`,
  `GitHubV3AccountStore.json`, and `HKCU\Software\Microsoft\VSCommon\ConnectedUser\GitHubUser`), so the GitHub
  account signed in to the owner's own Visual Studio shows as its picture at the top right of the title bar, left of
  the minimize button. Episode 9 v2 had it in its raw takes too and hid it with a mask in its build (`MASK` in
  ep09's build.py); ep10 v2 did not, and was sent back. Signing out inside a recording hive would sign the owner's own
  Visual Studio out as well, so that is the owner's call, never the producer's. Before recording: take one VS still and
  look at the top right. Always: paint it over in the clip prep, on the raw take before any crop or zoom, with the
  title-bar colour `#1B1B1B` (ep10 `prep_clips.py` `AVATAR`/`MASK`: x 1704, y 2, 40 x 38 for a 1920-wide VS window at
  125 %; the picture itself is x 1711-1736, y 7-32, measured by scanning every take), VS stills included. Then scan
  every take for bright pixels in that corner and look at a rendered frame of each VS scene, zoomed ones too. The
  "GHREC" settings-hive badge may stay.
- Bots: starting a bot match from the command line has not worked reliably. If a scene needs the health to drop and you
  cannot get bots, use the ammo counter (firing) as the changing value, and say so.

## Rules learned in review (the reviewer checks these)

- **Never an empty screen under narration.** The kit moves each scene's first element to 0.3 s and its first real visual
  to 1 s, but check the render anyway.
- **Every number on screen is real and from one consistent run.** If two captures show different values (ammo 20, then
  12), the narration says why.
- **A claim about this game is captured or it is cut.** "Before the match the pointer is zero" needs a capture; otherwise
  say it as a general rule ("in many games ...").
- **An example of "this address dies" must be an address that really changed** between captured runs.
- **A bracket formula is evaluated by hand:** one read per bracket pair, against the chain drawn above it.
- **Value ranges match signedness** (a `char` is not "0 to 255" on MSVC).
- **"From the description" means the link exists.** The practice program must be pushed before the episode is queued.
- **Narration matches the picture:** if the tool updates a moment after the game, say so; do not say "at the same moment".
- **The practice task can be checked** with the program as shipped.
- **The description promises only what the video teaches.**
- A code card that shortens the real file says so.
- **An element added in a fix gets an id nothing else in the scene uses** (helpers like `chain()` already take ids such as
  `@p-c2`). The kit now stops the build on duplicate ids. After any fix, look at frames of the scene you touched.
- **Keep text out of the bottom 80 px** (nothing below y = 1000): YouTube's progress bar covers that strip.
- **"The last lines of the function" are the real last lines.** Search the saved disassembly for every `ret`: a function
  can return early.
- **A count on screen ("N functions in all") is counted from the saved output with a script**, never by eye.
- A tag or label never covers text inside a capture.
- **"The same bytes read as another type" is read from the running program**, never computed from a rounded printed value.
- **Say only what the capture shows.** Call a second address "a copy" only after a capture where it held a different value
  and the game was seen to overwrite it.
- **A highlight box is checked on a rendered frame at the moment its word is spoken** (two rows of a register block are
  23 px apart).
- **A recording that counts under narration ("two, four, six") is cut so each number is on screen when it is said**, and
  ends before anything the narration does not mention.
- **No chapter shorter than 10 s** (YouTube then drops all chapters): the title scene is never its own chapter. Round
  chapter times down.
- **A recording shown before the scene it was captured after still carries that scene's numbers** (ep08: a crash run
  that started at "hits 4, health 50" because two hits had been blocked by a script shown later). Say on screen where
  the numbers come from, or record that run fresh.
- **Check the first and last seconds of every recording for other windows** (ep08: a terminal tab bar with a local
  user path covered the console for 4 s). Measure it per frame, not on a 2 fps contact sheet; then start the clip
  later or hold its first clean frame (`ffmpeg ... trim=start_frame=N,setpts=PTS-STARTPTS,tpad=start=N:start_mode=clone`).
- **Check every tag against every capture row and text block in its scene**, not only the capture it labels (ep09: a tag
  hid the fifth row of a console shot, another ran into a text block next to it). Look at a rendered frame.
- **"Last time ..." quotes only what the previous episode taught or said aloud.** A line that only appeared on the
  previous episode's "next time" card is not something the viewer was left with (ep03 opened with "Last time, I left
  you with this line" about an assembly line ep02 showed for its last 5 s, never spoken). Read the previous episode's
  SCRIPT.md before writing the opening, and say it as new: "this is the line we read today".
- **Every "episode N did X" is checked against episode N's own SCRIPT.md**, never against the season table or a brief
  (ep10 credited the freeze to 6, finding `dec [eax]` to 7 and Execute Read to 8: they were 5, 3 and 4).
- **A game recording that runs ahead of the voice is paused, not sped up:** hold one frame at a quiet moment
  (`prep_clips.py` in ep10 takes a `(raw time, seconds)` hold) and check the events on snapshot frames at their words.
- Hex and addresses are spelled for the voice the way episodes 1 and 2 do it ("zero zero eight nine, seven eight six C").
- **"These are the same as episode N's X" is checked item by item against the real table**; a module's regions are the
  header plus its sections, and neighbouring sections with the same protection merge into one region (ep11: five
  regions are not episode 4's five sections).
- **A reason for a difference between two runs is checked on the earlier run's own capture** (its settings and its
  range), not on a line from another scene of that episode; memory written at run time can differ between runs (ep11:
  episode 8's FF 08 scan had Writable in the "does not matter" state; its 53 against our 54 is a read-write match that
  is not in the file, written at run time).
- **The package description ends with its full last line and is 5000 bytes or less in UTF-8** (`len(d.encode('utf-8'))`;
  each emoji is 4 bytes). The packager cuts at 5000 characters mid-sentence (ep12: 5057 bytes, cut at "Start with the
  full "). Measure the `**Description:**` block of YOUTUBE.md and keep a margin.
- **A highlight box on capture text holds the whole row and ends clear of the next character**: give `wmt`/`cmt` the
  row's exact text instead of a hand-counted width, and check it on a rendered frame when the box appears (ep12: a box
  one character short read "saved |F C8").
- **A heading states only what the scene proves**: a general claim must not contradict another scene (ep12: "destructors
  always run" next to ExitProcess skipping them; "leaving a scope runs the destructor" is exact).

- **Code-along docs coverage is a ticked list** (ep09 v2: OpenProcess had no Requirements, Module32FirstW/NextW and
  Process32NextW were never opened, yet the description said "for each one"). List every Windows function the
  finished program calls; tick syntax / return value / Requirements for each. The description says "for each one" only
  if every row is ticked; a short combined Requirements scene is fine for the minor ones.
- **Every type and keyword typed gets its words**, including the small ones: `bool` vs `BOOL`, `void*`, `!`, `0x`,
  `&` for an address, `nullptr` (when first typed, not 40 scenes later). Names in tlhelp32.h: the ANSI function is
  `Process32First` (no `A`), the macro maps it to `...W` when UNICODE is defined: say "ANSI or Unicode".

- **A highlight box sized to exact text gets 4-6 px padding** before it is drawn, or its border covers the first and
  last letter (ep09 v2 docs stills).

- **Look at the top-right corner of every Visual Studio capture for an account avatar** (ep10 v2: the owner's GitHub
  identicon in about 40 scenes). A signed-in account shows its picture in the VS title bar in every hive; mask it in
  the clip prep and check a rendered frame of every VS scene (see Captures).
- **`&&` and `||` get their words in the scene where they are first typed, short-circuit included** (ep10 v2: `if (at != 0
  && read(...))` was typed with no words, and `&&` was explained 28 scenes later). Say "both must be true" / "either
  one", and that the right side is never evaluated once the left decides the answer; that is why `at != 0` comes first.
  A later use says "as before", not a first explanation.
- **Stacked highlight boxes on a syntax block are shown one at a time**: rows are closer together than a box is tall,
  so a second box's border runs over the first (ep10 v2 wpm_params, vpe_syntax). `docpieces(..., single=True)`.
- **A docs excerpt starts at the start of its sentence**, ideally its paragraph, with no sliver of the line above
  (ep10 v2: four crops started mid-sentence, one hid the "Important" heading the voice named). Measure the paragraph's
  text rows on the page image and crop to them.

## Before you call it done

- `Check passed`, 0 errors.
- A frame from every scene looked at.
- No bare-background stretch of 1 s or more in the mp4, no heading-only stretch of 2 s or more.
- Mean volume around -19 dB (`ffmpeg -i x.mp4 -af volumedetect -vn -f null -`).
- `SCRIPT.md`, `YOUTUBE.md` (chapters from the final `SCRIPT.md`), `thumbnail.png`, `lab/` program and output all present.
- Game and Cheat Engine closed, screen lock released.

## Publishing (not the producer's job)

Studio project `game-hacking` (`D:\AI\studio\projects\game-hacking.json`), autopilot kind `gh` (Thursdays 16:00):
`studio.py package game-hacking <ep> --thumbnail <png>`, then `autopilot.py add game-hacking <ep> --kind gh`. The
reviewer agent gives the verdict; a remake is fixed in `build.py`, re-rendered, re-packaged and resubmitted.

Course site (https://strimpel1.github.io/gh-remake/): once an approved episode is uploaded (the queue has its YouTube
link), write `site/_course/notes/epNN.md` (the narration as written notes: same order, no new facts, spoken spellings
turned into notation, ends with `## Recap` and `## Practice`), run `python site/_course/build_site.py` and push. The
page shows the video from its publish time on and a premiere card before it.
