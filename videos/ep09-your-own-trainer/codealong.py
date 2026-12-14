"""The code-along of episode 9: exactly what is typed in Visual Studio, chunk by chunk, in the order it is typed.

Shared by the capture driver (lab/ep09_vs.py types these chunks into the editor while recording) and by build.py
(highlights and code cards). Every chunk is plain text with real spaces; the editor's automatic indenting, brace
completion and formatting were switched off for the recording, so what is typed is exactly what is in the file.

An action is one of:
    ("type", chunk_id, at)      type CHUNKS[chunk_id]; at = ("end",) or ("after", "<text of an existing line>")
    ("line", "<old line>", "<new line>")   select that whole line and type the new one over it
The files after each job are checked against lab/target.cpp, lab/reader_target.cpp and lab/reader.cpp.
"""

T = {}      # target.cpp chunks
R = {}      # reader.cpp chunks

T["inc"] = """#include <cstdio>
#include <cstdint>
#include <conio.h>
#include <Windows.h>
"""
T["struct"] = """
struct Player {
    char name[16];   // +0
    int health;      // +10
    int ammo;        // +14
    int coins;       // +18
};
"""
T["global"] = """
Player* g_player = nullptr;   // a global: it lives inside target.exe
"""
T["main"] = """
int main()
{
    g_player = new Player{ "hero", 100, 30, 250 };   // on the heap
"""
T["vars"] = """
    uintptr_t base = (uintptr_t)GetModuleHandleW(nullptr);
    uintptr_t at = (uintptr_t)&g_player;
    uintptr_t holds = (uintptr_t)g_player;
"""
T["prints"] = """    printf("pid %lu\\n", GetCurrentProcessId());
    printf("target.exe is loaded at %llX\\n", base);
    printf("g_player is at target.exe+%llX\\n", at - base);
    printf("g_player holds %llX\\n\\n", holds);
"""
T["loop1"] = """
    char key = 0;
    while (key != 'q') {
        printf("health %d   ammo %d   coins %d\\n",
               g_player->health, g_player->ammo, g_player->coins);
"""
T["loop2"] = """        key = _getch();
        if (key == 'h') g_player->health -= 10;
        if (key == 'f') g_player->ammo -= 1;
    }
    delete g_player;
}
"""
TARGET_ORDER = ["inc", "struct", "global", "main", "vars", "prints", "loop1", "loop2"]

