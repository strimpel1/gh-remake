// solutions/fullpath.cpp: practice level 2 of episode 9. The reader (../reader.cpp) plus the process's full path
// from QueryFullProcessImageNameW. Everything else is unchanged. Built 64-bit by ../build.bat.
#include <cstdio>
#include <cstdint>
#include <wchar.h>
#include <Windows.h>
#include <tlhelp32.h>

// job 1: find the process by its file name
DWORD find_pid(const wchar_t* exe)
{
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
    if (snap == INVALID_HANDLE_VALUE) return 0;

    PROCESSENTRY32W pe = {};
    pe.dwSize = sizeof(pe);
    DWORD pid = 0;
    if (Process32FirstW(snap, &pe)) {
        do {
            if (_wcsicmp(pe.szExeFile, exe) == 0) {
                pid = pe.th32ProcessID;
                break;
            }
        } while (Process32NextW(snap, &pe));
    }
    CloseHandle(snap);
    return pid;
}

// when a call fails: the error code, and Windows' own words for it
void print_error(const char* what)
{
    DWORD err = GetLastError();
    wchar_t text[256] = {};
    FormatMessageW(FORMAT_MESSAGE_FROM_SYSTEM | FORMAT_MESSAGE_IGNORE_INSERTS,
                   nullptr, err, 0, text, 256, nullptr);
    printf("%s failed: error %lu: %ls", what, err, text);
}

// job 3: where is the module loaded in that process?
uintptr_t module_base(DWORD pid, const wchar_t* name)
{
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32, pid);
    if (snap == INVALID_HANDLE_VALUE) return 0;

    MODULEENTRY32W me = {};
    me.dwSize = sizeof(me);
    uintptr_t base = 0;
    if (Module32FirstW(snap, &me)) {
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

// job 4: copy size bytes from their address into our variable
bool read(HANDLE h, uintptr_t address, void* out, SIZE_T size)
{
    if (ReadProcessMemory(h, (LPCVOID)address, out, size, nullptr)) return true;
    print_error("ReadProcessMemory");
    return false;
}

int wmain(int argc, wchar_t* argv[])
{
    if (argc < 2) {
        printf("usage: reader.exe name.exe\n");
        return 1;
    }
    DWORD pid = find_pid(argv[1]);
    if (pid == 0) {
        printf("%ls is not running\n", argv[1]);
        return 1;
    }
    printf("%ls: process id %lu\n", argv[1], pid);

    // level 2: QueryFullProcessImageNameW's page says the handle needs PROCESS_QUERY_INFORMATION or
    // PROCESS_QUERY_LIMITED_INFORMATION. We ask for the limited one, the least that works, next to PROCESS_VM_READ.
    HANDLE h = OpenProcess(PROCESS_VM_READ | PROCESS_QUERY_LIMITED_INFORMATION, FALSE, pid);
    if (h == nullptr) {
        print_error("OpenProcess");
        return 1;
    }
    printf("opened with PROCESS_VM_READ | PROCESS_QUERY_LIMITED_INFORMATION\n");

    // Requirements: header winbase.h (include Windows.h), library Kernel32.lib: nothing new to include or link.
    // lpdwSize is [in, out]: in, the size of our buffer in characters; out, how many characters were written.
    wchar_t path[MAX_PATH] = {};
    DWORD size = MAX_PATH;
    if (QueryFullProcessImageNameW(h, 0, path, &size)) {
        printf("full path: %ls\n", path);
    } else {
        print_error("QueryFullProcessImageNameW");
    }

    uintptr_t base = module_base(pid, argv[1]);
    printf("%ls is loaded at %llX\n", argv[1], base);

    uint32_t player = 0;
    if (!read(h, base + 0x17E0A8, &player, sizeof(player))) return 1;
    printf("player %X\n", player);
    uint32_t weapon = 0;
    if (!read(h, player + 0x364, &weapon, sizeof(weapon))) return 1;
    printf("weapon %X\n", weapon);
    uint32_t mag_at = 0;
    if (!read(h, weapon + 0x14, &mag_at, sizeof(mag_at))) return 1;
    printf("magazine at %X\n", mag_at);

    int last_health = -1, last_ammo = -1;
    for (;;) {
        int health = 0, ammo = 0;
        if (!read(h, player + 0xEC, &health, sizeof(health))) break;
        if (!read(h, mag_at, &ammo, sizeof(ammo))) break;
        if (health != last_health || ammo != last_ammo) {
            printf("health %d   ammo %d\n", health, ammo);
        }
        last_health = health;
        last_ammo = ammo;
        Sleep(100);
    }
    CloseHandle(h);
}