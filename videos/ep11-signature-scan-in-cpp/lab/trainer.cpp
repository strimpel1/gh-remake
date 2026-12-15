#include <cstdio>
#include <cstdint>
#include <string>     // std::string, std::wstring, std::stoul
#include <vector>     // std::vector: an array that can grow while the program runs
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

// job 3: where is the module loaded in that process, and how big is it?
uintptr_t module_base(DWORD pid, const wchar_t* name, DWORD* size)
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
                *size = me.modBaseSize;    // the module's size in memory, in bytes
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

// what the trainer knows about one program: what its code looks like, not where it is
struct Cheat {
    const wchar_t* exe;          // the process's file name
    const wchar_t* signature;    // hex bytes, ?? = any byte (episode 8)
    uint8_t patch[4];            // what to write where the signature starts
    SIZE_T size;                 // how many bytes of patch
};

const Cheat CHEATS[] = {
    // hit()'s subss and the lines after it: 4 NOPs, a hit costs nothing
    { L"findme.exe",
      L"F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 ?? ?? ?? ??",
      { 0x90, 0x90, 0x90, 0x90 }, 4 },
    // dec [eax] and the lea after it: 2 NOPs, no round is taken
    { L"ac_client.exe", L"FF 08 8D 44 24 1C", { 0x90, 0x90 }, 2 },
};

// "F3 0F ?? C8" -> bytes F3 0F 00 C8, mask "xx?x" (x: must match, ?: any byte)
bool parse_signature(const std::wstring& text, std::vector<uint8_t>& bytes, std::string& mask)
{
    size_t i = 0;
    while (i < text.size()) {
        if (text[i] == L' ') { i++; continue; }            // skip the spaces between words
        size_t end = text.find(L' ', i);                    // a word ends at the next space
        if (end == std::wstring::npos) end = text.size();   // ... or at the end of the text
        std::wstring word = text.substr(i, end - i);
        i = end;
        if (word == L"??") {                                // any byte matches here
            bytes.push_back(0);
            mask += '?';
            continue;
        }
        size_t used = 0;
        unsigned long value = 0;
        try {
            value = std::stoul(word, &used, 16);    // base 16: "C8" -> 200
        } catch (...) {                             // no hex digit at all: stoul throws
            used = 0;
        }
        if (word.size() != 2 || used != 2) {
            printf("not a byte: %ls\n", word.c_str());
            return false;
        }
        bytes.push_back((uint8_t)value);
        mask += 'x';
    }
    return !bytes.empty();
}

