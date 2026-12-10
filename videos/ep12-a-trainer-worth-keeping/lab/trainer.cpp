// trainer.cpp: a trainer you can leave running. Episode 11's trainer, restructured: a Process class owns the handle,
// read<T> and write<T> do the reads and writes, a Patch puts the original bytes back in its destructor, and closing the
// console window restores the program too. Game Hacking from Scratch, episode 12. Our own target.exe and AssaultCube
// offline only.
//
//   Build (MSVC, 64-bit):   build.bat
//
//   trainer.exe target.exe      episode 10's practice target (start it first)
//   trainer.exe ac_client.exe   AssaultCube 1.3.0.2, single player, offline
//
// Hotkeys, read with GetAsyncKeyState (episode 10), so they work while the game has the focus. The status line at the
// bottom of the console shows every one of them. End, or closing this window, puts every byte back.
#include <windows.h>
#include <tlhelp32.h>
#include <atomic>
#include <cctype>
#include <cstdarg>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <memory>
#include <sstream>
#include <string>
#include <vector>
#pragma comment(lib, "user32")    // GetAsyncKeyState lives in user32.dll

// ---- what the trainer knows: no code address, only pointer chains and signatures ----
struct Cheat {
    int key;                    // its hotkey
    const char* name;           // its name on the status line
    int count;                  // a freeze: the chain, chain[0] from the module base, then one offset per read
    uintptr_t chain[4];
    const char* signature;      // a patch: what the code looks like (?? = any byte), and what goes there
    BYTE bytes[4];
    size_t n;
};

struct Game {
    const wchar_t* exe;
    bool ptr32;                 // true: a 32-bit game, its pointers are 4 bytes (uint32_t)
    Cheat cheats[3];
    int ncheats;
};

const Game GAMES[] = {
    {L"target.exe", false, {
        {VK_F6, "health", 2, {0x25B80, 0x10}},                                  // [target.exe+25B80]+10
        {VK_F7, "ammo", 2, {0x25B80, 0x14}},                                    // [target.exe+25B80]+14
        {VK_F8, "NOP", 0, {}, "FF C8 48 8B 4C 24 08 89 41 14", {0x90, 0x90}, 2},   // fire(): dec eax
     }, 3},
    {L"ac_client.exe", true, {
        {VK_F7, "ammo", 4, {0x17E0A8, 0x364, 0x14, 0x0}},                      // [[[ac_client.exe+17E0A8]+364]+14]
        {VK_F8, "NOP", 0, {}, "FF 08 8D 44 24 1C", {0x90, 0x90}, 2},        // dec [eax], episode 8's six bytes
     }, 2},
};

// ---- messages: to the console, and to trainer.log ----
// After the window's X, Microsoft's documentation warns that console functions may not work reliably, so from then
// on the trainer writes only to trainer.log.
std::atomic<bool> g_quit{false};       // set by the console handler: leave the loop
std::atomic<bool> g_closing{false};    // the console is going away: do not print to it
FILE* g_log = nullptr;

void say(const char* fmt, ...) {
    char line[256];
    va_list a;
    va_start(a, fmt);
    vsnprintf(line, sizeof(line), fmt, a);
    va_end(a);
    if (!g_closing) printf("\r%-59s\r%s\n", "", line);        // wipe the status line, then the message
    if (g_log) { fprintf(g_log, "%s\n", line); fflush(g_log); }
}

void fail(const char* what) {
    DWORD err = GetLastError();
    char text[256] = "";
    FormatMessageA(FORMAT_MESSAGE_FROM_SYSTEM | FORMAT_MESSAGE_IGNORE_INSERTS, nullptr, err, 0,
                   text, sizeof(text), nullptr);
    text[strcspn(text, "\r\n")] = 0;
    say("%s failed: error %lu, %s", what, err, text);
}

// ---- the Process: owns the handle (RAII). Opened in the constructor, closed in the destructor ----
class Process {
public:
    Process(DWORD pid, DWORD rights) : h(OpenProcess(rights, FALSE, pid)) {}
    ~Process() {
        if (h) CloseHandle(h);                                  // whatever way we leave, the handle is closed
    }
    Process(const Process&) = delete;                           // one owner: no copy, no second CloseHandle
    Process& operator=(const Process&) = delete;

    bool ok() const { return h != nullptr; }
    bool alive() const { return WaitForSingleObject(h, 0) == WAIT_TIMEOUT; }    // SYNCHRONIZE

