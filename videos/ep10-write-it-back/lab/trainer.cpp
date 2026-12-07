// trainer.cpp: keep the ammo full from your own program. Episode 9's reader, plus writing.
// Game Hacking from Scratch, episode 10. Our own target.exe and AssaultCube offline only.
//
//   Build (MSVC, 64-bit):   build.bat   (also builds two mistakes on purpose, see build.bat)
//
//   trainer.exe target.exe      episode 10's practice target (start it first)
//   trainer.exe ac_client.exe   AssaultCube 1.3.0.2, single player, offline
//
// Hotkeys, read with GetAsyncKeyState, so they work while the game has the focus:
//   F7   freeze: a loop writes the magazine back to the value it had when you pressed F7
//   F8   patch:  the instruction that takes a round becomes two NOPs (press again: original bytes back)
//   End  put the original bytes back and quit
#include <windows.h>
#include <tlhelp32.h>
#include <cstdint>
#include <cstdio>
#include <cstring>
#include <cwchar>
#pragma comment(lib, "user32")    // GetAsyncKeyState lives in user32.dll

// What the trainer knows about each target: the pointer chain to the ammo, and the code that takes a round.
struct Target {
    const wchar_t* exe;
    uintptr_t start;            // the static pointer: exe+start
    int count;                  // how many offsets follow it
    uintptr_t offsets[3];
    size_t ptr_size;            // 8: target.exe is 64-bit. 4: the game is 32-bit
    uintptr_t code;             // exe+code: the instruction that takes a round
    BYTE original[2];           // its bytes
};

const Target TARGETS[] = {
    // [target.exe+25B80]+14: the ammo. target.exe+100D: dec eax (FF C8)
    {L"target.exe", 0x25B80, 1, {0x14}, 8, 0x100D, {0xFF, 0xC8}},
    // [[[ac_client.exe+17E0A8]+364]+14]: the magazine (episode 6). ac_client.exe+C73EF: dec [eax] (FF 08)
    {L"ac_client.exe", 0x17E0A8, 3, {0x364, 0x14, 0x0}, 4, 0xC73EF, {0xFF, 0x08}},
};
const BYTE NOPS[2] = {0x90, 0x90};

// Episode 9: find the process, find its base, say why a call failed.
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

void fail(const char* what) {
    DWORD err = GetLastError();
    char text[256] = "";
    FormatMessageA(FORMAT_MESSAGE_FROM_SYSTEM | FORMAT_MESSAGE_IGNORE_INSERTS, nullptr, err, 0,
                   text, sizeof(text), nullptr);
    printf("%s failed: error %lu\n  %s", what, err, text);
}

// Walk the chain again, every time: one read per pair of brackets. Returns the ammo's address, 0 if broken.
uintptr_t walk(HANDLE h, uintptr_t base, const Target& t) {
    uintptr_t addr = base + t.start;
    for (int i = 0; i < t.count; i++) {
        uint64_t p = 0;                    // 8 bytes of room; a 4-byte pointer fills the low 4
        if (!ReadProcessMemory(h, (LPCVOID)addr, &p, t.ptr_size, nullptr) || p == 0) return 0;
        addr = (uintptr_t)p + t.offsets[i];
    }
    return addr;
}

// Write bytes into code: make the page writable, write, put the old protection back, flush.
bool write_code(HANDLE h, uintptr_t at, const BYTE* bytes, size_t n) {
#ifndef NO_PROTECT
    DWORD old = 0;
    if (!VirtualProtectEx(h, (LPVOID)at, n, PAGE_EXECUTE_READWRITE, &old)) {
        fail("VirtualProtectEx");
        return false;
    }
    printf("  VirtualProtectEx: protection %lX -> 40\n", old);   // 40 = PAGE_EXECUTE_READWRITE
#endif
    bool ok = WriteProcessMemory(h, (LPVOID)at, bytes, n, nullptr);
    if (ok) printf("  WriteProcessMemory: %zu bytes\n", n);
    else fail("WriteProcessMemory");
#ifndef NO_PROTECT
    DWORD was = 0;
    if (VirtualProtectEx(h, (LPVOID)at, n, old, &was))          // the old protection back
        printf("  VirtualProtectEx: protection back to %lX\n", old);
    else fail("VirtualProtectEx");
#endif
    if (FlushInstructionCache(h, (LPCVOID)at, n))                // no stale copy of the old code
        printf("  FlushInstructionCache\n");
    return ok;
}

// Read the 2 bytes back and print them: proof of what is really in the game's memory now.
void show_code(HANDLE h, const Target& t, uintptr_t at) {
    BYTE b[2] = {};
    if (ReadProcessMemory(h, (LPCVOID)at, b, 2, nullptr))
        printf("  %ls+%llX now reads %02X %02X\n", t.exe, (unsigned long long)t.code, b[0], b[1]);
}

