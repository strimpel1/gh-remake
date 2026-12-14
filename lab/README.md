# Capture lab

Real footage for the long YouTube episodes (`videos/ep*`): the practice game and the tools run on this machine and are
captured window by window. Everything here targets our own offline AssaultCube process.

| Script | What it does |
|---|---|
| `run_ac.sh` | Starts AssaultCube 1.3.0.2 windowed (1280x720) with its own home dir in `lab/ac-home` |
| `ackeys.py` | Sends keys or a console command to the game window |
| `peek.py` | Reads health, ammo and position from the game's memory to verify the offsets a lesson uses |
| `ce/start_ce.py <table.CT>` | Opens a table in Cheat Engine without elevation and accepts its Lua prompt |
| `ce/ce.py "<lua>"` | Runs Lua inside that Cheat Engine (the table polls `ce/cmd.lua`): move windows, set the memory viewer address |
| `rec_shoot.py out.mp4 3` | Records game + Cheat Engine side by side while firing, for "the value changes in both" clips |
| `ep05_cap.py run/take "<actions>"` | Drives Cheat Engine's own window with real mouse and keyboard (control positions come from Lua), optionally while recording a screen rectangle |
| `ep05_con.py` | Starts the episode 5 practice program `scanme.exe` in a classic console window with a large font |
| `ep05_peek.py` | Prints this run's player, health, magazine and reserve addresses, to confirm what a scan found |
| `ep05_events.py <recording>` | Prints when named regions of a raw recording change, to place narration against real events |
| `ce/ep05.CT` | An empty table with only the Lua command channel (no process attached) |
| `../videos/tools/capture.py` | `list`, `shot`, `rec`, `place`, `area`: window screenshots and recordings |

Install the game with `winget install RabidViperProductions.AssaultCube`. AssaultCube 1.3.0.2 offsets used so far
(checked with `peek.py`): local player pointer at `ac_client.exe+17E0A8`; health `+EC`, magazine `+140`, reserve `+11C`,
position x/y/z floats at `+28` (what `peek.py` reads) and a second x/y/z at `+4`, the one the movement code writes
(`movss [edx+04],xmm0` with EDX = the player, episode 8), name at `+205`.

Notes:
- Games draw with the GPU, so they are grabbed from the screen: the window is brought to the front first. Always crop a
  recording to the window's own rectangle and look at the result before using it.
- Cheat Engine's manifest asks for elevation; `__COMPAT_LAYER=RunAsInvoker` starts it as the normal user, which is enough
  for a game started by the same user.
- The Windows Calculator ignores synthetic key presses; click its buttons instead.

## Files on disk: hex editor and PE tools (episode 4)

| Script | What it does |
|---|---|
| `win.py "<title>" click x y / dclick x y / keys "..." / shot out.png` | Drives any window by title (chainable); used for ImHex |
| `vc.bat <command>` | Runs a command with the MSVC tools on PATH: `cmd /c labc.bat dumpbin /headers some.exe` |
| `measure.py <mp4>` | Empty-screen runs (4 fps, ink = far from the paper colour and its grid) and mean volume of a render |

ImHex 1.38.1 (`winget install WerWolv.ImHex`, open source, installs unattended to `C:\Program Files\ImHex`):
- First start shows a wizard (Continue, language, "Server Contact": Deny, tutorial: No). After that `imhex.exe <file>` opens the file directly.
- Settings live in `%LOCALAPPDATA%\imhex\config\settings.json` (edit while ImHex is closed). For captures:
  `interface.color` = `Light`, `interface.scaling_factor` = `2.0`, `hex_editor.gray_out_zeros` = `false`,
  `general.auto_load_patterns` = `false`.
- Do not resize it with `capture.py place`: the window rectangle changes but the picture does not follow, and the desktop
  shows through. Use its default size (2460x1240 at scale 2) or click its maximise button.
- It is drawn with the GPU (ImGui): a click needs the mouse to rest on the target first (`win.py` moves, waits, clicks).
- To edit: double-click a byte, type hex digits (the cursor moves on by itself), Esc, Ctrl+S. Changed bytes are red until saved.
- `taskkill /IM imhex-gui.exe` without `/F` does not close it; it restores the open files on the next start.
- Hex pane geometry at scale 2 (pixels from the pane crop at window x=8, y=148): byte column 0 at x=160, pitch 41,
  13 extra before column 8; text column at x=838, 13.7 per character; row 0 at y=58, pitch 32.

Verified with `dumpbin` (MSVC 14.51) on `ac_client.exe` 1.3.0.2, file not modified:
- PE32, machine 14C (x86), 5 sections, image base 00400000, entry point 0042E5F3, size of image 1B9000,
  characteristics 103 = relocations stripped, DLL characteristics 8100 (NX compatible, no Dynamic base).
- Sections (RVA / file offset): `.text` 1000 / 400 Execute Read; `.rdata` 125000 / 123C00 Read Only; `.data` 16B000 / 168E00
  Read Write (virtual size 399CC); `_RDATA` 1A5000; `.rsrc` 1A8000. These are the regions 00401000, 00525000 and 0056B000
  in Cheat Engine's memory map (episode 2). The player pointer `ac_client.exe+17E0A8` is inside `.data`.
- It imports from 13 DLLs: libvorbisfile, OpenAL32, zlib1, OPENGL32, SDL2, SDL2_image, WS2_32 (by ordinal), WINMM, dbghelp,
  KERNEL32, USER32 (only MessageBoxA), ADVAPI32, SHELL32.
- `cheatengine-x86_64.exe` imports `OpenProcess`, `ReadProcessMemory` and `WriteProcessMemory` from kernel32.dll.
- A 64-bit console EXE built with `build.bat` (static CRT): image base 140000000, Dynamic base, imports only KERNEL32.dll
  (74 functions for `savegame.exe`, counted by script from `savegame.imports.txt`, among them CreateFileW, ReadFile, WriteFile, CloseHandle); `e_lfanew` (offset 3C) = F8.

## Code: disassembler and debugger captures (episode 3)

