# PROGRESS: videos/ep09-your-own-trainer (code-along remake, v2)

Handoff file. Every phase agent reads this FIRST and updates it before it stops (also when a limit cuts it off:
update after each finished step, not only at the end). A fresh agent must be able to continue from this file
alone, without the previous agent's transcript.

## Phase
REMAKE 1 done and resubmitted 2026-12-14 (waiting for the reviewer)

## Remake 1: done so far
- New docs stills, headless Chrome (`docs_headless.py shot`, fresh profile, 1213x634 at 1.5x, left TOC collapsed):
  open_req, mfirst_syntax, mfirst_ret, mfirst_req, mnext_req, pnext_syntax, pnext_req, gmh_req, gle_req, fmt_req
  in `lab/shots/ep09v2/docs/` (+ .json with measured boxes). Page text dumped with `docs_headless.py text`:
  OpenProcess Header = "processthreadsapi.h (include Windows.h on Windows Server 2003, Windows Vista, Windows 7, ...)";
  Module32NextW / Process32NextW second parameter is [out] (Module32FirstW: [in, out]); all Kernel32.lib.
- Verified with a probe (cl, scratchpad fmt.cpp): FormatMessageW system messages for 5, 998, 299 end with CR LF (13 10).
- narration.py: new scenes dmfirst (before rmod2) and dreqs (after rrun3); changed tglobal (nullptr), tvars (&),
  daw (ANSI or Unicode), rlinker ($(CoreLibraryDependencies)), dopen (+ Requirements), rerrfn2 (no \n), rread (bool,
  void*), rplayer (0x, &, !), gchainw (watch what happens), gmods (EXE listed either way). Voice files renumbered
  (cached lines kept), 12 lines voiced new.
- build.py: ccast card (fs 34, shorter comment, cast box = whole expression), dreqs scene, dmfirst docs, dopen open_req,
  daw ANSI / Unicode boxes (hand-measured), clp tiles at 0.5 s, gglued rows at 0.5/0.9 s, recap item 1 by 0.8 s,
  rsystem crop down to "opening them" + "OpenProcess page" tag, side notes.
- Trimmed narration (dreqs, dmfirst, dopen, rplayer, rread, gmods, rerrfn2, tglobal, dgcpid, dgcpid2, vsclear, dexample, gfix, gchain, clp, practice, donecore, rsystem, gname, rwmain, dsleep): build 97 scenes, 1530.7 s (25:31).

- Frames checked (daw, dopen, dmfirst, ccast, dreqs, clp, gglued, recap, rsystem, side headings; cwide marks); Code.mark hpad=12; FormatMessageW heading wraps; npm run check passed 0 errors. Rendering.

- YOUTUBE.md: description sentence matches what is shown (Requirements for every function; syntax/params/return for the main calls), bullets, 29 chapters from the new SCRIPT.md (added 17:39 Requirements). studio/projects/game-hacking.json ep09: yt_description synced, next_block question = 'Which docs page confused you most?' (4633 bytes with next_block).

## Remake 1: render
- FINAL RENDER: renders/ep09-your-own-trainer_2026-12-14_12-20-20.mp4, 25:30.7 (1530.7 s), 1920x1080 30 fps, mean -19.5 dB,
  max -1.4 dB. Frames of the fixed scenes checked on the mp4. Old 10-38-31 render deleted. Owner: 25:31 is fine.
- DONE: commit 1889c7e pushed to origin main; studio.py package (mp4 identical to the render, description 4633 bytes incl. next_block); autopilot.py resubmit -> remake #1, planned 2027-01-14 16:00.

## Done (verified, with the file that proves it)
- All captures recorded and checked (raw VS/console/game recordings + step marks): `D:\AI\gh-remake\lab\shots\ep09v2\*.mp4`, `*.steps.txt`
- 39 Microsoft Learn stills with phrase boxes: `D:\AI\gh-remake\lab\shots\ep09v2\docs\*.png` + `*.json`; real Learn search recording `dsearch.mp4`
- Narration, 95 scenes, voiced 1474.9 s (24.6 min): `narration.py`, `SCRIPT.md`
- Build: `python build.py` -> 95 scenes, total 1474.9 s; clips in `assets/v2/clips/`
- `npm run check` -> Check passed, 0 errors (2026-12-14)
- Frame check: one frame per scene (snapshot contact sheets 1-11) and targeted frames at every highlight word (vsbar, rerr, dpe szExeFile, donecore, terminals, 998, 299) looked at; fixes applied (terminal-pane continuity mask NOTERM in rmod1/rmod1b/rmod2/rmain3, jobs tile font, side-line wrap, donecore crop)
- Lab: `lab/target.cpp`, `lab/reader_target.cpp`, `lab/reader.cpp` (copies of the files typed in VS: C:\gh\target, C:\gh\reader), `lab/modules.cpp`, `lab/build.bat`, `lab/*.out.txt` (transcribed from the recordings), `lab/README.md`, `lab/solutions/fullpath.cpp` + `lab/solutions/README.md`
- `YOUTUBE.md` (description 4069 bytes, no angle brackets, chapters from SCRIPT.md)
- `thumbnail.png` (make_thumb.py; game frame from raw gfixed.mp4 at 10 s, HUD 100 / 20)
- After the VS 18.13 update (10:20): lab/build.bat builds all five exes with cl; MSBuild Rebuild of C:\gh\target and C:\gh\reader (Debug x64) succeeds, no retarget needed (WindowsTargetPlatformVersion 10.0; SDKs 19041, 22621, 26100, 28000 present). solutions\fullpath.exe explorer.exe printed `full path: C:\Windows\explorer.exe`
- Screen lock released; my VS (pid 38120), browser, consoles closed. Owner's windows untouched.