// every address from start to end in that process where the signature matches
std::vector<uintptr_t> scan(HANDLE h, uintptr_t start, uintptr_t end,
                            const std::vector<uint8_t>& bytes, const std::string& mask)
{
    std::vector<uintptr_t> found;
    uintptr_t addr = start;
    while (addr < end) {
        MEMORY_BASIC_INFORMATION mbi = {};
        if (VirtualQueryEx(h, (LPCVOID)addr, &mbi, sizeof(mbi)) == 0) {
            print_error("VirtualQueryEx");
            break;
        }
        uintptr_t region_end = (uintptr_t)mbi.BaseAddress + mbi.RegionSize;
        if (region_end > end) region_end = end;
        printf("  +%-6llX size %6llX  state %5lX  protect %3lX",
               addr - start, region_end - addr, mbi.State, mbi.Protect);

        bool readable = mbi.State == MEM_COMMIT
                     && !(mbi.Protect & (PAGE_NOACCESS | PAGE_GUARD));
        if (!readable) {
            printf("  skipped\n");
            addr = region_end;
            continue;
        }
        std::vector<uint8_t> buf(region_end - addr);    // room for the whole region
        if (!read(h, addr, buf.data(), buf.size())) {
            addr = region_end;
            continue;
        }
        size_t before = found.size();
        for (size_t i = 0; i + bytes.size() <= buf.size(); i++) {   // every start
            bool match = true;
            for (size_t k = 0; k < bytes.size(); k++) {          // every byte
                if (mask[k] == 'x' && buf[i + k] != bytes[k]) {
                    match = false;
                    break;
                }
            }
            if (match) found.push_back(addr + i);
        }
        printf("  %zu found\n", found.size() - before);
        addr = region_end;
    }
    return found;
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

// n bytes into the target's code: make the page writable, write, old protection back, flush
bool write_code(HANDLE h, uintptr_t at, const BYTE* bytes, SIZE_T n)
{
    DWORD old = 0;
    if (!VirtualProtectEx(h, (LPVOID)at, n, PAGE_EXECUTE_READWRITE, &old)) {
        print_error("VirtualProtectEx");
        return false;
    }
    printf("  protection was %lX, now 40\n", old);
    bool ok = WriteProcessMemory(h, (LPVOID)at, bytes, n, nullptr);
    if (!ok) print_error("WriteProcessMemory");
    DWORD was = 0;
    VirtualProtectEx(h, (LPVOID)at, n, old, &was);     // the old protection back
    printf("  protection back to %lX\n", old);
    FlushInstructionCache(h, (LPCVOID)at, n);          // the CPU may hold the old code
    BYTE now[4] = {};
    read(h, at, now, n);
    printf("  the code now reads");
    for (SIZE_T i = 0; i < n; i++) printf(" %02X", now[i]);
    printf("\n");
    return ok;
}

int wmain(int argc, wchar_t* argv[])
{
    if (argc < 2) {
        printf("usage: trainer.exe findme.exe, or ac_client.exe [\"signature\"]\n");
        return 1;
    }
    const Cheat* c = nullptr;                 // the row for the program on the command line
    for (const Cheat& row : CHEATS)
        if (_wcsicmp(argv[1], row.exe) == 0) c = &row;
    if (c == nullptr) {
        printf("no signature for %ls\n", argv[1]);
        return 1;
    }
    bool scan_only = argc > 2;                // your own signature: scan, patch nothing
    std::vector<uint8_t> bytes;
    std::string mask;
    if (!parse_signature(scan_only ? argv[2] : c->signature, bytes, mask)) return 1;
    for (size_t i = 0; i < bytes.size(); i++) printf("%02X ", bytes[i]);
    printf("\nmask %s, %zu bytes\n", mask.c_str(), bytes.size());

    DWORD pid = find_pid(argv[1]);
    if (pid == 0) {
        printf("%ls is not running\n", argv[1]);
        return 1;
    }
    printf("%ls: process id %lu\n", argv[1], pid);

    DWORD rights = PROCESS_VM_READ                      // ReadProcessMemory
                 | PROCESS_VM_WRITE                     // WriteProcessMemory
                 | PROCESS_VM_OPERATION                 // WriteProcessMemory, VirtualProtectEx
                 | PROCESS_QUERY_LIMITED_INFORMATION    // GetExitCodeProcess
                 | PROCESS_QUERY_INFORMATION;           // VirtualQueryEx
    HANDLE h = OpenProcess(rights, FALSE, pid);
    if (h == nullptr) {
        print_error("OpenProcess");
        return 1;
    }
    printf("opened with rights %lX\n", rights);

    DWORD size = 0;
    uintptr_t base = module_base(pid, argv[1], &size);
    printf("%ls is loaded at %llX, size %lX\n", argv[1], base, size);

    std::vector<uintptr_t> found = scan(h, base, base + size, bytes, mask);
    for (size_t i = 0; i < found.size() && i < 8; i++) printf("  found at +%llX\n", found[i] - base);
    if (found.size() > 8) printf("  ... and %zu more\n", found.size() - 8);
    if (found.size() != 1) {                  // exactly one, or we touch nothing
        printf("%zu results, not exactly one: nothing is patched\n", found.size());
        CloseHandle(h);
        return 1;
    }
    uintptr_t code = found[0];
    printf("exactly one: +%llX\n", code - base);
    if (scan_only) {
        CloseHandle(h);
        return 0;
    }
    BYTE original[4] = {};
    read(h, code, original, c->size);         // what is there now, to put it back on End

    printf("F8 NOP   End: put it back and quit\n");
    bool patched = false;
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

        if (pressed(VK_F8)) {
            if (!patched) {
                printf("F8: NOP\n");
                patched = write_code(h, code, c->patch, c->size);
            } else {
                printf("F8: original bytes back\n");
                patched = !write_code(h, code, original, c->size);
            }
        }
        if (pressed(VK_END)) {
            if (patched) {
                printf("End: original bytes back\n");
                write_code(h, code, original, c->size);
            }
            printf("End: bye\n");
            break;
        }
        Sleep(100);
    }
    CloseHandle(h);
}