| Script | What it does |
|---|---|
| `ce/lua.py script.lua [seconds]` | Runs a Lua *file* in the lab Cheat Engine (same channel as `ce.py`, longer wait) |
| `ce/ep03_watch.lua`, `ce/ep03_dump.lua` | Logs which instructions write to the magazine / health (a Lua breakpoint callback), then prints them with registers |
| `ce/ep03_findwrites.lua`, `ce/ep03_findaccess.lua` | Opens the real "Find out what writes to / accesses this address" window on this run's magazine / health |
| `ce/ep03_selrow.lua` | Selects the first row of that window so its details pane (code around it + registers) fills in |
| `ce/ep03_dis.lua` | Disassembles `EP03_FROM`..`EP03_TO` to `ce/dis.txt` |
| `ce/ep03_stack.lua` | While stopped at a breakpoint: registers and the top of the stack as text |
| `ce/ep03_verify.lua` | Checks that ESI at the ammo write is the player's current weapon |
| `mvshot.py <top> <selected> <name>` | Points the Memory Viewer disassembler at an address and screenshots it |
| `gshot.py "<title>" <name> [--nofront]` | Screenshot of one window into `lab/shots` |
| `shoot.py <n>` | Clicks in the game n times (each click fires one or two rounds) |
| `rec_region.py out.mp4 x y w h shots [titles]` | Records a screen rectangle while firing; crop each window out of it afterwards |

How it works, learned the hard way:
- A fresh game shows a "game account" menu. One `{ESC}` closes it. A second `{ESC}` opens the main menu, and a click then
  lands on "Multiplayer": look at a screenshot before clicking. `ackeys.py cmd` starts with `{ESC}`, so it opens that menu too.
- The first click after another window had the focus only gives the game the mouse; fire once more (or check `peek.py`).
- `start_ce.py`'s click on the Lua prompt can miss when the game holds the mouse. Posting `BM_CLICK` to the dialog's
  "Yes" button (win32gui) always works.
- Menu items by name (Lua): main form `Setbreakpoint1` = "Find out what writes to this address",
  `Findoutwhataccessesthisaddress1` = "Find out what accesses"; Memory Viewer `miDebugRun`, `miDebugStep`, `miDebugStepOver`.
  Call `debugProcess()` first and use a record with a plain address (not a pointer record) so no dialog asks questions.
- Cheat Engine's default debugger here is the VEH debugger (interface 2). Lua `debug_setBreakpoint(addr)` without a
  function stops the game in the GUI (registers pane and "Return Address" pane appear in the Memory Viewer).
  Single-stepping from the command channel (Lua `co_stepover` or the Step menu items) just resumed the game: to look at
  the next instructions, set a breakpoint on each one and Run between them.
- A stopped game keeps its window on top and cannot be moved: move Cheat Engine's windows instead (Lua `.Left/.Top/.Width`).
- The details pane of the found-opcodes window is `mInfo` (set `.Height`), the list is `FoundCodeList`.

Verified in AssaultCube 1.3.0.2 (32-bit, image base 00400000, code addresses are the same on every run):
- The instruction that takes a round when you fire: `ac_client.exe+C73EF` = `FF 08` = `dec [eax]`, preceded by
  `ac_client.exe+C73EC` = `8B 46 14` = `mov eax,[esi+14]`. At that moment ESI = the current weapon = `[player+364]`,
  EAX = `player+140` (the magazine), EDI = the player. Checked in two runs.
- The reload writes the magazine at `ac_client.exe+C8FE4` = `89 02` = `mov [edx],eax`.
- That function starts at `ac_client.exe+C7200` (`sub esp,24 / push ebx / ... / push esi / mov esi,ecx / ... / push edi`)
  and returns with `ret 0004` (thiscall, one stack argument). The return address seen on its stack was `ac_client.exe+7DFFD`.
- Inside it: a cdecl call at `+C73A7` (4 pushes, one the text "onAttack", then `add esp,10`) and a thiscall at `+C73F9`
  to `ac_client.exe+C9140` (`push ebx` at `+C73E2`, `push eax`, `push ecx`, `mov ecx,esi`; the callee ends with `ret 0C`).
  Stopped at `+C9140`, `[esp]` = `004C73FE`, the address after the call.
- The health is read every frame by `ac_client.exe+5E3EB` = `8B 8B EC000000` = `mov ecx,[ebx+000000EC]` (EBX = the player),
  followed by `cmp ecx,19` / `jng` and `cmp ecx,32` / `jg`; and by `ac_client.exe+61628` = `push [edi+000000EC]`.
  Each was hit 763 times in about 4 seconds (the game ran at about 180 fps). No write to the health was captured (needs damage; `/kill` was not tried to the end).
- MSVC x86 listings are made with `vcvarsamd64_x86.bat` (see `videos/ep03-*/lab/build_both.bat`).

## Verified in episode 5 (Cheat Engine 7.7, driven through its window)

- Main form control names usable from Lua (`getMainForm().<name>`, `clientToScreen(0,0)` gives screen pixels that match
  `capture.rect`): `sbOpenProcess`, `scanvalue`, `scanvalue2` (second box of Value between), `scantype`, `VarType`,
  `btnNewScan` (labelled First Scan, then New Scan), `btnNextScan`, `foundcountlabel`, `Foundlist3`.
- With the window at 888x932 the two first address-list rows are at window y 656 and 680; the Value column is at x 685,
  the Active checkbox at x 21. Double click on a Value opens "Change Value", which appears in the middle of the screen,
  outside Cheat Engine's window.
- Scan type list on a first scan: Exact Value, Bigger than, Smaller than, Value between, Unknown initial value (index 4).
  On a next scan: Exact, Bigger, Smaller, Between, Increased value (4), Increased value by, Decreased value (6),
  Decreased value by, Changed value (8), Unchanged value (9), Ignore value. Value type list: Binary, Byte, 2 Bytes,
  4 Bytes (3), 8 Bytes, Float (5), Double, String, Array of byte, All, Grouped. A combo box opened with a click takes
  Home, Down and Enter.