    // One read or write of any type T: sizeof(T) bytes. read<uint32_t> for the game's pointers.
    template <typename T> bool read(uintptr_t at, T& value) const {
        return ReadProcessMemory(h, (LPCVOID)at, &value, sizeof(T), nullptr) != 0;
    }
    template <typename T> bool write(uintptr_t at, const T& value) const {
        return WriteProcessMemory(h, (LPVOID)at, &value, sizeof(T), nullptr) != 0;
    }
    bool read_bytes(uintptr_t at, BYTE* out, size_t n) const {
        return ReadProcessMemory(h, (LPCVOID)at, out, n, nullptr) != 0;
    }
    // Episode 10: make the page writable, write, put the old protection back, flush.
    bool write_code(uintptr_t at, const BYTE* bytes, size_t n) const {
        DWORD old = 0;
        if (!VirtualProtectEx(h, (LPVOID)at, n, PAGE_EXECUTE_READWRITE, &old)) {
            fail("VirtualProtectEx");
            return false;
        }
        bool ok = WriteProcessMemory(h, (LPVOID)at, bytes, n, nullptr) != 0;
        if (!ok) fail("WriteProcessMemory");
        DWORD was = 0;
        VirtualProtectEx(h, (LPVOID)at, n, old, &was);
        FlushInstructionCache(h, (LPCVOID)at, n);
        return ok;
    }
    HANDLE handle() const { return h; }

private:
    HANDLE h;
};

// ---- a Patch: remembers the original bytes, and puts them back in its destructor ----
std::string hex(const BYTE* b, size_t n) {
    std::string s;
    char t[4];
    for (size_t i = 0; i < n; i++) { snprintf(t, sizeof(t), i ? " %02X" : "%02X", b[i]); s += t; }
    return s;
}

class Patch {
public:
    Patch(const Process& p, uintptr_t at, uintptr_t base, const BYTE* bytes, size_t n)
        : p(p), at(at), base(base), n(n) {
        memcpy(want, bytes, n);
        p.read_bytes(at, original, n);                          // remember what the code looks like now
    }
    ~Patch() { off(); }                                          // however run() is left, this puts the bytes back
    Patch(const Patch&) = delete;
    Patch& operator=(const Patch&) = delete;

    bool on() {
        if (!active && p.write_code(at, want, n)) active = true;
        return active;
    }
    void off() {
        if (!active) return;
        active = false;
        if (!p.alive()) { say("  +%llX: the process has ended, nothing to put back", rel()); return; }
        if (p.write_code(at, original, n)) {
            BYTE now[4] = {};
            p.read_bytes(at, now, n);
            say("  +%llX: original bytes back, reads %s", rel(), hex(now, n).c_str());
        }
    }
    bool is_on() const { return active; }
    unsigned long long rel() const { return at - base; }
    std::string old_bytes() const { return hex(original, n); }

private:
    const Process& p;
    uintptr_t at, base;
    size_t n;
    BYTE want[4] = {}, original[4] = {};
    bool active = false;
};

// ---- episode 9: the process and its module ----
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

// ---- episode 10: the chain, walked fresh every time ----
// Ptr is uint32_t for the 32-bit game, uint64_t for target.exe: exactly as wide as their pointers.
template <typename Ptr>
uintptr_t walk(const Process& p, uintptr_t base, const Cheat& c) {
    uintptr_t addr = base + c.chain[0];
    for (int i = 1; i < c.count; i++) {
        Ptr next = 0;                                           // 4 bytes or 8: read<Ptr> reads sizeof(Ptr)
        if (!p.read(addr, next) || next == 0) return 0;         // one read per pair of brackets
        addr = (uintptr_t)next + c.chain[i];
    }
    return addr;
}

// The chain as text, one pair of brackets per read: [[[ac_client.exe+17E0A8]+364]+14]
std::string chain_text(const Game& g, const Cheat& c) {
    char t[64];
    snprintf(t, sizeof(t), "%ls+%llX]", g.exe, (unsigned long long)c.chain[0]);
    std::string s = std::string(c.count - 1, '[') + t;
    for (int i = 1; i < c.count; i++) {
        if (i + 1 == c.count && c.chain[i] == 0) break;          // a last +0 changes nothing
        snprintf(t, sizeof(t), i + 1 < c.count ? "+%llX]" : "+%llX", (unsigned long long)c.chain[i]);
        s += t;
    }
    return s;
}

