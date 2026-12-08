// trainer.cpp: find the code by its bytes, then patch it. Episode 10's trainer, with a signature scan instead of
// a fixed address. Game Hacking from Scratch, episode 11. Our own findme.exe and AssaultCube offline only.
//
//   Build (MSVC, 64-bit):   build.bat   (also builds episode 8's findme.exe twice: build1\ and build2\)
//
//   trainer.exe findme.exe                  episode 8's practice program, build 1 or build 2 (start it first)
//   trainer.exe ac_client.exe               AssaultCube 1.3.0.2, single player, offline
//   trainer.exe findme.exe "F3 0F 5C C8"    scan only: try a signature of your own and see what it finds
//
// Hotkeys, read with GetAsyncKeyState (episode 10), so they work while the game has the focus:
//   F8   patch the code the signature found (press again: original bytes back)
//   End  put the original bytes back and quit
#include <windows.h>
#include <tlhelp32.h>
#include <cctype>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <sstream>
#include <string>
#include <vector>
#pragma comment(lib, "user32")    // GetAsyncKeyState lives in user32.dll

// What the trainer knows about each program: no address, only what the code looks like.
struct Cheat {
    const wchar_t* exe;
    const char* signature;      // hex bytes, ?? = any byte (episode 8)
    BYTE patch[4];              // written where the signature starts
    size_t n;                   // how many bytes of patch
};

const Cheat CHEATS[] = {
    // findme.exe, hit(): subss xmm1,xmm0 and the lines after it, episode 8's signature. 4 NOPs: a hit costs nothing
    {L"findme.exe",
     "F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 ?? ?? ?? ??",
     {0x90, 0x90, 0x90, 0x90}, 4},
    // ac_client.exe: dec [eax] and the lea after it, episode 8's six bytes. 2 NOPs: no round is taken
    {L"ac_client.exe",
     "FF 08 8D 44 24 1C",
     {0x90, 0x90}, 2},
};

// A signature, parsed: the bytes, and for each one whether it must match (false: ?? matches any byte).
struct Signature {
    std::vector<BYTE> bytes;
    std::vector<bool> known;
};

// "F3 0F ?? C8" -> bytes F3 0F 00 C8, known 1 1 0 1
bool parse(const char* text, Signature& sig) {
    std::istringstream words(text);
    std::string w;
    while (words >> w) {
        if (w == "??") {                                       // a wildcard: any byte matches
            sig.bytes.push_back(0);
            sig.known.push_back(false);
        } else if (w.size() == 2 && isxdigit((unsigned char)w[0]) && isxdigit((unsigned char)w[1])) {
            sig.bytes.push_back((BYTE)strtoul(w.c_str(), nullptr, 16));
            sig.known.push_back(true);
        } else {
            printf("not a byte: %s\n", w.c_str());
            return false;
        }
    }
    return !sig.bytes.empty();
}

// Does the signature match at p? Every known byte must be equal; a wildcard matches anything.
bool match_at(const BYTE* p, const Signature& sig) {
    for (size_t k = 0; k < sig.bytes.size(); k++)
        if (sig.known[k] && p[k] != sig.bytes[k]) return false;
    return true;
}

// Episode 9: find the process, find its module, say why a call failed.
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

// The module's base, and now its size too: modBaseSize is how many bytes it spans in memory.
bool find_module(DWORD pid, const wchar_t* name, uintptr_t& base, size_t& size) {
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32, pid);
    if (snap == INVALID_HANDLE_VALUE) return false;
    MODULEENTRY32W me = {};
    me.dwSize = sizeof(me);
    bool found = false;
    if (Module32FirstW(snap, &me)) {
        do {
            if (_wcsicmp(me.szModule, name) == 0) {
                base = (uintptr_t)me.modBaseAddr;
                size = me.modBaseSize;
                found = true;
                break;
            }
        } while (Module32NextW(snap, &me));
    }
    CloseHandle(snap);
    return found;
}

void fail(const char* what) {
    DWORD err = GetLastError();
    char text[256] = "";
    FormatMessageA(FORMAT_MESSAGE_FROM_SYSTEM | FORMAT_MESSAGE_IGNORE_INSERTS, nullptr, err, 0,
                   text, sizeof(text), nullptr);
    printf("%s failed: error %lu\n  %s", what, err, text);
}