// A key that went down since the last look. GetAsyncKeyState sees it whichever window has the focus.
bool pressed(int vk) {
    static bool down[256];
    bool now = (GetAsyncKeyState(vk) & 0x8000) != 0;
    bool hit = now && !down[vk];
    down[vk] = now;
    return hit;
}

int wmain(int argc, wchar_t** argv) {
    setvbuf(stdout, nullptr, _IONBF, 0);
    const Target* t = nullptr;
    for (const Target& x : TARGETS)
        if (argc > 1 && _wcsicmp(argv[1], x.exe) == 0) t = &x;
    if (!t) {
        printf("usage: trainer.exe target.exe   or   trainer.exe ac_client.exe\n");
        return 1;
    }

    DWORD pid = find_pid(t->exe);
    if (pid == 0) {
        printf("%ls is not running\n", t->exe);
        return 1;
    }
    printf("1. %ls: process id %lu\n", t->exe, pid);

#ifdef FORGET_VM_OPERATION
    DWORD rights = PROCESS_VM_READ | PROCESS_VM_WRITE | SYNCHRONIZE;   // the mistake: one right missing
    const char* names = "VM_READ VM_WRITE SYNCHRONIZE";
#else
    DWORD rights = PROCESS_VM_READ        // walk the chain, read the bytes back
                 | PROCESS_VM_WRITE       // WriteProcessMemory
                 | PROCESS_VM_OPERATION   // WriteProcessMemory and VirtualProtectEx
                 | SYNCHRONIZE;           // WaitForSingleObject: has the game closed?
    const char* names = "VM_READ VM_WRITE VM_OPERATION SYNCHRONIZE";
#endif
    HANDLE h = OpenProcess(rights, FALSE, pid);
    if (h == nullptr) {
        fail("OpenProcess");
        return 1;
    }
    printf("2. opened: %s\n", names);

    uintptr_t base = module_base(pid, t->exe);
    if (base == 0) {
        printf("%ls is not in the module list of process %lu\n", t->exe, pid);
        return 1;
    }
    printf("3. %ls is loaded at %llX\n", t->exe, (unsigned long long)base);
    printf("F7 freeze   F8 patch the code   End restore and quit\n");

    uintptr_t code = base + t->code;
    uintptr_t last_addr = 0;
    int last_value = -1, held = 0;
    bool freeze = false, patched = false;

    for (;;) {
        if (WaitForSingleObject(h, 0) == WAIT_OBJECT_0) {       // the process has ended
            printf("%ls has closed. Nothing left to put back. Bye.\n", t->exe);
            break;
        }

        uintptr_t addr = walk(h, base, *t);                      // fresh, every time
        int value = 0;
        if (addr && ReadProcessMemory(h, (LPCVOID)addr, &value, sizeof(value), nullptr)) {
            if (addr != last_addr) printf("ammo is at %llX\n", (unsigned long long)addr);
            if (freeze && value != held) {
                if (WriteProcessMemory(h, (LPVOID)addr, &held, sizeof(held), nullptr))
                    printf("  ammo %3d  -> wrote %d\n", value, held);
                else
                    fail("WriteProcessMemory");
                value = held;
            } else if (value != last_value) {
                printf("  ammo %3d\n", value);
            }
            last_addr = addr;
            last_value = value;
        }

        if (pressed(VK_F7)) {
            freeze = !freeze;
            held = last_value;
            if (freeze) printf("F7: freeze ON, holding %d\n", held);
            else printf("F7: freeze OFF\n");
        }
        if (pressed(VK_F8)) {
            BYTE now[2] = {};
            ReadProcessMemory(h, (LPCVOID)code, now, 2, nullptr);
            const BYTE* want = patched ? t->original : NOPS;
            const BYTE* expect = patched ? NOPS : t->original;
            if (memcmp(now, expect, 2) != 0) {
                printf("F8: unexpected bytes %02X %02X at %ls+%llX, not touching them\n",
                       now[0], now[1], t->exe, (unsigned long long)t->code);
            } else {
                printf("F8: %ls+%llX %02X %02X -> %02X %02X\n", t->exe, (unsigned long long)t->code,
                       now[0], now[1], want[0], want[1]);
                if (write_code(h, code, want, 2)) patched = !patched;
                show_code(h, *t, code);
            }
        }
        if (pressed(VK_END)) {                                   // quit, and leave the game as it was
            if (patched) {
                printf("End: %ls+%llX 90 90 -> %02X %02X\n", t->exe, (unsigned long long)t->code,
                       t->original[0], t->original[1]);
                if (write_code(h, code, t->original, 2)) show_code(h, *t, code);
            }
            printf("End: bye\n");
            break;
        }
        Sleep(100);
    }
    CloseHandle(h);
    return 0;
}
