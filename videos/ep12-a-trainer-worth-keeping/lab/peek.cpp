// peek.cpp: read a few bytes of another program's module and print them. It changes nothing, so it asks for one
// right only: PROCESS_VM_READ. Game Hacking from Scratch, episode 12: the proof that the trainer put the bytes back.
//
//   Build (MSVC, 64-bit):   build.bat
//   peek.exe ac_client.exe C73EF 6       six bytes at ac_client.exe+C73EF (AssaultCube 1.3.0.2, offline)
//   peek.exe target.exe 100D 2           two bytes at target.exe+100D
#include <windows.h>
#include <tlhelp32.h>
#include <cstdint>
#include <cstdio>
#include <cwchar>

int wmain(int argc, wchar_t** argv) {
    if (argc < 4) {
        printf("usage: peek.exe <exe> <offset in hex> <count>\n");
        return 1;
    }
    unsigned long long off = wcstoull(argv[2], nullptr, 16);
    int n = _wtoi(argv[3]);
    if (n < 1 || n > 64) n = 16;

    // Episode 9: the process id, then the module's base, from a ToolHelp snapshot (no handle needed for these).
    DWORD pid = 0;
    HANDLE snap = CreateToolhelp32Snapshot(TH32CS_SNAPPROCESS, 0);
    PROCESSENTRY32W pe = {sizeof(pe)};
    for (BOOL ok = Process32FirstW(snap, &pe); ok; ok = Process32NextW(snap, &pe))
        if (_wcsicmp(pe.szExeFile, argv[1]) == 0) { pid = pe.th32ProcessID; break; }
    CloseHandle(snap);
    if (!pid) {
        printf("%ls is not running\n", argv[1]);
        return 1;
    }
    uintptr_t base = 0;
    snap = CreateToolhelp32Snapshot(TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32, pid);
    MODULEENTRY32W me = {sizeof(me)};
    for (BOOL ok = Module32FirstW(snap, &me); ok; ok = Module32NextW(snap, &me))
        if (_wcsicmp(me.szModule, argv[1]) == 0) { base = (uintptr_t)me.modBaseAddr; break; }
    CloseHandle(snap);

    HANDLE h = OpenProcess(PROCESS_VM_READ, FALSE, pid);         // read only: peek writes nothing
    BYTE b[64] = {};
    if (!h || !base || !ReadProcessMemory(h, (LPCVOID)(base + off), b, n, nullptr)) {
        printf("could not read %ls+%llX: error %lu\n", argv[1], off, GetLastError());
        return 1;
    }
    printf("%ls+%llX:", argv[1], off);
    for (int i = 0; i < n; i++) printf(" %02X", b[i]);
    printf("\n");
    CloseHandle(h);
    return 0;
}
