// target.cpp: the practice target of episodes 10 and 12. Episode 12 uses episode 10's file as it is: only this comment
// changed. Firing goes through a small function, fire(), whose code takes the round, so a trainer can freeze the value
// from a loop or change the code. It prints its own addresses and its own code bytes, so you can check everything your
// trainer does, and see whether it put the bytes back.
// Game Hacking from Scratch, episodes 10 and 12. Yours, offline, nothing to break.
//
//   Build (MSVC, 64-bit):   build.bat
//   Run:                    target.exe
//
//   H  take a hit (-10 health)    F  fire (-1 ammo)    R  reload (ammo back to 30)    Q  quit
//
// Then, in a second console:   trainer.exe target.exe
//
// "target.exe demo" plays a fixed sequence of keys and prints every screen.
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

// The static pointer: it lives inside target.exe, at the same offset on every run of this build.
Player* g_player = nullptr;

// The one function that takes a round, like the game's "dec [eax]". Built with /Od, its middle is
// "mov eax,[rax+14]" (read the ammo), "dec eax" (bytes FF C8), "mov [rcx+14],eax" (write it back).
__declspec(noinline) void fire(Player* p) {
    p->ammo--;
}

// Where fire()'s "dec eax" is: the only FF C8 in its first 32 bytes.
static unsigned char* find_dec() {
    unsigned char* code = (unsigned char*)&fire;
    for (int i = 0; i < 31; i++)
        if (code[i] == 0xFF && code[i + 1] == 0xC8) return code + i;
    return nullptr;
}

static void draw(bool home, unsigned char* dec) {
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
    // Our own code, read live: the trainer's patch shows up here.
    printf("  fire()'s dec eax is at      target.exe+%llX\n", (unsigned long long)dec - base);
    printf("  the 2 bytes there now       %02X %02X\n\n", dec[0], dec[1]);
    printf("  H hit   F fire   R reload   Q quit\n");
}

static bool key(int c) {
    switch (c) {
    case 'h': g_player->health -= 10; break;
    case 'f': if (g_player->ammo > 0) fire(g_player); break;
    case 'r': g_player->ammo = 30; break;
    case 'q': return false;
    }
    return true;
}

int main(int argc, char** argv) {
    g_player = new Player{"hero", 100, 30, 250};
    unsigned char* dec = find_dec();
    if (!dec) {
        printf("fire() has no FF C8 in this build: build it with build.bat (/Od)\n");
        return 1;
    }

    if (argc > 1 && std::strcmp(argv[1], "demo") == 0) {
        draw(false, dec);
        for (const char* k = "hffr"; *k; k++) {
            printf("--- key %c\n", *k);
            key(*k);
            draw(false, dec);
        }
        return 0;
    }

    SetConsoleTitleA("Target");
    system("mode con: cols=48 lines=16");
    for (;;) {
        draw(true, dec);
        if (_kbhit() && !key(_getch() | 0x20)) break;
        Sleep(100);
    }
    delete g_player;
    return 0;
}