const char* protection(DWORD p) {
    switch (p & 0xFF) {
    case PAGE_NOACCESS:          return "no access";
    case PAGE_READONLY:          return "read only";
    case PAGE_READWRITE:         return "read write";
    case PAGE_WRITECOPY:         return "write copy";
    case PAGE_EXECUTE:           return "execute only";
    case PAGE_EXECUTE_READ:      return "execute read";
    case PAGE_EXECUTE_READWRITE: return "execute read write";
    case PAGE_EXECUTE_WRITECOPY: return "execute write copy";
    }
    return "?";
}

// Every place in buf (which starts at address at) where the signature matches.
void find_in(const std::vector<BYTE>& buf, uintptr_t at, const Signature& sig, std::vector<uintptr_t>& hits) {
    for (size_t i = 0; i + sig.bytes.size() <= buf.size(); i++)
        if (match_at(&buf[i], sig)) hits.push_back(at + i);
}

// Read the module region by region, and search each region for the signature.
std::vector<uintptr_t> scan(HANDLE h, uintptr_t base, size_t size, const Signature& sig) {
    std::vector<uintptr_t> hits;
    uintptr_t addr = base, end = base + size;
#ifdef READ_IN_CHUNKS
    // The mistake on purpose: 64 KB at a time, without asking where the regions are.
    for (; addr < end; addr += 0x10000) {
        std::vector<BYTE> buf(0x10000);
        printf("   +%-6llX 64 KB  ", (unsigned long long)(addr - base));
        if (!ReadProcessMemory(h, (LPCVOID)addr, buf.data(), buf.size(), nullptr)) {
            fail("ReadProcessMemory");
            continue;
        }
        size_t before = hits.size();
        find_in(buf, addr, sig, hits);
        printf("read, %zu found\n", hits.size() - before);
    }
#else
    while (addr < end) {
        MEMORY_BASIC_INFORMATION mbi = {};
        if (VirtualQueryEx(h, (LPCVOID)addr, &mbi, sizeof(mbi)) == 0) {
            fail("VirtualQueryEx");
            break;
        }
        uintptr_t stop = (uintptr_t)mbi.BaseAddress + mbi.RegionSize;    // where this region ends
        if (stop > end) stop = end;
        bool readable = mbi.State == MEM_COMMIT && !(mbi.Protect & (PAGE_NOACCESS | PAGE_EXECUTE | PAGE_GUARD));
        printf("   +%-6llX %6llX  %-13s", (unsigned long long)(addr - base), (unsigned long long)(stop - addr),
               mbi.State == MEM_COMMIT ? protection(mbi.Protect) : "not committed");
        if (readable) {
            std::vector<BYTE> buf(stop - addr);                              // one read per region
            if (ReadProcessMemory(h, (LPCVOID)addr, buf.data(), buf.size(), nullptr)) {
                size_t before = hits.size();
                find_in(buf, addr, sig, hits);
                printf("  %zu found\n", hits.size() - before);
            } else {
                fail("ReadProcessMemory");
            }
        } else {
            printf("  skipped\n");
        }
        addr = stop;
    }
#endif
    return hits;
}

// Episode 10: make the page writable, write, put the old protection back, flush.
bool write_code(HANDLE h, uintptr_t at, const BYTE* bytes, size_t n) {
    DWORD old = 0;
    if (!VirtualProtectEx(h, (LPVOID)at, n, PAGE_EXECUTE_READWRITE, &old)) {
        fail("VirtualProtectEx");
        return false;
    }
    bool ok = WriteProcessMemory(h, (LPVOID)at, bytes, n, nullptr);
    if (!ok) fail("WriteProcessMemory");
    DWORD was = 0;
    VirtualProtectEx(h, (LPVOID)at, n, old, &was);                 // the old protection back
    FlushInstructionCache(h, (LPCVOID)at, n);                        // no stale copy of the old code
    return ok;
}

void print_bytes(const BYTE* b, size_t n) {
    for (size_t i = 0; i < n; i++) printf(" %02X", b[i]);
}

// Read the bytes back and print them: proof of what is really in the program's memory now.
void show_code(HANDLE h, const wchar_t* exe, uintptr_t at, uintptr_t base, size_t n) {
    BYTE b[4] = {};
    if (ReadProcessMemory(h, (LPCVOID)at, b, n, nullptr)) {
        printf("  %ls+%llX now reads", exe, (unsigned long long)(at - base));
        print_bytes(b, n);
        printf("\n");
    }
}

// A key that went down since the last look (episode 10).
bool pressed(int vk) {
    static bool down[256];
    bool now = (GetAsyncKeyState(vk) & 0x8000) != 0;
    bool hit = now && !down[vk];
    down[vk] = now;
    return hit;
}

