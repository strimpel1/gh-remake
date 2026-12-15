# PROGRESS: ep10-write-it-back

Handoff file: read first, update after every finished step (see PROGRESS_TEMPLATE.md).

## Phase
REMAKE 1 (review 2026-12-15, D:\AI\studio\autopilot\reviews\game-hacking__ep10-write-it-back.md): DONE 2026-12-15 03:05:
fixed, rendered, packaged, pushed (5df5026). No new captures were needed (no screen use, no screen lock taken).
Not done here (director): the "Remake 1" section of the review file and `autopilot.py resubmit game-hacking ep10-write-it-back`.

## Remake 1 (2026-12-15, night)
- Must 1, avatar: the VS account picture (raw x 1711-1736, y 7-32 in every VS take and both VS stills, found by a scan of
  every take at 0.5 fps) is painted over with #1B1B1B in prep_clips.py (AVATAR/MASK, x 1704 y 2 40x38) on the raw take,
  before any crop or zoom, and in the vs_*.png stills. Re-prepped all 22 VS takes; the scan now finds nothing in that
  corner. Cause: every VS hive shares the per-user account keychain (%LOCALAPPDATA%\.IdentityService,
  HKCU\Software\Microsoft\VSCommon\ConnectedUser\GitHubUser); ep09 v2's raw takes have the picture too, ep09's build
  masked it. Noted in EPISODES.md (Captures).
- Must 2, gvals: [[[ac_client.exe+17E0A8]+364]+14]+0.
- Must 3, loop1: new narration explains && (both must be true, the left side first, at == 0 means the read is never
  tried, that is why the check comes first) and a note "&&: both must be true / at is 0: the read is never even tried"
  at "both". The take runs whole (Sleep and the closing brace on screen) at 1.8x from raw 1.0 with an 8.9 s hold after
  the && line (raw 19.1). pressed4 now says "the double and again, as in the loop", note "as in the loop".
  cut()/vs() got an exact speed= option (the derived speed counts holds as raw time and would cut the end).
- Must 4, props2: typing in the Macros search runs at 1.8x, so the list is filtered by ~2.8 s; the box on its first row
  lands at max(<<kernel>>, filter time). Checked on frames 840.1-843.6: box only on the filtered CoreLibraryDependencies row.
- Should: one box at a time (docpieces single=True) in wpm_syntax, wpm_params, gaks_syntax, vpe_syntax, vpe_new, fic,
  gecp_page. Whole paragraphs (dbox "y:<top>-<bottom>", rows measured on the page images) for gaks_lsb, vpe_syntax dwSize,
  vpe_new lpflOldProtect, vpe_remark flush, gecp_imp (Important heading + paragraph). freezeidea starts at raw 1.2 and
  holds the selected test lines 1.0 s and the deleted state 1.2 s. gend holds the quiet frame before the burst 2.8 s.
  walk3 note says "for example" (009358C8 is the player pointer of an earlier game run in lab/README.md, not this episode).
- Length 25:16 (1516.0 s, was 24:56: loop1 +18.4 s, pressed4 +1.6 s). YOUTUBE.md chapters regenerated (19 move by
  19-20 s), description still 4650 bytes before packaging.
- npm run check: 0 errors (same deliberate-still warnings). Frames of every changed scene looked at (snapshots).
- Render: renders/ep10-write-it-back_2026-12-15_02-37-13.mp4, 25:16 (1516.0 s), 1920x1080 30 fps, mean -19.6 dB, max -1.5 dB.
  Corner scan of the render (2 fps, every full-window VS scene, region x 1672-1712 y 36-70): max brightness 27-37, no
  green pixels in all 38 scenes; the same scan flags every VS scene of the old render. props/props2 are zoomed below
  the title bar (looked at). Spot frames of the render: props, props2 (box on the filtered row), loop1, freezeidea.
- register_episode.py (YOUTUBE.md -> project entry) + studio.py package with --thumbnail: packaged mp4 md5 = the render,
  description 4969 bytes, new chapter times, ends on its full last line.
- Old render ep10-write-it-back_2026-12-15_01-36-55.mp4 left in renders/ (not deleted).