// ---- episode 11: the signature scan, region by region ----
struct Signature {
    std::vector<BYTE> bytes;
    std::vector<bool> known;
};

bool parse(const char* text, Signature& sig) {
    std::istringstream words(text);
    std::string w;
    while (words >> w) {
        if (w == "??") {
            sig.bytes.push_back(0);
            sig.known.push_back(false);
        } else if (w.size() == 2 && isxdigit((unsigned char)w[0]) && isxdigit((unsigned char)w[1])) {
            sig.bytes.push_back((BYTE)strtoul(w.c_str(), nullptr, 16));
            sig.known.push_back(true);
        } else {
            return false;
        }
    }
    return !sig.bytes.empty();
}

std::vector<uintptr_t> scan(const Process& p, uintptr_t base, size_t size, const Signature& sig) {
    std::vector<uintptr_t> hits;
    uintptr_t addr = base, end = base + size;
    while (addr < end) {
        MEMORY_BASIC_INFORMATION mbi = {};
        if (VirtualQueryEx(p.handle(), (LPCVOID)addr, &mbi, sizeof(mbi)) == 0) break;
        uintptr_t stop = (uintptr_t)mbi.BaseAddress + mbi.RegionSize;
        if (stop > end) stop = end;
        if (mbi.State == MEM_COMMIT && !(mbi.Protect & (PAGE_NOACCESS | PAGE_EXECUTE | PAGE_GUARD))) {
            std::vector<BYTE> buf(stop - addr);
            if (p.read_bytes(addr, buf.data(), buf.size()))
                for (size_t i = 0; i + sig.bytes.size() <= buf.size(); i++) {
                    bool match = true;
                    for (size_t k = 0; k < sig.bytes.size() && match; k++)
                        match = !sig.known[k] || buf[i + k] == sig.bytes[k];
                    if (match) hits.push_back(addr + i);
                }
        }
        addr = stop;
    }
    return hits;
}

// ---- one cheat at run time ----
struct Toggle {
    const Cheat* c;
    bool on = false;
    bool usable = true;                 // false: its signature was not found, it switched itself off
    int held = 0;                       // a freeze: the value it holds
    std::unique_ptr<Patch> patch;       // a patch: owns the original bytes
};

const char* key_name(int vk) {
    switch (vk) {
    case VK_F6: return "F6";
    case VK_F7: return "F7";
    case VK_F8: return "F8";
    }
    return "?";
}

// The status line: every cheat, its hotkey and its state, redrawn in place at the bottom of the console.
void status(const std::vector<Toggle>& ts) {
    if (g_closing) return;
    std::string s;
    for (const Toggle& t : ts)
        s += std::string(key_name(t.c->key)) + " " + t.c->name + ": "
           + (!t.usable ? "not found" : t.on ? "ON" : "off") + "  ";
    s += "End: quit";
    printf("\r%-59s", s.c_str());
}

bool pressed(int vk) {
    static bool down[256];
    bool now = (GetAsyncKeyState(vk) & 0x8000) != 0;
    bool hit = now && !down[vk];
    down[vk] = now;
    return hit;
}