int wmain(int argc, wchar_t** argv) {
    setvbuf(stdout, nullptr, _IONBF, 0);
    const Cheat* c = nullptr;
    for (const Cheat& x : CHEATS)
        if (argc > 1 && _wcsicmp(argv[1], x.exe) == 0) c = &x;
    if (!c) {
        printf("usage: trainer.exe findme.exe   or   trainer.exe ac_client.exe   [\"signature\"]\n");
        return 1;
    }
    bool scan_only = argc > 2;                                         // a signature of your own: scan, list, stop
    char own[512] = "";
    if (scan_only) snprintf(own, sizeof(own), "%ls", argv[2]);

    Signature sig;
    if (!parse(scan_only ? own : c->signature, sig)) return 1;

    DWORD pid = find_pid(c->exe);
    if (pid == 0) {
        printf("%ls is not running\n", c->exe);
        return 1;
    }
    printf("1. %ls: process id %lu\n", c->exe, pid);

    HANDLE h = OpenProcess(PROCESS_VM_READ                // read the regions, read the bytes back
                         | PROCESS_VM_WRITE               // WriteProcessMemory
                         | PROCESS_VM_OPERATION           // WriteProcessMemory and VirtualProtectEx
                         | PROCESS_QUERY_INFORMATION      // VirtualQueryEx
                         | SYNCHRONIZE,                   // WaitForSingleObject: has it closed?
                           FALSE, pid);
    if (h == nullptr) {
        fail("OpenProcess");
        return 1;
    }
    printf("2. opened: VM_READ VM_WRITE VM_OPERATION\n   QUERY_INFORMATION SYNCHRONIZE\n");

    uintptr_t base = 0;
    size_t size = 0;
    if (!find_module(pid, c->exe, base, size)) {
        printf("%ls is not in the module list of process %lu\n", c->exe, pid);
        return 1;
    }
    printf("3. %ls: %llX, %llX bytes\n", c->exe, (unsigned long long)base, (unsigned long long)size);

    size_t wild = 0;
    for (bool k : sig.known) wild += !k;
    printf("4. signature, %zu bytes, %zu of them ??:\n", sig.bytes.size(), wild);
    for (size_t i = 0; i < sig.bytes.size(); i++) {               // 12 bytes per line
        if (sig.known[i]) printf("%s%02X", i % 12 ? " " : "   ", sig.bytes[i]);
        else printf("%s??", i % 12 ? " " : "   ");
        if (i % 12 == 11 || i + 1 == sig.bytes.size()) printf("\n");
    }

    printf("5. scan, region by region:\n");
    std::vector<uintptr_t> hits = scan(h, base, size, sig);
    for (size_t i = 0; i < hits.size() && i < 8; i++)
        printf("   found at %ls+%llX\n", c->exe, (unsigned long long)(hits[i] - base));
    if (hits.size() > 8) printf("   ... and %zu more\n", hits.size() - 8);

    if (hits.size() != 1) {                                        // exactly one, or we touch nothing
        printf("6. %zu results, not exactly one: nothing is patched\n", hits.size());
        CloseHandle(h);
        return 1;
    }
    uintptr_t code = hits[0];
    BYTE original[4] = {};
    ReadProcessMemory(h, (LPCVOID)code, original, c->n, nullptr);     // remember what was there
    printf("6. exactly one: %ls+%llX\n", c->exe, (unsigned long long)(code - base));
    if (scan_only) {
        CloseHandle(h);
        return 0;
    }
    printf("F8 patch   End restore and quit\n");

    bool patched = false;
    for (;;) {
        if (WaitForSingleObject(h, 0) == WAIT_OBJECT_0) {           // the process has ended
            printf("%ls has closed. Nothing left to put back. Bye.\n", c->exe);
            break;
        }
        if (pressed(VK_F8)) {
            const BYTE* want = patched ? original : c->patch;
            printf("F8: %ls+%llX", c->exe, (unsigned long long)(code - base));
            print_bytes(patched ? c->patch : original, c->n);
            printf(" ->");
            print_bytes(want, c->n);
            printf("\n");
            if (write_code(h, code, want, c->n)) patched = !patched;
            show_code(h, c->exe, code, base, c->n);
        }
        if (pressed(VK_END)) {                                       // quit, and leave the program as it was
            if (patched && write_code(h, code, original, c->n)) {
                printf("End: original bytes back\n");
                show_code(h, c->exe, code, base, c->n);
            }
            printf("End: bye\n");
            break;
        }
        Sleep(100);
    }
    CloseHandle(h);
    return 0;
}
