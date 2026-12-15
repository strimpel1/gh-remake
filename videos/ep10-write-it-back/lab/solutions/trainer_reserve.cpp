// solutions/trainer_reserve.cpp: practice level 3 of episode 10, one answer.
// trainer.cpp, plus F6 in AssaultCube: freeze the reserve ammo at [ac_client.exe+17E0A8]+11C (the player, then +11C).
// Reload with R: the magazine fills, and the reserve stays. A chain is just a Target with other numbers, so F6 copies
// the game's Target, keeps its static pointer, and gives it one offset, 11C. walk() does the rest.
//
#include <cstdio>
#include <cstdint>
#include <wchar.h>
#include <Windows.h>
#include <tlhelp32.h>
#pragma comment(lib, "user32")    // GetAsyncKeyState: Requirements, Library User32.lib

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

// what the trainer knows about one target
struct Target {
    const wchar_t* exe;    // the process's file name
    uintptr_t pointer;     // exe+pointer: where the chain starts
    uintptr_t offsets[3];  // one offset per pair of brackets
    int count;             // how many offsets it has
    SIZE_T ptr_size;       // pointer size: 8 (64-bit) or 4 (32-bit)
    uintptr_t code;        // exe+code: the instruction that takes a round
    BYTE original[2];      // its two bytes
};

// [target.exe+23B90]+14. fire()'s dec eax, FF C8, at target.exe+100D
const Target TARGET = { L"target.exe", 0x23B90, { 0x14 }, 1, 8, 0x100D, { 0xFF, 0xC8 } };
// [[[ac_client.exe+17E0A8]+364]+14]. dec [eax], FF 08, at ac_client.exe+C73EF
const Target GAME = { L"ac_client.exe", 0x17E0A8, { 0x364, 0x14, 0 }, 3, 4, 0xC73EF, { 0xFF, 0x08 } };

const BYTE NOPS[2] = { 0x90, 0x90 };

// follow the chain, one read per pair of brackets: the ammo's address, or 0
uintptr_t walk(HANDLE h, uintptr_t base, Target t)
{
    uintptr_t address = base + t.pointer;
    for (int i = 0; i < t.count; i++) {
        uintptr_t p = 0;    // 8 bytes of zeros: a 4-byte pointer fills the low 4
        if (!read(h, address, &p, t.ptr_size)) return 0;
        address = p + t.offsets[i];
    }
    return address;
}

// true once per press: the key is down now, and was not down the last time we looked
bool pressed(int vk)
{
    static bool was_down[256] = {};
    bool down = (GetAsyncKeyState(vk) & 0x8000) != 0;
    bool hit = down && !was_down[vk];
    was_down[vk] = down;
    return hit;
}

// two bytes into the target's code: make the page writable, write, old protection back, flush
bool write_code(HANDLE h, uintptr_t at, const BYTE* bytes)
{
    DWORD old = 0;
    if (!VirtualProtectEx(h, (LPVOID)at, 2, PAGE_EXECUTE_READWRITE, &old)) {
        print_error("VirtualProtectEx");
        return false;
    }
    printf("  protection was %lX, now 40\n", old);
    bool ok = WriteProcessMemory(h, (LPVOID)at, bytes, 2, nullptr);
    if (!ok) print_error("WriteProcessMemory");
    DWORD was = 0;
    VirtualProtectEx(h, (LPVOID)at, 2, old, &was);     // the old protection back
    printf("  protection back to %lX\n", old);
    FlushInstructionCache(h, (LPCVOID)at, 2);          // the CPU may hold the old code
    BYTE now[2] = {};
    read(h, at, now, 2);
    printf("  the code now reads %02X %02X\n", now[0], now[1]);
    return ok;
}