## Next steps, in order (exact commands)
(before remake 1) FINAL RENDER: renders/ep09-your-own-trainer_2026-12-14_10-38-31.mp4 (deleted) (24m 34.9s, 1920x1080 30 fps, mean -19.5 dB, max -1.4 dB, no black stretches, donecore crop fixed and checked). Render 1 deleted. Remaining: the owner's session packages, queues and pushes.
No captures left: all recordings were finished before the VS update; no rehearsal, typing or screen lock needed.
1. Render 1 done (renders/ep09-your-own-trainer_2026-12-14_10-10-41.mp4, 24m 34.9s, mean -19.5 dB, max -1.4 dB; frames checked). One flaw found (donecore crop cut the Header value) -> fixed in build.py, rebuilt, check passed, snapshot OK. Render 2 started ~10:40 (log scratchpad render2.log); when it is done, delete render 1 and re-run the volume check on render 2. Command: `cd D:\AI\gh-remake\videos\ep09-your-own-trainer; npm run render` -> `renders/` (v1 in `renders/v1/` stays). Log: scratchpad render.log.
2. Volume: `ffmpeg -i renders\<new>.mp4 -af volumedetect -vn -f null -` (target mean about -19 dB). Duration with ffprobe (expect ~24:35).
3. DONE: After the VS 18.13 update (setup.exe pids 2044, 28348) has exited: `cd D:\AI\gh-remake\videos\ep09-your-own-trainer\lab; build.bat` -> all five exes must build (target, reader_target, reader, modules, solutions\fullpath). If the SDK is missing (10.0.26100 removed), retarget the C:\gh projects to 10.0.22621 and note it. No typing / screen capture needed.
4. Final report to the coordinator (SubagentHandback). Do NOT package, queue, upload or push.

## Facts verified this session (number -> where it was seen)
- Target: pid 5288, base 7FF68E290000, g_player at +1E4D0, holds 1B92D117400 -> trun recording
- Reader vs System: process id 4, OpenProcess error 5 -> rsystem recording
- Game: pid 25364, base 400000, player 835708, weapon 824328, magazine at 835848, ammo 20..12 -> gfixed/glive recordings
- Mistake: weapon 82432800824328, error 998 -> gmistake recording
- Game closed: error 299 -> gclosed recording
- Modules: 7 (SNAPMODULE only, no SDL2) vs 95 (with SNAPMODULE32), SDL2 at 00000000724B0000 -> gmods recording
- dumpbin: ReadProcessMemory exported by both kernel32.lib and onecore.lib (SDK 10.0.28000.0) -> donecore recording
- QueryFullProcessImageNameW: winbase.h (include Windows.h), Kernel32.lib, PROCESS_QUERY_INFORMATION or PROCESS_QUERY_LIMITED_INFORMATION -> saved Learn page text

## Open problems / not verified yet
- dfirst/dclose Return value sentences are shown as quote cards (taken from the saved Learn page text), not from a screenshot.
- The szExeFile highlight box on the PROCESSENTRY32W still was measured by hand from the image.
- "both libs lead to the same DLL" claim was removed from narration (not verified).

## Files changed that need a push
- lab/ep09_vs.py (focus guard)
- videos/ep09-your-own-trainer/: build.py, narration.py, codealong.py, make_thumb.py, SCRIPT.md, YOUTUBE.md, thumbnail.png, PROGRESS.md, assets/v2/, compositions/index.html (build output)
- videos/ep09-your-own-trainer/lab/: README.md, build.bat, target.cpp, reader_target.cpp, reader.cpp, modules.cpp, *.out.txt, solutions/
