# Episode 9 practice: answers

Try each level first with only the docs open. These are the answer key, not the starting point.

## Level 1: rebuild Target and the reader from an empty project

The answer is the folder above: `target.cpp`, `reader_target.cpp` (the reader for Target) and `reader.cpp` (the
reader for AssaultCube). Your offset of `g_player` will differ from `1E4D0`: use the one your Target prints.

## Level 2: print the game's full path with QueryFullProcessImageNameW

Answer: `fullpath.cpp` (the reader plus 12 lines). What its docs page says, and what we did with it:

| Section of the page | What it says | What we do |
|---|---|---|
| Syntax | `BOOL QueryFullProcessImageNameW([in] HANDLE hProcess, [in] DWORD dwFlags, [out] LPWSTR lpExeName, [in, out] PDWORD lpdwSize)` | a `wchar_t path[MAX_PATH]` buffer, and a `DWORD size = MAX_PATH` passed by address |
| hProcess | "must be created with the PROCESS_QUERY_INFORMATION or PROCESS_QUERY_LIMITED_INFORMATION access right" | `OpenProcess(PROCESS_VM_READ \| PROCESS_QUERY_LIMITED_INFORMATION, ...)`: the limited right is enough, so we ask for that one |
| dwFlags | 0: the Win32 path format | `0` |
| lpdwSize | in: the buffer's size in characters; out: the characters written | `size` starts at `MAX_PATH` |
| Return value | nonzero on success; 0 on failure, then GetLastError | `print_error("QueryFullProcessImageNameW")` |
| Requirements | Header `winbase.h (include Windows.h)`, Library `Kernel32.lib` | nothing new to include or link |

Without `PROCESS_QUERY_LIMITED_INFORMATION` the call fails: `print_error` tells you why (error 5, access is denied).

## Level 3: read the reserve ammo

The reserve ammo is at `player + 0x11C` (found in episode 6, verified in the repo's `lab/README.md`). Inside the loop
of `reader.cpp`, next to the health:

```cpp
int reserve = 0;
if (!read(h, player + 0x11C, &reserve, sizeof(reserve))) break;
```

and print it with `%d`. Check it against the small number next to the magazine in the game's HUD (40 at the start of
an offline match with the default rifle in our capture session).