R["inc"] = """#include <cstdio>
#include <cstdint>
#include <wchar.h>
#include <Windows.h>
"""
R["wmain"] = """
int wmain(int argc, wchar_t* argv[])
{
    if (argc < 2) {
        printf("usage: reader.exe name.exe\\n");
        return 1;
    }
}
"""
# job 1: inserted above wmain
R["find1"] = """
// job 1: find the process by its file name
DWORD find_pid(const wchar_t* exe)
{
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
    if (snap == INVALID_HANDLE_VALUE) return 0;
"""
R["find2"] = """
    PROCESSENTRY32W pe = {};
    pe.dwSize = sizeof(pe);
    DWORD pid = 0;
"""
R["find3"] = """    if (Process32FirstW(snap, &pe)) {
        do {
            if (_wcsicmp(pe.szExeFile, exe) == 0) {
                pid = pe.th32ProcessID;
                break;
            }
        } while (Process32NextW(snap, &pe));
    }
"""
R["find4"] = """    CloseHandle(snap);
    return pid;
}
"""
R["main1"] = """    DWORD pid = find_pid(argv[1]);
    if (pid == 0) {
        printf("%ls is not running\\n", argv[1]);
        return 1;
    }
    printf("%ls: process id %lu\\n", argv[1], pid);
"""
R["tlhelp"] = """#include <tlhelp32.h>
"""
# job 2
R["main2"] = """
    HANDLE h = OpenProcess(PROCESS_VM_READ, FALSE, pid);
    if (h == nullptr) {
        print_error("OpenProcess");
        return 1;
    }
    printf("opened with PROCESS_VM_READ\\n");
"""
R["err"] = """
// when a call fails: the error code, and Windows' own words for it
void print_error(const char* what)
{
    DWORD err = GetLastError();
    wchar_t text[256] = {};
"""
R["err2"] = """    FormatMessageW(FORMAT_MESSAGE_FROM_SYSTEM | FORMAT_MESSAGE_IGNORE_INSERTS,
                   nullptr, err, 0, text, 256, nullptr);
    printf("%s failed: error %lu: %ls", what, err, text);
}
"""
# job 3
R["mod1"] = """
// job 3: where is the module loaded in that process?
uintptr_t module_base(DWORD pid, const wchar_t* name)
{
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32, pid);
    if (snap == INVALID_HANDLE_VALUE) return 0;
"""
R["mod1b"] = """
    MODULEENTRY32W me = {};
    me.dwSize = sizeof(me);
    uintptr_t base = 0;
"""
R["mod2"] = """    if (Module32FirstW(snap, &me)) {
        do {
            if (_wcsicmp(me.szModule, name) == 0) {
                base = (uintptr_t)me.modBaseAddr;
                break;
            }
        } while (Module32NextW(snap, &me));
    }
    CloseHandle(snap);
    return base;
}
"""
R["main3"] = """
    uintptr_t base = module_base(pid, argv[1]);
    printf("%ls is loaded at %llX\\n", argv[1], base);
"""
# job 4
R["read"] = """
// job 4: copy size bytes from their address into our variable
bool read(HANDLE h, uintptr_t address, void* out, SIZE_T size)
{
    if (ReadProcessMemory(h, (LPCVOID)address, out, size, nullptr)) return true;
    print_error("ReadProcessMemory");
    return false;
}
"""
R["main4"] = """
    uintptr_t player = 0;
    if (!read(h, base + 0x{OFF}, &player, sizeof(player))) return 1;
    printf("g_player holds %llX\\n", player);
"""
R["loop1"] = """
    int last_health = -1, last_ammo = -1;
    for (;;) {
        int health = 0, ammo = 0;
        if (!read(h, player + 0x10, &health, sizeof(health))) break;
        if (!read(h, player + 0x14, &ammo, sizeof(ammo))) break;
"""
R["loop2"] = """        if (health != last_health || ammo != last_ammo) {
            printf("health %d   ammo %d\\n", health, ammo);
        }
        last_health = health;
        last_ammo = ammo;
        Sleep(100);
    }
    CloseHandle(h);
"""
# the game: the same pattern, the pointer chain of episode 6, uintptr_t left as it was (the mistake)
R["game_chain"] = """    uintptr_t weapon = 0;
    if (!read(h, player + 0x364, &weapon, sizeof(weapon))) return 1;
    printf("weapon %llX\\n", weapon);
    uintptr_t mag_at = 0;
    if (!read(h, weapon + 0x14, &mag_at, sizeof(mag_at))) return 1;
    printf("magazine at %llX\\n", mag_at);
"""
GAME_LINES = [   # (old line, new line), applied in this order
    ("    if (!read(h, base + 0x{OFF}, &player, sizeof(player))) return 1;",
     "    if (!read(h, base + 0x17E0A8, &player, sizeof(player))) return 1;"),
    ('    printf("g_player holds %llX\\n", player);', '    printf("player %llX\\n", player);'),
]
GAME_LINES2 = [
    ("        if (!read(h, player + 0x10, &health, sizeof(health))) break;",
     "        if (!read(h, player + 0xEC, &health, sizeof(health))) break;"),
    ("        if (!read(h, player + 0x14, &ammo, sizeof(ammo))) break;",
     "        if (!read(h, mag_at, &ammo, sizeof(ammo))) break;"),
]
FIX_LINES = [    # the fix: the game's pointers are 4 bytes
    ("    uintptr_t player = 0;", "    uint32_t player = 0;"),
    ('    printf("player %llX\\n", player);', '    printf("player %X\\n", player);'),
    ("    uintptr_t weapon = 0;", "    uint32_t weapon = 0;"),
    ('    printf("weapon %llX\\n", weapon);', '    printf("weapon %X\\n", weapon);'),
    ("    uintptr_t mag_at = 0;", "    uint32_t mag_at = 0;"),
    ('    printf("magazine at %llX\\n", mag_at);', '    printf("magazine at %X\\n", mag_at);'),
]


def target_file():
    return "".join(T[k] for k in TARGET_ORDER)


def reader_target(off):
    """reader.cpp as it stands after job 4 (reading target.exe), in file order."""
    inc = R["inc"] + R["tlhelp"]
    main = R["wmain"].rstrip("\n").rsplit("\n", 1)[0] + "\n"      # wmain without its closing brace
    body = R["main1"] + R["main2"] + R["main3"] + R["main4"].replace("{OFF}", off) + R["loop1"] + R["loop2"]
    funcs = R["find1"] + R["find2"] + R["find3"] + R["find4"] + R["err"] + R["err2"] + R["mod1"] + R["mod1b"] + R["mod2"] + R["read"]
    return inc + funcs + main + body + "}\n"


def reader_game(off, fixed=True):
    s = reader_target(off)
    for old, new in GAME_LINES:
        s = s.replace(old.replace("{OFF}", off) + "\n", new + "\n")
    s = s.replace('    printf("player %llX\\n", player);\n', '    printf("player %llX\\n", player);\n' + R["game_chain"])
    for old, new in GAME_LINES2:
        s = s.replace(old + "\n", new + "\n")
    if fixed:
        for old, new in FIX_LINES:
            s = s.replace(old + "\n", new + "\n")
    return s


if __name__ == "__main__":
    import sys
    print(target_file() if sys.argv[1:] == ["target"] else reader_game("1D1A0") if sys.argv[1:] == ["game"] else reader_target("1D1A0"))