## Done (verified)
- narration.py: 98 scenes (static build 24:39), voiced. build.py works in static mode (`GH_STATIC=1 python build.py`),
  `npm run check` passed (0 errors) on the static build. prep_clips.py, make_youtube.py.
- Aligned with ep09 v2 (FINAL): vs_s0.cpp and C:\gh\trainer\trainer.cpp == ep09 lab/reader.cpp (only the trailing
  newline differs). "Last time" (lasttime) quotes ep09 v2 scenes 4, 83-91, 97. Back-references checked against their
  SCRIPT.md: ep05 freeze, ep03/ep07 FF 08 -> 90 90, ep04 .text execute+read, ep07 "one bot fired four rounds, magazine
  stayed at twenty", ep01 little endian, ep09 CloseHandle page + "kernel32.lib has ReadProcessMemory too".
- Docs coverage (2026-12-14), all from live Learn pages rendered headless (lab/ep10_docs_hl.py `pages`; new `text <page>
  <section-id>` mode prints a section; boxes.json now also holds "req:<row>" boxes of the Requirements table):
  | function | shown |
  |---|---|
  | WriteProcessMemory | search, syntax, params, LPVOID/LPCVOID vs RPM, handle rights, return, Requirements |
  | GetAsyncKeyState | syntax, VK codes page, return (MSB), LSB remark, Requirements (User32.lib) |
  | VirtualProtectEx | description, syntax + params (vpe_syntax, vpe_new), constants page, NULL old fails, return, flush remark, Requirements |
  | FlushInstructionCache | syntax, return, remarks, Header + Library |
  | GetExitCodeProcess | syntax, return, rights, STILL_ACTIVE remark + Important, Requirements |
  | OpenProcess new rights | rights page: VM_WRITE, VM_OPERATION (rights), QUERY_LIMITED_INFORMATION (rights2) |
  | CreateToolhelp32Snapshot, Process32FirstW/NextW, Module32FirstW/NextW | Requirements rows (keptreq1) |
  | CloseHandle, GetLastError, FormatMessageW | Requirements rows (keptreq2) |
  | OpenProcess, Sleep, ReadProcessMemory | Requirements rows (keptreq3; RPM onecore.lib + "kernel32.lib has it too", ep09) |
  Frames of keptreq1-3, vpe_syntax/new/remark, fic, gecp_page, rights2 looked at (static snapshot); vpe_new and rights2
  crops tightened to pad=6 afterwards (not re-snapshotted yet).
- Narration fixes: struct `};`, `{ 0x14 }` zero-fill, `t.pointer`, `i++`, `t.offsets[i]`, `%lX`, `now` without `&`,
  `%02X`, BOOL into bool, `patched = !write_code(...)`; notes for them in build.py. LNK2019 taught with both fixes:
  new scene cllib (dev_lib capture: `cl /nologo trainer.cpp user32.lib`), then pragma, then clok. gecp_note split into
  gecp_note (t_closed run) + rights2 (docs) + gecp_right (vs gecpright take, was computed but never shown before).
  tfreeze starts with R (reload) in Target, because t_both left Target's ammo at 99.
- GetExitCodeProcess without PROCESS_QUERY_LIMITED_INFORMATION works on this PC (probe
  D:\AI\cpp-course\probes\gh10\gecp.cpp: ok 1, status 259, then 0 after exit): gecp_note's claim is true.
- vs_steps.txt: new takes args (after loop), build + props (after freezecode), driven by new ep10_vs.py helpers
  props_open / props_select / props_button / props_edit_deps / props_tree (UI Automation patterns, no input).
  Dialog facts seen once (2026-12-14): Property Pages is '#32770' "trainer Property Pages"; its page tree
  (SysTreeView32) and the property grid rows are UIA TreeItems; OK/Cancel/Apply are UIA Buttons.
  props_edit_deps is UNTESTED (the <Edit...> drop-down): rehearse it; fallback = foreground-checked click.
  `ep10_vs.py dump`: final stage == lab/trainer.cpp. Every stage compiles with plain cl; the freezecode stage gives
  the real `LNK2019 ... __imp_GetAsyncKeyState referenced in function "bool __cdecl pressed(int)"`, and links with user32.lib.
