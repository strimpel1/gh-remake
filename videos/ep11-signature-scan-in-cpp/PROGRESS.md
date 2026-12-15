# PROGRESS: ep11-signature-scan-in-cpp

Handoff file: read first, update after every finished step (see PROGRESS_TEMPLATE.md).

## Phase
night 1 done (captures 03:15-03:47, screen closed and lock released 03:48). Everything is built and checked except
the three recordings that need our window in the foreground (see Blocked). Not rendered, not registered, not packaged.

## Done (verified)
- lab/steps/start.cpp == ep10 v2's lab/trainer.cpp (as of 2026-12-14). lab/steps/steps.py: 31 takes; last state ==
  lab/steps/final.cpp == lab/trainer.cpp; every state builds (MSBuild Debug|x64) except state 12 (stoulcheck), the
  intended real error `C2039: 'wstring': is not a member of 'std'` (lab/steps/build_error.out.txt). trainer.cpp: cl /W4 clean.
- Real runs vs hidden findme: build 1 size 2B000 in 5 regions (protect 2/20/2/4/2, all MEM_COMMIT); module+1 page ->
  error 299, got 2B000; state after module 10000 (MEM_FREE); rights 1438. Short signature: b1 +102A/+107A, b2 +108A/+10DA;
  full: exactly one, b1 +102A, b2 +108A. Mistakes: "not a byte: 0G", "ZZ", "0F5C". (lab/trainer.out.txt,
  lab/solutions/scan_all.out.txt). Level-2 solution lab/solutions/scan_all.cpp (GetSystemInfo).
- narration.py: 81 scenes voiced (~20.1 min voice, ~21 min). build.py: all 81 scenes laid out, `--dry` passes.
- Docs stills (headless Chrome, fresh profile): lab/shots/ep11v2/d_*.png with phrase rects (22 stills).
- YOUTUBE.md 4110 bytes (chapter times from voice: recheck after build). make_thumb.py ready. lab/README.md "Episode 11 v2".
- codealong.json written (defaults: C:\gh\ep11\trainer, hive Gh11, port 9311, raw ep11v2).

## Night 1 captures (2026-12-15, lab/shots/ep11v2, lock "ep11")
- Tool: lab/ep11_takes.py ported to lab/codealong.py (EnvDTE typing/builds/scroll, console input buffers). codealong.py got
  episode-neutral helpers: app() (any console program; target() uses it), con_rows()/conshot text (.txt/.json),
  step(cps, build_secs), scroll/goto/zoom (VS commands), _reattach() after FreeConsole, show()/unshow()/uncovered(),
  endrun(), generic stop(). codealong.json hive = GhRec (configured, 150 %, first run of Gh11 not needed).