- Process list: the filter is typed into the list itself and it survives closing the dialog (clear it with Backspace).
  The Processes tab shows `ac_client.exe`; the Applications tab shows window titles. Indexing an empty list from Lua
  opens the Lua Engine error window.
- AssaultCube, one run: Exact Value / 4 Bytes scan for magazine 20 found 2,253; Next Scan 14 left 2; Next Scan 10 left
  the same 2: `player+140` (the magazine the game shows) and one more address outside the player (182C606C in that run).
  Writing 99 to the second one does not change the counter on screen. Written to 99 while the first also held 99, both
  went 99, 97, 95 with the shots, so the game subtracts from the second one too. Under a freeze of the first at 95 the
  second kept counting down on its own (95, 93, 91, 90, 89, 87): it is a second counter the picture does not use, not a
  mirror of the first. What it is has not been identified; do not call it "a copy" (no capture shows the game
  overwriting it with the first one's value).
- One click of `fire` with a 0.05 s press spends two rounds (automatic fire).
- After a restart the old magazine address still showed the frozen value, because the freeze was still ticked when the
  game was closed: untick it before closing. The magazine address changed between two runs (00819370, then 00846288).
- `run_ac.sh` did not start a bot match in these sessions (the game came up in an empty TDM map), and typing `/mode` and
  `/map` through `ackeys.py cmd` walked the menu into "multiplayer" instead: do not use it. No way to make the health
  drop was found; episode 5 uses `scanme.exe` for the value without a number.
- `scanme.exe` (64-bit, `videos/ep05-your-first-memory-scan/lab`): gold 250 as 4 Bytes gives 2 addresses after one
  change (the value and its display copy; the copy snaps back within 0.1 s); health as Float, Unknown initial value
  59,392, Decreased 7, Unchanged 7, Increased 1 (value 92.5); energy 87 as 4 Bytes gives 0 after one change, Float with
  Value between finds it (84.03999..., then 80.73999023; as 4 Bytes the first is 1118311546, read from the running
  program).

## Pointers, pointer scans, tables and hotkeys (episode 6)

| Script | What it does |
|---|---|
| `ep06_cap.py` | Drives *any* Cheat Engine form (not only the main one): `forms`, `comps "<caption or class>"`, `menu`, `lua`, `shot`; as a module `crect(form, control)`, `cclick`, `keys`, `Rec` (records a screen rectangle) |
| `ep06_run.py <stage>` | The whole episode 6 session in stages: `game`, `ce [table.CT]`, `s1 menu writes hex1 pick access hex2 addptr`, restart, `proof psdlg psrun table hotkey hkclip save`, restart, `rescan loaded`, `stop` |
| `ce/ep06.CT` | Empty table with the command channel; `ce/ep06_assaultcube.CT` is the table saved in the episode (pointers + one hotkey) |
| `ce/ep06_watch.lua`, `ce/ep06_dump.lua` | Log which instructions *access* the magazine / health / current-weapon slot (`EP06_WHAT`), then print them |
| `ce/ep06_holders.lua` | Which addresses hold the 4-byte value `EP06_VALUE`, and which of them are static |
| `ce/ep06_vault.lua` | Checks the practice task of episode 6 on `vault.exe` |
| `ptr/` | Pointer scan result files of the episode (`ep06_ammo.PTR`, `ep06_ammo_run3.PTR`) |

How it works, learned the hard way:
- On the primary monitor (125 % scaling) Cheat Engine's main window is 1129x1290 by default and hangs over the edge next to the game.
  `getMainForm()` `.Left=1600 .Top=0 .Width=940 .Height=1000` gives a 942x1064 window beside the 1583 wide game.
  New dialogs open on the second monitor: move each one with `.Left/.Top` before the screenshot.
- Forms by class: `TFoundCodeDialog` (find what writes/accesses; `FoundCodeList`, `mInfo`, `btnExtraInfo`, `btnOK` = Stop, then Close),
  `TFormFoundCodeListExtra` ("Extra info" = More information), `TformAddressChange` (Add/Change address; `cbPointer`, `editDescription`, `btnOk`),
  `TfrmPointerScannerSettings` (`editMaxLevel`, `editStructsize` = maximum offset, `btnOk`), `Tfrmpointerscanner` (`Panel1.Caption` = "Pointer paths:N",
  `lvResults`, menu item `Rescanmemory1`), `TfrmRescanPointer` (`edtAddress`, `Button1` = OK), `THotKeyForm` (`btnCreateHotkey`, `edtHotkey`,
  `cbFreezedirection`, `edtFreezeValue`, `btnApply`, `btnOK`). Main form menu items: `Pointerscanforthisaddress1`, `SetHotkey1`, `Address1`.
- A menu item that opens a modal dialog must be clicked from a timer (`createTimer(400, function() ... .doClick() end)`), or the command
  channel never answers. The channel keeps working while the modal dialog is open.
- In the Add address dialog with Pointer ticked (window 600 wide): base box at y=298 with one offset; each "Add Offset" adds a row and moves
  the base down 30 px. Offset rows are 30 px apart; the bottom row is the one nearest the base.
- The hotkey box records every key while it has the focus (a stray Alt from `capture.front` ends up in it): set the action and the value
  first, then click Clear, click the box and press the key last.
- Cheat Engine polls the keyboard for hotkeys: a synthetic key must be held about 0.4 s (`keybd_event` down, wait, up); `send_keys` is too short.
- The file dialog of the pointer scan drops the first typed character if you type at once: wait about 1.5 s, Ctrl+A, then type the path.
- `debug_setBreakpoint` callbacks and the real "Find out what ..." window both work after `debugProcess()`; restarting the game while the
  debugger was attached gave no error, `openProcess("ac_client.exe")` simply attaches to the new process.

Verified in AssaultCube 1.3.0.2 (three runs in one session: player at 009A62B8, 008D54F8, 00888140):
- Nothing reads or writes the magazine through the player with a `+140` offset. Both readers (`ac_client.exe+C7254` `cmp dword ptr [eax],00`,
  `ac_client.exe+C8E9B` `push [eax]`) and the writer (`dec [eax]` at `+C73EF`) get the address from the weapon: `mov eax,[esi+14]`.
  So the path the code walks is `[[[ac_client.exe+17E0A8]+364]+14]+0`, and `weapon+14` points back into the player at `player+140`.
- A hex scan for the weapon's address finds 8 addresses, none static: one on the stack and `player+354, +360, +364, +368, +36C, +370, +374`.
- `player+364` (current weapon) is read on every frame by 15 instructions, all `mov reg,[reg+00000364]`; the first is
  `ac_client.exe+7DFBF` = `8B 9E 64030000` = `mov ebx,[esi+00000364]` with ESI = the player. (A few more appear when firing or reloading.)
- A hex scan for the player's address finds about 41 addresses (the count varies with the stack); three are static:
  `ac_client.exe+17E0A8`, `+18AC00`, `+195404`. The weapon object holds the player too, at `weapon+8`.
- Pointer scan for the magazine address, max level 5, maximum offset 4095, max 3 offsets per node: 4196 paths in about 2 seconds
  (603 with max level 4 in an earlier run); after one restart and Rescan memory: 392. The first three rows both times are the three static
  addresses above with the single offset 140.
- A plain address from run 1 (009A63F8) read 65537 in run 2 and 11358 in run 3.
- `vault.exe` (episode 6 practice, 64-bit, `/Od`): the coins are written by `mov [rcx+14],eax` with RCX = the player; an 8-byte scan for
  the player finds 3 addresses, one static: `vault.exe+23B80`.

## Changing code: NOP, Auto Assemble scripts, shared code, structures (episode 7)

| Script | What it does |
|---|---|
| `ep07_run_ac.sh` | Starts the game the default way (an empty map, no bots); the command-line bot variants in it did not work |
| `ep07_cmd.py "<cubescript>"` | Types a console command into the game with real scan codes (opens the console with `/`, no ESC) |
| `ep07_key.py "ESC DOWN ENTER t:text w:2" name` | Sends menu keys with scan codes, then screenshots the game |
| `ep07_cap.py lua/forms/comps/menu/shot/game/ce/truth/bytes/restore/stop` | Episode 7 layer over `ep06_cap.py`; `restore` writes the original bytes back at `+C73EF` |
| `ep07_run.py <stage> ...` | The capture session in stages: `setup nop1 nop2 nopclip rest1 rest2 restclip aa1 aa2 v1 assign jmp off toggle dis_open dis_scroll bots chg v1test edit_v2 v2save v2on v2proof` |
| `ep07_practice.py` | Does the whole practice task of episode 7 on `patchme.exe` through Lua and prints the ammo after each step |
| `ce/ep07.CT`, `ce/ep07_assaultcube.CT` | The empty command-channel table; the table saved at the end of the session (ammo pointer + the script, version 2) |

How it works:
- **Bots work** when the commands are typed into the game's own console after it has started: `mode 7`, then `map ac_desert`
  (wait about 6 s), then `addnbot 3 RVSF good` and `addnbot 4 CLA good`. That is a bot team deathmatch in the same process (the
  player address and Cheat Engine's attachment survive). `pywinauto.send_keys` does not reach the game (SDL2 wants scan codes):
  use `keybd_event(vk, MapVirtualKey(vk, 0))` as `ep07_cmd.py` does. `tmp_mode = 8; ...; startbotmap` on the command line
  (`run_ac.sh`) starts an empty map, and adding bots there by hand makes the game answer that the current game mode does not
  support bots: set `mode 7` and load the map first. Bots of skill "good" were firing within seconds.
- The view is turned with relative mouse moves (`mouse_event(MOUSEEVENTF_MOVE, dx, dy)`); the default start looks at a dark wall.
- Memory Viewer menu items by name (Lua): `miReplacewithnops` (asks for a name in a small "Code:" dialog whose OK needs a real
  click or Enter), `AutoInject1` = Tools, Auto Assemble, `Findoutwhataddressesthisinstructionaccesses1`, `miDissectData2`.
  Set `DisassemblerView.TopAddress` first and `SelectedAddress` second, or the selection follows the top line.
- The NOP entry lands in the Advanced Options form (class `TAdvancedOptions`, list `lvCodelist`); `miRestoreWithOriginal.doClick()`
  with the entry selected puts the bytes back.
- Auto Assemble window: class `TfrmAutoInject`, editor `Assemblescreen` (`.Lines.Text` reads and sets the script), template items
  `CheatTablecompliantcodee1` and `Codeinjection1` (its "Code inject template" dialog needs a real click on OK),
  `Assigntocurrentcheattable1`. The main form's `Changescript1` reopens a table row's script; the editor's OK is `btnExecute`.
- "Accessed addresses" window: class `TfrmChangedAddresses`, list `Changedlist` (address, value, count), `Showregisterstates1`
  opens a `TRegisters` window for the selected row, `OKButton` stops. New windows open on the second monitor: move them
  (`.Left/.Top`) below the game before a screenshot, and never over the game.
- Structure dissect: class `TfrmStructures2`; `Column[0].AddressText = '008D6B08'` sets the address (typing into its edit box
  did not), `Definenewstructure1` opens the name dialog (`edtStructName`, `btnOk`), `MainStruct.Element[i].Offset/.Name`,
  `addColumn()` adds a second address, `HeaderControl1.Sections[i].Width` widens the columns. Scroll with Down keys in the tree.
- A Lua breakpoint callback (`debug_setBreakpoint(addr, 1, bptExecute, function() ... debug_continueFromBreakpoint(co_run) return 1 end)`)
  logs registers for every hit without stopping the game.

Verified in AssaultCube 1.3.0.2 (two sessions):
- Bytes at `ac_client.exe+C73EC`: `8B 46 14` mov eax,[esi+14] / `FF 08` dec [eax] / `8D 44 24 1C` lea eax,[esp+1C] / `50` push eax /
  `51` push ecx / `8B CE` mov ecx,esi / `E8 42 1D 00 00` call +C9140 / `5F 5E` pop edi, pop esi.
- "Replace with code that does nothing" on `+C73EF` writes `90 90`; five clicks of fire left the magazine at 20; restoring gives
  `FF 08` back and the count drops again (two rounds per click).
- Cheat Engine's Code injection template on `+C73EF` relocates `dec [eax]` and `lea eax,[esp+1C]` (6 bytes), writes
  `jmp newmem` (E9 + 4 bytes) + one `nop`, `returnhere` = `+C73F5`, and its [DISABLE] is `dealloc(newmem)` + `db FF 08 8D 44 24 1C`.
  The allocation landed at 00A70000, 00A80000, 00E20000, 008A0000 in different enables (the jump's bytes differ each time).
- The same instruction serves every player: with 7 bots, "Find out what addresses this instruction accesses" listed 13
  addresses after about 30 s (one of them the local magazine). A bot uses several weapons, so one bot shows up with several
  addresses (owner+12C, +130, +134, +138, +140, +148 were seen: the magazine array, one slot per weapon).
- At `+C73EF`, EDI = the owner of the gun for bots too (EDI + 205 is that bot's name); for the local player
  EDI = `[ac_client.exe+17E0A8]`. `cmp edi,[ac_client.exe+17E0A8]` assembles to `3B 3D A8 E0 57 00`.
- Script version 1 (the `dec` left out of the relocated code): bots keep their rounds too (logged at the new memory: a bot
  with 4 hits, magazine 20 before and after). Version 2 (`cmp edi,[ac_client.exe+17E0A8]` / `je originalcode` / `dec [eax]`):
  the local magazine stayed at 10 through 5 clicks while 7 bot addresses went through the `dec` and counted down.
  `cmp` changes the flags, but the instructions after the hook (`lea`, `push`, `push`, `mov`, `call`) do not read them.
- In the structure view of the player: +EC = 100 (health, 4 Bytes), +140 = the magazine, +11C = reserve ammo, +0 is a pointer
  (0054D0A4 for the local player, 0054D07C for a bot: different classes), +205 the name.
- `patchme.exe` (64-bit, `videos/ep07-changing-the-code/lab`): the ammo is written by `89 41 08` mov [rcx+08],eax at
  `patchme.exe+1022`, followed by `48 8B 44 24 08`; RCX is the player; the pointer to the local player is at `patchme.exe+25B50`.
  NOP: nobody pays. A script with `cmp rcx,[patchme.exe+25B50]` / `je exit` leaves "you" alone while both bots count down
  (needs `alloc(newmem,2048,"patchme.exe"+1022)` so the 5-byte jump reaches; Cheat Engine's template adds that by itself).

## Your own reader in C++: ToolHelp, OpenProcess, ReadProcessMemory (episode 9)

| Script | What it does |
|---|---|
| `ep09_cap.py con/target/type/keys/ctrlc/shot/game/gkeys/gcmd/stop` | Classic cmd consoles (prompt `lab> `, Consolas, titled, cwd = the episode's lab folder), the practice `target.exe`, typing into them, client-area screenshots, and typing into the game with US scan codes |

Notes on driving this machine:
- The desktop keyboard layout is Hebrew (0x040D): `/` arrives in the game as Q, and letters go to the game as keys.
  `ep09_cap.py gkeys` switches the game window to the US layout (`WM_INPUTLANGCHANGEREQUEST`) and sends US scan codes;
  `|` stands for Enter. Git Bash turns a lone `/` argument into a path: run it with `MSYS_NO_PATHCONV=1`.
- The agent shell starts its children with Ctrl+C disabled and they inherit it: typed `^C` and `GenerateConsoleCtrlEvent`
  are ignored in consoles it starts, so `ep09_cap.py ctrlc` ends the console's child process instead. Lines typed while a
  program runs are queued and run after it ends.
- The agent shell sets `NoDefaultCurrentDirectoryInExePath=1` (cmd then does not find `build.bat` in the current folder);
  `ep09_cap.py` starts consoles without it, like a viewer's cmd.
- Import `ep07_cap` before setting `e.RAW`: importing it points `e.RAW` at `shots/ep07`.
- In the gdigrab recordings of conhost, the client area starts 38 px below the window's top (the title bar).

Verified in AssaultCube 1.3.0.2 (one session, process 32092, not elevated, Medium integrity):
- `reader.exe` (64-bit, MSVC, `videos/ep09-your-own-trainer/lab`) with only `PROCESS_VM_READ` reads the chain:
  `[ac_client.exe+17E0A8]` = 007F6208, `[player+364]` = 007E5140 (the current weapon), `[weapon+14]` = 007F6348 = player+140,
  `[007F6348]` = 20 = the HUD's magazine. While firing, it printed every round (two per click), 0, then 20 after the reload.
- The 4 bytes after the player pointer (`ac_client.exe+17E0AC`) were zero; `player+368` and `+36C`, `+370` held the same weapon
  pointer as `+364` (007E5140), then zeros. Read as 8 bytes: 00000000007F6208 (looks right) and 007E5140007E5140, then
  ReadProcessMemory fails with error 998 ERROR_NOACCESS "Invalid access to memory location." at 7E5140007E5154.
- Closing the game under the reader: ReadProcessMemory fails with error 299 ERROR_PARTIAL_COPY ("Only part of a
  ReadProcessMemory or WriteProcessMemory request was completed.") on the first read, 4 bytes at 57E0A8.
- `modules.exe <pid>` from the 64-bit side: `TH32CS_SNAPMODULE` alone lists 7 modules of the game (the first two: ac_client.exe at 400000 and the 64-bit ntdll.dll;
  no SDL2.dll); with `| TH32CS_SNAPMODULE32` it lists 95 (96 in an earlier run), SDL2.dll at 713E0000.
- `reader.exe AssaultCube.exe` finds nothing: the window title is AssaultCube, the file name is ac_client.exe.
- `target.exe` (64-bit, built by `build.bat`): `g_player` at `target.exe+25B80`; its image base stays the same across runs of
  one build (7FF711E90000 in the capture run) and changed after a rebuild (7FF61C5C0000).

## Writing from your own C++ program: WriteProcessMemory, VirtualProtectEx, hotkeys (episode 10)

| Script | What it does |
|---|---|
| `ep10_cap.py con/target/type/keys/shot/game/gkeys/gcmd` | Episode 9's consoles and game start, pointed at `videos/ep10-write-it-back/lab` and `shots/ep10` |
| `ep10_cap.py hot F7` / `fire 2.5` / `truth` / `stop` | A hotkey held 0.3 s (End as an extended key), the left mouse button held in the game, the real chain read with ep07's reader (plus weapon and weapon+14), and stop (also ends the trainer builds) |
| `ep10_cap.py rec name x y w h "<steps>"` | Records a screen rectangle while running steps (`w:`, `hot:`, `fire:`, `gk:`, `keys:<console>:<keys>`, `front:`, `gcmd:`, `mark:`) and writes `<name>.steps.txt` with the time of every step |

Notes on driving this machine:
- Send hotkeys with the game (or `target.exe`) in front, never the trainer's console: in a cmd console F7 opens cmd's
  command-history popup, which then covers the recording.
- `front()` taps Alt, which releases AssaultCube's mouse grab; the next click only grabs the mouse again and does not fire.
  Bring the game to the front and prime it with `fire 0.05` before a recording, then record without focus changes
  (`fire` skips `front()` when the game is already in front).
- Rebuild before a session (`build.bat`): a trainer.exe older than trainer.cpp ran in the first attempt.
- `quit` typed in the game's own console (`gcmd quit`) closes the game cleanly.

Verified on this PC (Windows 11 Pro 10.0.26300, not elevated), 64-bit trainer against our 64-bit target.exe and the 32-bit game:
- `OpenProcess` rights, one probe each: `PROCESS_VM_READ` only, or `VM_READ | VM_WRITE`: `WriteProcessMemory` fails with
  error 5 (access denied), even on a data address. `VM_READ | VM_OPERATION`: `VirtualProtectEx` works, `WriteProcessMemory`
  fails with error 5. With `VM_READ | VM_WRITE | VM_OPERATION` both work. `trainer_forgot.exe` (no `VM_OPERATION`) in the
  game: `VirtualProtectEx failed: error 5`, the code untouched (`FF 08` read back), and `WriteProcessMemory failed: error 5`
  on the magazine on every pass of the freeze loop.
- `WriteProcessMemory` with all three rights changed the Execute Read (0x20) code page WITHOUT `VirtualProtectEx`
  (`trainer_noprotect.exe`: FF C8 became 90 90 in target.exe), and the page's protection was still 0x20 afterwards.
  Microsoft's documentation of `WriteProcessMemory` does not promise this ("The entire area to be written to must be
  accessible, and if it is not accessible, the function fails"), so `trainer.exe` calls `VirtualProtectEx` itself
  (old protection 20, asks for 40 PAGE_EXECUTE_READWRITE, puts 20 back).
- `FlushInstructionCache` succeeded even with a `PROCESS_VM_READ`-only handle, so the episode claims no right for it.
- `WaitForSingleObject(h, 0)` without `SYNCHRONIZE`: `WAIT_FAILED`, error 5. With it: 0x102 (`WAIT_TIMEOUT`) while the
  process runs, `WAIT_OBJECT_0` once it has ended.
- AssaultCube's default binds (`config/resetbinds.cfg`) leave F7, F8 and END unbound while playing (they are only used in
  edit mode), so the trainer's hotkeys do nothing in the game itself. 1 = primary weapon, 2 = pistol, R = reload.
- Game run (process 31228, base 400000): `[ac_client.exe+17E0A8]` = 009358C8, `[player+364]` = 00924770 (rifle) or
  00924860 (pistol), `[weapon+14]` = 00935A08 = player+140 (rifle, magazine 20) or 009359F4 = player+12C (pistol, 10).
- Bytes at `ac_client.exe+C73EC` before any write: `8B 46 14 FF 08 8D 44 24 1C 50 51 8B CE E8 42 1D 00 00 5F 5E`
  (mov eax,[esi+14]; dec [eax] at +C73EF; lea eax,[esp+1C]).
- Freeze in the game: the HUD flickered between 19 and 20 while the trigger was held (the loop writes every 100 ms); the
  trainer printed one `19 -> wrote 20` line per round. On `target.exe` (redraws every 100 ms) the screen never showed 29.
- Patch: `FF 08` to `90 90` at +C73EF, the magazine stayed at 20 while firing; End put `FF 08` back, then firing took it
  from 20 to 13.
- The SHA-256 of `bin_win32/ac_client.exe` was the same before and after the session
  (5b588e6ff7710fa0170553506a50bfa14750ccb438a154e4ea0e0b1ba621cefb): only the running process's memory changed.
- `target.exe` (episode 10's, built by `build.bat`): `fire()` is at `target.exe+1000` (`__declspec(noinline)`), its
  `dec eax` (FF C8) at `+100D`; `g_player` at `+25B80` as in episode 9. Capture run: process 40380, base 7FF74F140000.

## A signature scan from your own C++ program: VirtualQueryEx, region by region (episode 11)

| Script | What it does |
|---|---|
| `ep11_cap.py con/type/keys/shot/hot/game/gkeys/gcmd/fire/truth/stop` | Episode 10's tools, pointed at `videos/ep11-signature-scan-in-cpp/lab` and `shots/ep11` (`stop` also ends findme.exe and trainer_chunks.exe) |
| `ep11_cap.py findme 1 x y` | Episode 8's findme.exe (build 1 or 2, built by episode 11's `build.bat`) in its own classic console, Consolas like the trainer's |
| `ep11_cap.py rec name x y w h "<steps>"` | Episode 10's recorder; the steps file gives the time of every key (`keys:findme:h` for findme's own H key) |

Notes on driving this machine:
- `build.bat` cannot be started by name from Git Bash here (NoDefaultCurrentDirectoryInExePath is set): use
  `cmd //c ".\build.bat"`. A harmless "vswhere.exe is not recognized" line appears when run from bash.
- Before recording in the game: start the trainer first, reload (`gkeys r`), then `fire 0.05` to make the game grab the
  mouse, and check the cursor is hidden. In the first attempt the game had not grabbed the mouse and the recording shows
  no shot fired.
- Console stills are cropped from the client area at x 902 (not 901: one grey pixel column of the frame showed).

Verified on this PC (Windows 11 Pro 10.0.26300, not elevated), 64-bit trainer:
- `VirtualQueryEx` with a handle opened with only one of `PROCESS_VM_READ`, `PROCESS_VM_WRITE`, `PROCESS_VM_OPERATION` or
  `SYNCHRONIZE`, or with `VM_READ | VM_WRITE | SYNCHRONIZE`: fails, error 5. With `PROCESS_QUERY_LIMITED_INFORMATION` or
  `PROCESS_QUERY_INFORMATION`: works. With episode 10's four rights together (`VM_READ | VM_WRITE | VM_OPERATION |
  SYNCHRONIZE`) it also worked. Microsoft's page for `VirtualQueryEx` says "The handle must have been opened with the
  PROCESS_QUERY_INFORMATION access right", so `trainer.exe` adds it (the documented way, as in episode 10).
- findme.exe's image is five committed MEM_IMAGE regions (`+0 1000` read only, `+1000 18000` execute read, `+19000 C000`
  read only, `+25000 2000` read write, `+27000 4000` read only; 2B000 bytes in all, both builds). In a probe run (base
  7FF62C2D0000) the region right after the image was MEM_FREE.
- `ReadProcessMemory` of exactly the module: works. The module plus one page: fails with error 299
  (ERROR_PARTIAL_COPY) but the module's bytes were copied. A 0x20-byte read that starts 0x10 before the end: 0x10 bytes
  copied, error 299. `trainer_chunks.exe` (64 KB pieces, `/DREAD_IN_CHUNKS`): pieces 1 and 2 read, piece 3
  (+20000..+30000) fails with 299. Microsoft's `ReadProcessMemory` page: "The function fails if the requested read
  operation crosses into an area of the process that is inaccessible."
- AssaultCube 1.3.0.2 (process 27136, base 400000): `ac_client.exe` is 1B9000 bytes in five regions (`+0 1000` read only,
  `+1000 124000` execute read, `+125000 46000` read only, `+16B000 3A000` read write, `+1A5000 14000` read only), the same
  addresses as the section table in episode 4 (401000, 525000, 56B000).
- `FF 08` alone: 54 results in the module (44 in the code region, 1 in the read-write region, 9 in the last read-only
  region). Episode 8's Cheat Engine scan reported 53 (range 400000-5B9000, Writable in the "does not matter"
  state). The file `ac_client.exe` holds `FF 08` 44 times in `.text`, 9 times in `.rsrc` and 0 times in `.data`, so the
  one in the read-write region is not in the file: it was written there at run time. `FF 08 8D 44 24 1C`: exactly one, `+C73EF`, in the code region.
- Bytes at `ac_client.exe+C73EC`, before and after the session: `8B 46 14 FF 08 8D 44 24 1C 50 51 8B CE E8 42 1D 00 00
  5F 5E` (mov eax,[esi+14]; dec [eax]; lea eax,[esp+1C]; push eax).
- Patch in the game: F8 wrote `90 90` at +C73EF and the magazine stayed at 20 while the trigger was held; End put `FF 08`
  back and the next burst took the magazine from 20 to 10 (seen in the recording, sampled every 0.5 s: 20, 17, 13, 10).
- findme.exe, both builds, with the same trainer.exe: build 1 patched at +102A, build 2 at +108A; while patched, H left
  health at 100.00 (hits taken still counted up); after End the next H cost 25 (75.00).
- `"F3 0F 5C C8 ?? ??"` on build 1: 2 results, +102A (hit) and +107A (sprint); the trainer patches nothing.

### Episode 11 v2: the code-along (Visual Studio, line by line)

| Script | What it does |
|---|---|
| `ep11_vs.py vs / settings / vsplace / reset n / step id [rec] / build / vsshot` | Visual Studio Community 2026 with its own settings hive (`/rootsuffix Gh11`, project `C:\gh\ep11\trainer`); `step` types one step of `videos/ep11-*/lab/steps/steps.py` with SendInput (Unicode, so the desktop's keyboard layout does not matter), arrow keys between edits, then checks the saved file against the step's expected text |
| `ep11_vs.py con / run / conshot` | Consoles in the project's `x64\Debug` folder; `conshot` saves the still and the console's text and size (`<name>.txt`, `<name>.json`), so build.py finds rings by text |
| `ep11_vs.py findme 1 x y` | findme.exe from `C:\gh\ep11\findme\build1` (copies of this lab's build1/build2: no long path in a typed command) |
| `ep11_takes.py speeds / take <scene> [build secs] / builds / runs / fm / game / gplay / gstop` | The capture session in order: typing speed per take from the voiced narration, one recorded take per scene, console stills, findme + trainer recordings, the game take |
| `ep11_docs.py headless [names]` | The docs stills: Chrome off screen (fresh profile, 1280x720 CSS px at 1.5x = 1920x1080), scrolled to each target, screenshot, and each highlighted phrase's rectangles as the browser measured them (`d_*.rects.json`). No screen lock needed |

Notes on driving this machine:
- The Gh11 hive is separate from the owner's Visual Studio settings: auto brace completion, auto indent, completion
  lists while typing and format-on-type are off only there (`ep11_vs.py settings`, Visual Studio closed).
- Another producer's Visual Studio may be open (hive GhRec): never close Visual Studio by image name.
- A trainer run that waits for F8 / End cannot be piped (stdout is buffered): for text output use a scan-only run (a
  second word on the command line), which exits.

Verified on this PC, 2026-12-13/14 (episode 10 v2's trainer.cpp as the starting file, `lab/steps/start.cpp`):
- Every step state of `steps.py` builds with the Visual Studio project (MSBuild Debug|x64) except state 12 (parser typed,
  `<string>`/`<vector>` not yet included): first error `C2039: 'wstring': is not a member of 'std'`
  (`lab/steps/build_error.out.txt`). `lab/trainer.cpp` (= `steps/final.cpp`) builds with `cl /W4` without a warning.
- With episode 10's rights plus `PROCESS_QUERY_INFORMATION` the handle's rights print as 1438 (1038 before).
- findme build 1: size 2B000, five regions (2, 20, 2, 4, 2, all MEM_COMMIT); module + one page: error 299, got 2B000;
  `VirtualQueryEx` right after the module: state 10000 (MEM_FREE). Short signature: +102A and +107A (build 2: +108A,
  +10DA); full signature: exactly one, +102A (build 2: +108A). `lab/trainer.out.txt`.
- `solutions/scan_all.exe` (GetSystemInfo: 10000 to 7FFFFFFEFFFF): the short signature 2 times in the whole process,
  both inside findme.exe (61 readable regions). `lab/solutions/scan_all.out.txt`.
- The four wildcard bytes of episode 8's signature in the files: build 1 `2F 4B 02 00`, build 2 `CF 4A 02 00`.

## A trainer you can leave running: console handler, Ctrl+C, the window's X (episode 12)

| Script | What it does |
|---|---|
| `ep12_cap.py con/type/keys/shot/hot/game/gkeys/gcmd/fire/truth` | Episode 10's tools, pointed at `videos/ep12-a-trainer-worth-keeping/lab` and `shots/ep12` (F6 added to `hot`) |
| `ep12_cap.py conc name cols lines x y` | A console like `con`, but with Ctrl+C processed normally (see below); closes an older console of the same name first |
| `ep12_cap.py target x y` | target.exe in its own console, found by its exact title "Target" |
| `ep12_cap.py closex name` | Brings the console to the front, glides the mouse to its X and clicks it |
| `ep12_cap.py ctrlkey name c` | Ctrl+C typed into a console (real key presses) |
| `ep12_cap.py stop` | Ends trainer.exe, trainer_ep10.exe, peek.exe and the consoles it started. Never Cheat Engine |
| `ep12_cap.py rec name x y w h "<steps>"` | Episode 10's recorder plus `x:<console>` (the X), `t:<console>:<text, ~ for space>`, `front:<win>`, `gr` (R to the game) |

Notes on driving this machine:
- This shell starts its children with Ctrl+C ignored, and that attribute is inherited ("This attribute is inherited
  by child processes", Microsoft's `SetConsoleCtrlHandler` page). A console started from it ignored Ctrl+C until
  `conc` called `SetConsoleCtrlHandler(NULL, FALSE)` before starting it.
- The game keeps the mouse while it has it: a click meant for a console's X landed in the game in the first take (the
  patch stayed until End). `closex` fronts the console first. Before firing in a recording, prime the grab (`front:game
  fire:0.05 ... fire:0.3 gr`) and check the HUD: in one take the first bursts fired nothing.
- After the X the raw recording shows the desktop (wallpaper, icons) where the console was: cut each console clip at
  the frame its window disappeared (`prep_clips.py`, `CLOSE_RAW`).
- An older console at the same place showed through after a close and looked like a window that did not close: `conc`
  closes the old console of the same name first.
- `lab/lock.py` takes over a lock older than 45 minutes, and its takeover (like `ep07_cap.stop()`) ends
  `cheatengine-x86_64.exe` by image name: refresh a long session's lock (acquire again as the same owner) and never call
  `ep07_cap.stop()` while someone else's Cheat Engine is open.

Verified on this PC (Windows 11 Pro 10.0.26300, not elevated), 64-bit trainer, target.exe loaded at 7FF7545C0000:
- Episode 10's trainer (`trainer_ep10.exe`, unchanged) closed with the X after F8: its window and process were gone at
  once, and target.exe+100D still read `90 90` (target's own line and `peek.exe target.exe 100D 2`). The next
  `trainer.exe target.exe` on that process: "F8 NOP: signature found 0 times, not 1"; F8 stayed off, F6 held health at
  100 through two H, and after End the next H cost 10.
- `trainer.exe` closed with the X while F8 was on: window and process gone about 0.4 s after the click (timed in a probe
  run); trainer.log: "the window is closing / +100D: original bytes back, reads FF C8 / handle closed. Bye.";
  `peek.exe` read `FF C8`, and F took ammo 30, 29, 28, 27 again. Ctrl+C: the same three lines in the console. Q in
  target.exe first: "target.exe has closed / +100D: the process has ended, nothing to put back".
- After a close the trainer prints nothing and writes trainer.log (`SetConsoleCtrlHandler` page: console functions "may
  not work reliably" during the close), and `wmain` sleeps instead of returning, so Windows ends the process once the
  handler returns TRUE (`HandlerRoutine` page; `CTRL_CLOSE_EVENT` time-out 5000 ms).
- AssaultCube 1.3.0.2 (process 22800, base 400000): "F7 ammo: freeze [[[ac_client.exe+17E0A8]+364]+14]", "F8 NOP: found at
  +C73EF, saved FF 08". F7 on: the HUD showed 19 and 20 in turn while firing. F8 on: 20 held, muzzle flash seen. The
  X: "+C73EF: original bytes back, reads FF 08"; `peek.exe ac_client.exe C73EF 6` read `FF 08 8D 44 24 1C`; the next
  burst took the magazine from 20 to 4. Bytes at `ac_client.exe+C73EC` at the end of the session: `8B 46 14 FF 08 8D 44
  24 1C 50 51 8B CE E8 42 1D 00 00 5F 5E`.
- target.exe holds F8's signature `FF C8 48 8B 4C 24 08 89 41 14` once; with its last byte changed to 15 it occurs 0
  times (counted in target.exe's file), so the practice task's changed signature is not found.