- ep10_vs.py park() fixed (win32gui has no SetCursorPos).
- make_youtube.py DESC: Requirements for every Windows function, syntax/params/return for the five new ones; both
  LNK2019 fixes; the "12 default libraries" number removed from the description (the twelve is now shown from
  lab/corelibs.out.txt in scene corelibs).
- lab/target.out.txt re-run (same output, new pid). lab/trainer.out.txt replaced with the real v2 runs (see Build).

## Captures (done 2026-12-15, lab/shots/ep10v2; driver lab/ep10_night.py <first> [last])
- Stills vs_project t_start g_start; takes keep..gecpright; runs t_first g_fresh t_denied t_onlywrite t_both t_freeze
  g_freeze t_plain t_patch g_patch t_closed g_closed; dev_lnk (real LNK2019 __imp_GetAsyncKeyState in pressed(int)),
  dev_lib (links with user32.lib), dev_ok (links after #pragma). props: Additional Dependencies = $(CoreLibraryDependencies);
  Macros list. lab/corelibs.out.txt = msbuild -getProperty:CoreLibraryDependencies (12 libraries) -> new scene corelibs.
- Redone for honesty: g_patch (End missed once) rebuilt at the endkey stage; t_closed on a fresh Target at the gecp
  stage, then gecpright retaken; g_closed with the final build (rights 1038) on a fresh game.
- Tool fixes found at night: conin/_font re-attach the parent console (else Windows Terminal flashes a window for
  ffmpeg/tasklist and takes the foreground); CREATE_NO_WINDOW for tasklist/taskkill/bash; switching away from our conhost
  consoles can be refused (AttachThreadInput error 87): ep10_vs.front falls back to EnvDTE, then one title-bar click
  (only if WindowFromPoint is our VS); gkeys holds Shift for letters while Caps Lock is on (owner's setting, untouched).

## Build (2026-12-15)
- 100 scenes, 24:56 (1496.1 s). Narration numbers checked against every capture: all match. `npm run check`: 0 errors
  (warnings: dead_stretch on deliberate stills, duplicate_media, one text_below_floor = targetprog disassembly texture).
- Frames of every scene looked at (contact sheets s00-s12 + targeted snapshots). Fixed: cast/bitor/pressed3 notes over
  code, wpm_ret cut sentence, vk late VK_END (reserved <<end>> token: use <<End>>), gaks_ret next-sentence fragment,
  props zoom + jump cut so Additional Dependencies, Inherited values and the Macros list are readable, vpe hProcess box
  shows the whole "For more information" sentence, gecp_note shows only the trainer console, gclosed game panel fades
  before the game window vanishes, cold note (bottom left of the HUD is health: now "the number after the gun").
- writecode + f8 takes re-recorded 2026-12-15 01:30 (a stray Windows Terminal window covered VS in the first takes);
  scanned every VS take for a terminal window: none left.
- YOUTUBE.md: 4786 bytes, 26 chapters from SCRIPT.md, no < or >, both LNK2019 fixes in the description.
- thumbnail.png: new, real v2 lines (+C73EF reads FF 08 / the code now reads 90 90) on a g_patch frame.
- lab/trainer.out.txt: the 13 real v2 runs, copied from the recordings. trainer, target and both solutions compile
  with cl /W3 without warnings (scratch build); lab exes rebuilt from the final sources.

- Render: renders/ep10-write-it-back_2026-12-15_01-36-55.mp4, 24:56 (1496.1 s), 1920x1080 30 fps, mean volume
  -19.6 dB (max -1.3 dB). Spot frames of the render checked (cold, props, wc2, gclosed).

## Next steps
- none for the producer: register_episode + studio.py package done; the reviewer takes it from here.

## Open / not verified
- Why End was missed once in the first g_patch take (re-recorded; End worked).

## Needs push
- videos/ep10-write-it-back/* (narration.py, build.py, vs_steps.txt, make_youtube.py, lab/), lab/ep10_vs.py,
  lab/ep10_input.py, lab/ep10_session.py, lab/ep10_docs_hl.py, lab/ep10_keeplock.py, lab/ep10_night.py