int wmain(int argc, wchar_t* argv[])
{
    if (argc < 2) {
        printf("usage: trainer.exe target.exe, or ac_client.exe\n");
        return 1;
    }
    Target t = TARGET;
    if (_wcsicmp(argv[1], GAME.exe) == 0) t = GAME;
    DWORD pid = find_pid(argv[1]);
    if (pid == 0) {
        printf("%ls is not running\n", argv[1]);
        return 1;
    }
    printf("%ls: process id %lu\n", argv[1], pid);

    DWORD rights = PROCESS_VM_READ                      // ReadProcessMemory
                 | PROCESS_VM_WRITE                     // WriteProcessMemory
                 | PROCESS_VM_OPERATION                 // WriteProcessMemory, VirtualProtectEx
                 | PROCESS_QUERY_LIMITED_INFORMATION;   // GetExitCodeProcess
    HANDLE h = OpenProcess(rights, FALSE, pid);
    if (h == nullptr) {
        print_error("OpenProcess");
        return 1;
    }
    printf("opened with rights %lX\n", rights);

    uintptr_t base = module_base(pid, argv[1]);
    printf("%ls is loaded at %llX\n", argv[1], base);

    uintptr_t code = base + t.code;
    BYTE now[2] = {};
    read(h, code, now, 2);
    bool code_ok = now[0] == t.original[0] && now[1] == t.original[1];
    printf("+%llX reads %02X %02X\n", t.code, now[0], now[1]);
    if (!code_ok) printf("not the bytes we expect: F8 stays off\n");

    printf("F7 freeze   F8 NOP   End: put it back and quit\n");
    Target r = t;                // practice 3: the reserve ammo, [static pointer]+11C
    r.offsets[0] = 0x11C;
    r.count = 1;
    bool reserve_on = false;
    int reserve_held = 0;
    bool freeze = false, patched = false;
    int held = 0;
    uintptr_t last_at = 0;
    int last_ammo = -1;
    for (;;) {
        DWORD status = 0;
        if (!GetExitCodeProcess(h, &status)) {
            print_error("GetExitCodeProcess");
            break;
        }
        if (status != STILL_ACTIVE) {
            printf("%ls has closed: nothing to put back\n", argv[1]);
            break;
        }

        uintptr_t at = walk(h, base, t);    // fresh, every time
        int ammo = 0;
        if (at != 0 && read(h, at, &ammo, sizeof(ammo))) {
            if (at != last_at) printf("ammo is at %llX\n", at);
            if (freeze && ammo != held) {
                if (WriteProcessMemory(h, (LPVOID)at, &held, sizeof(held), nullptr)) {
                    printf("  ammo %d, wrote %d\n", ammo, held);
                } else {
                    print_error("WriteProcessMemory");
                }
                ammo = held;
            } else if (ammo != last_ammo) {
                printf("  ammo %d\n", ammo);
            }
            last_at = at;
            last_ammo = ammo;
        }

        uintptr_t rat = walk(h, base, r);
        int reserve = 0;
        if (rat != 0 && read(h, rat, &reserve, sizeof(reserve))) {
            if (pressed(VK_F6)) {
                reserve_on = !reserve_on;
                reserve_held = reserve;
                if (reserve_on) printf("F6: reserve freeze on, holding %d\n", reserve_held);
                else printf("F6: reserve freeze off\n");
            }
            if (reserve_on && reserve != reserve_held) {
                if (WriteProcessMemory(h, (LPVOID)rat, &reserve_held, sizeof(reserve_held), nullptr)) {
                    printf("  reserve %d, wrote %d\n", reserve, reserve_held);
                } else {
                    print_error("WriteProcessMemory");
                }
            }
        }
        if (pressed(VK_F7)) {
            freeze = !freeze;
            held = last_ammo;
            if (freeze) printf("F7: freeze on, holding %d\n", held);
            else printf("F7: freeze off\n");
        }
        if (pressed(VK_F8) && code_ok) {
            if (!patched) {
                printf("F8: NOP\n");
                patched = write_code(h, code, NOPS);
            } else {
                printf("F8: original bytes back\n");
                patched = !write_code(h, code, t.original);
            }
        }
        if (pressed(VK_END)) {
            if (patched) {
                printf("End: original bytes back\n");
                write_code(h, code, t.original);
            }
            printf("End: bye\n");
            break;
        }
        Sleep(100);
    }
    CloseHandle(h);
}