- The owner's ChatGPT window was the foreground window all night and the foreground lock never expires
  (ForegroundLockTimeout 2147483647, last-input idle always 0 s: some device keeps sending input), so a plain
  SetForegroundWindow from us is refused. Not forced. show() lifts our window topmost with SWP_NOACTIVATE instead
  (focus stays with the owner's window, nothing typed anywhere); takes stop if the foreground window changes.
- VS update toast "18.13.1 will be applied on close": Postponed (UI Automation Invoke), the owner's install untouched.
- Done: c_open (Edit.ScrollLineDown x150), all 31 c_<step> takes (each checked == steps.py state), b_err (build fails,
  then the Output pane with its first line selected: C2039 'wstring'; the Error List sorts C4430 first, so the Output
  is shown), stills r0_1/2, r1_1, r1b_3, r2_1, rr_1, rq_1, rg_1, rs_1, rf_1, fa_1/2 (14-line console), g2_1, g6_1,
  v_noaddr. Runs that wait for F8/End were ended by pid (endrun), so the stills are the _1 ones (build.py: _2 -> _1).
- Game numbers re-confirmed 2026-12-15 (game's default start, empty map): FF 08 = 53 results (44 in +1000, 0 in the
  read-write region +16B000, 9 in +1A5000); module 1B9000 bytes, 5 regions; six bytes -> exactly one at +C73EF.
  The 54th (read-write, written at run time) did not appear in this run: narration gtwo/gwhy must say 53.
- findme runs: rights 1038 (states sizecode/readcode), 1438 from querycode on; findme pid 15524, base 7FF6F18D0000.

## After night 1 (non-screen work, 2026-12-15)
- build.py: VS_CROP (0, 85, 1920, 925) (file tab to Output pane). Avatar mask AVATAR (1704, 2, 40, 38) #1B1B1B painted
  in raw() on every c_*/b_*/v_* take and still before anything else. Proof: `python lab/ep11_avatar.py raw` -> 35 of 35
  raw VS takes/stills have the picture (231 coloured px at x 1712-1735, y 13-31); `... assets` -> 0 of 90 masked copies.
- Stills r2_2/rr_2/rq_2/rg_2/rf_2 -> _1. builderr: Output pane, ring on the selected C2039 line, card moved to y 300.
  gtwo marks: 44 / 9 / "53 results" (read-write mark gone). gwhy card and narration rewritten for 53 = ep08's 53.
  queryrun: console cut to its last two rows, State table full width (was unreadable).
- Docs: crop starts at the paragraph holding the first box (para_crop), ends on a blank row; boxes on one still are shown
  one at a time (the previous one blurs out when the next lands).
- Narration: `||` explained where first typed (stoulcheck: either one, right side never evaluated); `&&` "as in episode
  ten" in readable (ep10 explained it first); builderr names the Output window. Re-voiced: 81 scenes, 21:53.
- make_youtube.py (new): YOUTUBE.md from SCRIPT.md times, 25 chapters, description 4299 bytes (cap 4650), ends
  "Created with AI assistance."; chapter times do not change when the blocked recordings arrive (scenes fit the voice).
- `python build.py --pending` builds with grey stand-ins for fb1/fb2/gplay (frame checks only; the assets/clips
  stand-ins are replaced automatically once the real recordings exist; a build without --pending stops on them).
  `npm run check`: 0 errors (25 warnings: dead_stretch/line_unread, same kind as ep10). Frames of all 81 scenes looked
  at: correct except the 7 stand-in scenes.

## Docs coverage
| Name | New in ep11? | Docs beat | Requirements / header shown |
|---|---|---|---|
| VirtualQueryEx | yes | vqsyntax (search, syntax), vqparams, vqreturn, vqremarks | vqreq: memoryapi.h (Windows.h), onecore.lib, Kernel32.dll |
| MEMORY_BASIC_INFORMATION | yes | mbidoc (struct, members, State table in queryrun) | not shown (a struct, no library; its header winnt.h comes with Windows.h) |
| Memory protection constants | yes | protdoc (READONLY, EXECUTE_READ, READWRITE, NOACCESS, GUARD) | constants page (no function) |
| ReadProcessMemory | ep09 | rpmdoc (return value: fails on inaccessible area; [out] lpNumberOfBytesRead) | read in ep09 |
| MODULEENTRY32W | ep09 | modentry (struct, modBaseSize) | read in ep09 |
| std::stoul | yes | stouldoc (header string, params, base), stoulexc (exceptions) | header string |
| std::basic_string / std::wstring | yes (as a parameter type) | strdoc (header string, wstring typedef) | header string |
| std::vector | yes | vecdoc (header vector, contiguous) | header vector |
| uint8_t | yes | uint8 scene (narrated: cstdint, already included) | cstdint |
| OpenProcess, CloseHandle, Toolhelp32, VirtualProtectEx, WriteProcessMemory, FlushInstructionCache, GetAsyncKeyState, GetExitCodeProcess | ep09/ep10 | kept code, not re-read | ep09/ep10 |

## Blocked (needs the owner)
- fb1, fb2 (findme + trainer, F8/End) and gplay (game: F8, fire, End) need real keys/mouse in OUR foreground window.
  Windows refuses us the foreground while the owner's window holds it (ForegroundLockTimeout 2147483647, last-input
  idle always 0 s); the rules forbid forcing focus. Needed: one of our windows in front (the owner leaves the desktop
  on a window of ours before 00:00, or OKs a one-off activation click). Scenes waiting: cold, fb1, fb1e, fb2, fb2e,
  gpatch, gend. The thumbnail (make_thumb.py) needs a gplay frame too.

## Next steps
1. With the owner's answer, a night session under the lock: `python lab/ep11_takes.py` phases findme (fb1, fb2) and
   game (gplay); check each recording (F8/End lines in the console, the magazine staying at 20 in the game).
2. `python build.py` (no --pending), `python build.py --dry`, `npm run check`, `npm run render`; frames of every
   scene; `python lab/ep11_avatar.py render renders/<mp4> <t0> <t1>` over VS scenes (expect 0).
3. `python make_youtube.py` (times unchanged), `python make_thumb.py`, look at the thumbnail.
4. Commit + push, `python lab/register_episode.py ep11-signature-scan-in-cpp`, `studio.py package` with --thumbnail.
   Do not queue (the director does).

## Needs push
- videos/ep11-signature-scan-in-cpp: build.py, narration.py, YOUTUBE.md, make_thumb.py, codealong.json, assets/voice/*,
  lab/ (trainer.cpp, trainer.out.txt, steps/, solutions/); lab/ep11_takes.py, lab/ep11_docs.py, lab/README.md,
  lab/shots/ep11v2/d_*
