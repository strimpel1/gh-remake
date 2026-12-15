// scan_all.cpp: practice level 2 of episode 11, one possible answer. Game Hacking from Scratch.
// The episode's trainer searched one module. This searches the whole process: every committed, readable region
// between the lowest and the highest address an application can use. Where are those? GetSystemInfo fills a
// SYSTEM_INFO (header sysinfoapi.h, include windows.h; library Kernel32.lib), and its lpMinimumApplicationAddress
// and lpMaximumApplicationAddress members say it. Scan only: nothing is written.
//
//   scan_all.exe findme.exe "F3 0F 5C C8 ?? ??"
//   scan_all.exe ac_client.exe "FF 08"
#include <windows.h>
#include <tlhelp32.h>
#include <cstdio>
#include <cstdint>      // uint8_t, uintptr_t: integers with an exact size
#include <string>       // std::string, std::wstring, std::stoul
#include <vector>       // std::vector: an array that can grow while the program runs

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

uintptr_t module_base(DWORD pid, const wchar_t* name, DWORD* size) {
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32, pid);
    if (snap == INVALID_HANDLE_VALUE) return 0;
    MODULEENTRY32W me = {};
    me.dwSize = sizeof(me);
    uintptr_t base = 0;
    if (Module32FirstW(snap, &me)) {
        do {
            if (_wcsicmp(me.szModule, name) == 0) {
                base = (uintptr_t)me.modBaseAddr;
                *size = me.modBaseSize;             // the module's size in memory, in bytes
                break;
            }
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

// "F3 0F ?? C8" -> bytes F3 0F 00 C8 and mask "xx?x" (x: must match, ?: any byte)
bool parse_signature(const std::wstring& text,
                     std::vector<uint8_t>& bytes, std::string& mask) {
    size_t i = 0;
    while (i < text.size()) {
        if (text[i] == L' ') { i++; continue; }            // skip the spaces between words
        size_t end = text.find(L' ', i);                    // a word ends at the next space
        if (end == std::wstring::npos) end = text.size();   // ... or at the end of the text
        std::wstring word = text.substr(i, end - i);
        i = end;
        if (word == L"??") {                                // a wildcard: any byte matches
            bytes.push_back(0);
            mask += '?';
            continue;
        }
        size_t used = 0;
        unsigned long value = 0;
        try {
            value = std::stoul(word, &used, 16);    // base 16: "C8" -> 200
        } catch (...) {                         // no hex digit at all: stoul throws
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

// Every address from start to end in the other process where the signature matches. Quiet: one line per
// region that holds a match (its Type: 1000000 MEM_IMAGE, 40000 MEM_MAPPED, 20000 MEM_PRIVATE).
std::vector<uintptr_t> scan(HANDLE h, uintptr_t start, uintptr_t end,
                            const std::vector<uint8_t>& bytes, const std::string& mask) {
    std::vector<uintptr_t> found;
    size_t regions = 0;                             // readable regions searched
    uintptr_t addr = start;
    while (addr < end) {
        MEMORY_BASIC_INFORMATION mbi = {};
        if (VirtualQueryEx(h, (LPCVOID)addr, &mbi, sizeof(mbi)) == 0) {
            fail("VirtualQueryEx");
            break;
        }
        uintptr_t region_end = (uintptr_t)mbi.BaseAddress + mbi.RegionSize;
        if (region_end > end) region_end = end;

        bool readable = mbi.State == MEM_COMMIT
                     && !(mbi.Protect & (PAGE_NOACCESS | PAGE_GUARD));
        if (!readable) {
            addr = region_end;
            continue;
        }
        std::vector<uint8_t> buf(region_end - addr);    // room for the whole region
        if (!ReadProcessMemory(h, (LPCVOID)addr, buf.data(), buf.size(), nullptr)) {
            fail("ReadProcessMemory");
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
        if (found.size() > before)
            printf("  region %llX, size %llX, type %lX: %zu found\n", (unsigned long long)mbi.BaseAddress,
                   (unsigned long long)mbi.RegionSize, mbi.Type, found.size() - before);
        regions++;
        addr = region_end;
    }
    printf("%zu readable regions searched\n", regions);
    return found;
}

int wmain(int argc, wchar_t** argv) {
    if (argc < 3) {
        printf("usage: scan_all.exe program.exe \"signature\"\n");
        return 1;
    }
    std::vector<uint8_t> bytes;
    std::string mask;
    if (!parse_signature(argv[2], bytes, mask)) return 1;
    DWORD pid = find_pid(argv[1]);
    if (pid == 0) {
        printf("%ls is not running\n", argv[1]);
        return 1;
    }
    HANDLE h = OpenProcess(PROCESS_VM_READ | PROCESS_QUERY_INFORMATION, FALSE, pid);    // reading only
    if (h == nullptr) {
        fail("OpenProcess");
        return 1;
    }
    SYSTEM_INFO si = {};
    GetSystemInfo(&si);                             // [out]: fills si, returns nothing
    uintptr_t lo = (uintptr_t)si.lpMinimumApplicationAddress;
    uintptr_t hi = (uintptr_t)si.lpMaximumApplicationAddress;
    printf("application memory: %llX to %llX\n", (unsigned long long)lo, (unsigned long long)hi);

    DWORD size = 0;
    uintptr_t base = module_base(pid, argv[1], &size);
    std::vector<uintptr_t> found = scan(h, lo, hi, bytes, mask);
    size_t in_module = 0;
    for (uintptr_t a : found)
        if (a >= base && a < base + size) in_module++;
    printf("%zu found in the whole process, %zu of them inside %ls\n", found.size(), in_module, argv[1]);
    CloseHandle(h);
    return 0;
}
