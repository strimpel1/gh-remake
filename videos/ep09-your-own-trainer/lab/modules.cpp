// modules.cpp: why the reader asks for TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32.
// Game Hacking from Scratch, episode 9. It lists the modules of one process twice: with SNAPMODULE only, then with
// SNAPMODULE32 as well, and counts them. Built 64-bit (build.bat), pointed at a 32-bit process such as AssaultCube.
//
//   modules.exe <process id>        (the reader prints the process id on its first line)
#include <windows.h>
#include <tlhelp32.h>
#include <cstdio>
#include <cstdlib>
#include <cwchar>

static void list(DWORD pid, DWORD flags, const char* name) {
    HANDLE snap = CreateToolhelp32Snapshot(flags, pid);
    if (snap == INVALID_HANDLE_VALUE) {
        printf("%s: CreateToolhelp32Snapshot failed, error %lu\n", name, GetLastError());
        return;
    }
    MODULEENTRY32W me = {};
    me.dwSize = sizeof(me);
    int n = 0;
    bool sdl = false;
    printf("%s\n", name);
    if (Module32FirstW(snap, &me)) {
        do {
            if (n < 2) printf("  %-14ls %p\n", me.szModule, me.modBaseAddr);
            if (_wcsicmp(me.szModule, L"SDL2.dll") == 0) {
                printf("  %-14ls %p\n", me.szModule, me.modBaseAddr);
                sdl = true;
            }
            n++;
        } while (Module32NextW(snap, &me));
    }
    CloseHandle(snap);
    printf("  %d modules%s\n\n", n, sdl ? "" : ", no SDL2.dll");
}

int main(int argc, char** argv) {
    if (argc < 2) {
        printf("usage: modules.exe <process id>\n");
        return 1;
    }
    DWORD pid = strtoul(argv[1], nullptr, 10);
    list(pid, TH32CS_SNAPMODULE, "TH32CS_SNAPMODULE");
    list(pid, TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32, "TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32");
    return 0;
}
