// target.cpp: the practice target of episode 9. A tiny console "game" with a player on the heap and one static
// pointer to it, the same shape as the real game. It prints its own addresses, so you can check what your reader finds.
// Game Hacking from Scratch, episode 9. Yours, offline, nothing to break.
//
//   Build (MSVC, 64-bit):   build.bat
//   Run:                    target.exe
//
//   H  take a hit (-10 health)    F  fire (-1 ammo)    R  reload (ammo back to 30)    Q  quit
//
// Then, in a second console:   reader.exe target.exe
// The reader must print the same process id, the same base, the same player and the same values as this screen.
//
// Practice task: the player also has coins (at player+18). Make the reader print them too. This screen shows the
// coins and their address, so you can check your answer.
//
// "target.exe demo" plays a fixed sequence of keys and prints every screen (that is target.out.txt).
#include <conio.h>
#include <cstdio>
#include <cstdlib>
#include <cstring>
#include <windows.h>

struct Player {
    char name[16];   // +00
    int  health;     // +10
    int  ammo;       // +14
    int  coins;      // +18
};

// The static pointer: it lives inside target.exe, at the same offset on every run.
// The player it points to is on the heap: a new address on every run.
Player* g_player = nullptr;

static void draw(bool home) {
    if (home) {
        COORD top = {0, 0};
        SetConsoleCursorPosition(GetStdHandle(STD_OUTPUT_HANDLE), top);
    }
    unsigned long long base = (unsigned long long)GetModuleHandleA(nullptr);
    unsigned long long at = (unsigned long long)&g_player;
    unsigned long long pl = (unsigned long long)g_player;
    printf("  TARGET                      pid %lu\n\n", GetCurrentProcessId());
    printf("  target.exe is loaded at     %llX\n", base);
    printf("  g_player is at              target.exe+%llX\n", at - base);
    printf("  g_player holds (8 bytes)    %016llX\n\n", pl);
    printf("  health  %3d    at player+%llX\n", g_player->health, (unsigned long long)&g_player->health - pl);
    printf("  ammo    %3d    at player+%llX\n", g_player->ammo, (unsigned long long)&g_player->ammo - pl);
    printf("  coins   %3d    at player+%llX\n\n", g_player->coins, (unsigned long long)&g_player->coins - pl);
    printf("  H hit   F fire   R reload   Q quit\n");
}

static bool key(int c) {
    switch (c) {
    case 'h': g_player->health -= 10; break;
    case 'f': if (g_player->ammo > 0) g_player->ammo -= 1; break;
    case 'r': g_player->ammo = 30; break;
    case 'q': return false;
    }
    return true;
}

int main(int argc, char** argv) {
    g_player = new Player{"hero", 100, 30, 250};

    if (argc > 1 && std::strcmp(argv[1], "demo") == 0) {
        draw(false);
        for (const char* k = "hffr"; *k; k++) {
            printf("--- key %c\n", *k);
            key(*k);
            draw(false);
        }
        return 0;
    }

    SetConsoleTitleA("Target");
    system("mode con: cols=48 lines=12");
    for (;;) {
        draw(true);
        if (_kbhit() && !key(_getch() | 0x20)) break;
        Sleep(100);
    }
    delete g_player;
    return 0;
}