int run(const Game& g) {
    DWORD pid = find_pid(g.exe);
    if (pid == 0) {
        say("%ls is not running", g.exe);
        return 1;
    }
    Process proc(pid, PROCESS_VM_READ                // read<T>, the chains, the scan, the bytes read back
                    | PROCESS_VM_WRITE               // write<T>, WriteProcessMemory
                    | PROCESS_VM_OPERATION           // WriteProcessMemory and VirtualProtectEx
                    | PROCESS_QUERY_INFORMATION      // VirtualQueryEx, for the scan
                    | SYNCHRONIZE);                  // WaitForSingleObject: has it closed?
    if (!proc.ok()) {
        fail("OpenProcess");
        return 1;
    }
    uintptr_t base = 0;
    size_t size = 0;
    if (!find_module(pid, g.exe, base, size)) {
        say("%ls is not in the module list of process %lu", g.exe, pid);
        return 1;
    }
    say("%ls: process %lu, loaded at %llX", g.exe, pid, (unsigned long long)base);
    say("opened: VM_READ VM_WRITE VM_OPERATION");
    say("        QUERY_INFORMATION SYNCHRONIZE");

    // Declared after proc, so destroyed before it: every Patch puts its bytes back while the handle is still open.
    std::vector<Toggle> ts;
    for (int i = 0; i < g.ncheats; i++) {
        Toggle t;
        t.c = &g.cheats[i];
        if (t.c->signature) {                                    // a patch: find its code first
            Signature sig;
            std::vector<uintptr_t> hits;
            if (parse(t.c->signature, sig)) hits = scan(proc, base, size, sig);
            if (hits.size() == 1) {
                t.patch = std::make_unique<Patch>(proc, hits[0], base, t.c->bytes, t.c->n);
                say("%s %s: found at +%llX, saved %s", key_name(t.c->key), t.c->name, t.patch->rel(),
                    t.patch->old_bytes().c_str());
            } else {                                             // not exactly one: this cheat switches itself off
                t.usable = false;
                say("%s %s: signature found %zu times, not 1", key_name(t.c->key), t.c->name, hits.size());
                say("  switched off: %s", t.c->signature);
            }
        } else {
            say("%s %s: freeze %s", key_name(t.c->key), t.c->name, chain_text(g, *t.c).c_str());
        }
        ts.push_back(std::move(t));
    }
    say("End or closing this window: every byte goes back");
    status(ts);

    while (!g_quit) {
        if (!proc.alive()) {
            say("%ls has closed", g.exe);
            break;
        }
        for (Toggle& t : ts) {
            if (pressed(t.c->key)) {
                if (!t.usable) {
                    say("%s %s: not found, stays off", key_name(t.c->key), t.c->name);
                } else if (t.patch) {
                    if (t.patch->is_on()) {
                        say("%s %s: off", key_name(t.c->key), t.c->name);
                        t.patch->off();
                    } else if (t.patch->on()) {
                        BYTE now[4] = {};
                        proc.read_bytes(base + t.patch->rel(), now, t.c->n);
                        say("%s %s: ON, +%llX reads %s", key_name(t.c->key), t.c->name, t.patch->rel(),
                            hex(now, t.c->n).c_str());
                    }
                    t.on = t.patch->is_on();
                } else {
                    uintptr_t at = g.ptr32 ? walk<uint32_t>(proc, base, *t.c) : walk<uint64_t>(proc, base, *t.c);
                    if (!t.on && at && proc.read(at, t.held)) {
                        t.on = true;
                        say("%s %s: ON, holding %d", key_name(t.c->key), t.c->name, t.held);
                    } else if (t.on) {
                        t.on = false;
                        say("%s %s: off", key_name(t.c->key), t.c->name);
                    }
                }
                status(ts);
            }
            if (t.on && !t.patch) {                              // a freeze: write the held value back
                uintptr_t at = g.ptr32 ? walk<uint32_t>(proc, base, *t.c) : walk<uint64_t>(proc, base, *t.c);
                int now = 0;
                if (at && proc.read(at, now) && now != t.held) proc.write(at, t.held);
            }
        }
        if (pressed(VK_END)) {
            say("End: putting everything back");
            break;
        }
        Sleep(100);
    }
    return 0;
}   // here ts is destroyed (each Patch puts its bytes back), then proc (CloseHandle)

// ---- the console's X, Ctrl+C, Ctrl+Break: Windows calls this on a thread of its own ----
HANDLE g_done = nullptr;

BOOL WINAPI on_console_event(DWORD type) {
    if (type == CTRL_CLOSE_EVENT) g_closing = true;             // the window is going: log file only
    say(type == CTRL_CLOSE_EVENT ? "the window is closing" : "Ctrl+C");
    g_quit = true;                                              // the loop in run() stops,
    WaitForSingleObject(g_done, 4000);                          // and run()'s destructors put the bytes back
    return TRUE;                                                // handled. After a close, Windows ends the process
}

int wmain(int argc, wchar_t** argv) {
    setvbuf(stdout, nullptr, _IONBF, 0);
    const Game* g = nullptr;
    for (const Game& x : GAMES)
        if (argc > 1 && _wcsicmp(argv[1], x.exe) == 0) g = &x;
    if (!g) {
        printf("usage: trainer.exe target.exe   or   trainer.exe ac_client.exe\n");
        return 1;
    }
    g_log = _wfopen(L"trainer.log", L"w");
    g_done = CreateEventW(nullptr, TRUE, FALSE, nullptr);
    SetConsoleCtrlHandler(on_console_event, TRUE);

    int r = run(*g);                                             // everything is put back when run() returns
    say("handle closed. Bye.");
    SetEvent(g_done);                                            // the handler may return now
    if (g_closing) Sleep(INFINITE);                              // after a close, Windows ends the process
    if (g_log) fclose(g_log);
    return r;
}
