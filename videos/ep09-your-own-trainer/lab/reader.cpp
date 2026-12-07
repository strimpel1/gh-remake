// reader.cpp: read another program's memory from your own program, with four Windows calls.
// Game Hacking from Scratch, episode 9. It only reads: it never writes a byte.
//
//   Build (MSVC, 64-bit):   build.bat        (also builds reader_mistake.exe: the 8-byte pointer mistake, on purpose)
//
//   reader.exe target.exe [offset]   the practice target. offset: the "g_player is at target.exe+..." it prints
//                                    (only needed if your build of target.exe prints another one than mine)
//   reader.exe ac_client.exe         AssaultCube 1.3.0.2, single player, offline. A 32-bit game: 4-byte pointers.
//
// It prints a line whenever a value changes. Ctrl+C quits.
#include <windows.h>
#include <tlhelp32.h>
#include <cstdint>
#include <cstdio>
#include <cwchar>

const uintptr_t TARGET_OFFSET = 0x25B80;   // from target.exe's own screen: "g_player is at target.exe+..."

// 1. Find the process by its file name: walk a snapshot of every running process.
DWORD find_pid(const wchar_t* exe) {
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
    PROCESSENTRY32W pe = {};
    pe.dwSize = sizeof(pe);
    DWORD pid = 0;
    if (Process32FirstW(snap, &pe)) {
        do {
            if (_wcsicmp(pe.szExeFile, exe) == 0) { pid = pe.th32ProcessID; break; }
        } while (Process32NextW(snap, &pe));
    }
    CloseHandle(snap);
    return pid;
}

// 3. Find where a module (here: the .exe itself) is loaded in that process.
//    SNAPMODULE32 as well: our reader is 64-bit, the game is 32-bit.
uintptr_t module_base(DWORD pid, const wchar_t* name) {
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32, pid);
    if (snap == INVALID_HANDLE_VALUE) return 0;
    MODULEENTRY32W me = {};
    me.dwSize = sizeof(me);
    uintptr_t base = 0;
    if (Module32FirstW(snap, &me)) {
        do {
            if (_wcsicmp(me.szModule, name) == 0) { base = (uintptr_t)me.modBaseAddr; break; }
        } while (Module32NextW(snap, &me));
    }
    CloseHandle(snap);
    return base;
}

// What went wrong: GetLastError's number, and Windows' own words for it.
void fail(const char* what) {
    DWORD err = GetLastError();
    char text[256] = "";
    FormatMessageA(FORMAT_MESSAGE_FROM_SYSTEM | FORMAT_MESSAGE_IGNORE_INSERTS, nullptr, err, 0, text, sizeof(text), nullptr);
    printf("%s failed: error %lu\n  %s", what, err, text);
}

// 4. Copy n bytes from an address in the other process into our own variable.
bool read(HANDLE h, uintptr_t addr, void* out, size_t n) {
    if (ReadProcessMemory(h, (LPCVOID)addr, out, n, nullptr)) return true;
    fail("ReadProcessMemory");
    printf("  (%zu bytes at %llX)\n", n, (unsigned long long)addr);
    return false;
}

// The practice target is a 64-bit program: its pointers are 8 bytes, like our uintptr_t.
void watch_target(HANDLE h, uintptr_t base, uintptr_t offset) {
    int last_health = -1, last_ammo = -1;
    for (int n = 0;; n++) {
        uintptr_t player = 0;                                          // 8 bytes
        int health = 0, ammo = 0;
        if (!read(h, base + offset, &player, sizeof(player))) return;  // [target.exe+offset] = the player
        if (!read(h, player + 0x10, &health, sizeof(health))) return;  // health at player+10
        if (!read(h, player + 0x14, &ammo, sizeof(ammo))) return;      // ammo at player+14
        if (n == 0) printf("[target.exe+%llX] = %016llX\n", (unsigned long long)offset, (unsigned long long)player);
        if (health != last_health || ammo != last_ammo) printf("  health %3d   ammo %3d\n", health, ammo);
        last_health = health;
        last_ammo = ammo;
        Sleep(100);
    }
}

// AssaultCube is a 32-bit game: every pointer in it is 4 bytes.
#ifdef MISTAKE
typedef uintptr_t gameptr;     // the mistake: 8 bytes. A copy of the target's code, unchanged
#else
typedef uint32_t gameptr;      // right: 4 bytes, the size of the game's own pointers
#endif

// Print one step of the chain, as many hex digits as the variable has bytes (2 per byte).
void show(const char* label, unsigned long long value, size_t size) {
    printf("%-22s = %0*llX\n", label, (int)size * 2, value);
}

void watch_game(HANDLE h, uintptr_t base) {
    int last_health = -1, last_mag = -1;
    for (int n = 0;; n++) {
        gameptr player = 0, weapon = 0, mag_at = 0;
        int health = 0, mag = 0;
        if (!read(h, base + 0x17E0A8, &player, sizeof(player))) return;  // [ac_client.exe+17E0A8] = the player
        if (n == 0) show("[ac_client.exe+17E0A8]", player, sizeof(player));
        if (!read(h, player + 0xEC, &health, sizeof(health))) return;    // health at player+EC
        if (!read(h, player + 0x364, &weapon, sizeof(weapon))) return;   // [player+364] = the weapon in your hands
        if (n == 0) show("[player+364]", weapon, sizeof(weapon));
        if (!read(h, weapon + 0x14, &mag_at, sizeof(mag_at))) return;    // [weapon+14] = the magazine's address
        if (n == 0) show("[weapon+14]", mag_at, sizeof(mag_at));
        if (!read(h, mag_at, &mag, sizeof(mag))) return;                 // the magazine itself
        if (health != last_health || mag != last_mag) printf("  health %3d   magazine %3d\n", health, mag);
        last_health = health;
        last_mag = mag;
        Sleep(100);
    }
}

int wmain(int argc, wchar_t** argv) {
    setvbuf(stdout, nullptr, _IONBF, 0);
    if (argc < 2) {
        printf("usage: reader.exe target.exe [offset]   or   reader.exe ac_client.exe\n");
        return 1;
    }
    const wchar_t* exe = argv[1];

    DWORD pid = find_pid(exe);                                          // 1. find it
    if (pid == 0) {
        printf("%ls is not running\n  (no process has that file name)\n", exe);
        return 1;
    }
    printf("1. %ls: process id %lu\n", exe, pid);

    HANDLE h = OpenProcess(PROCESS_VM_READ, FALSE, pid);               // 2. open it: read memory, nothing else
    if (h == nullptr) {
        fail("OpenProcess");
        return 1;
    }
    printf("2. opened with PROCESS_VM_READ\n");

    uintptr_t base = module_base(pid, exe);                            // 3. where it is loaded
    if (base == 0) {
        printf("%ls is not in the module list of process %lu\n", exe, pid);
        return 1;
    }
    printf("3. %ls is loaded at %llX\n", exe, (unsigned long long)base);

    if (_wcsicmp(exe, L"target.exe") == 0)                             // 4. read
        watch_target(h, base, argc > 2 ? (uintptr_t)wcstoull(argv[2], nullptr, 16) : TARGET_OFFSET);
    else if (_wcsicmp(exe, L"ac_client.exe") == 0)
        watch_game(h, base);
    CloseHandle(h);
    return 0;
}
