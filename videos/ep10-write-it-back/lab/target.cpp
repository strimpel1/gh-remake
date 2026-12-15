// target.cpp: the practice target of episode 10. Episode 9's target, with two changes:
//   1. it redraws its screen ten times a second, so you see at once what your trainer writes;
//   2. firing goes through a small function, fire(), whose code takes the round. Target prints where that code
//      is and what its two bytes are right now, so you can check every byte your trainer changes.
// Game Hacking from Scratch, episode 10. Yours, offline, nothing to break.
//
//   Build:  build.bat (MSVC, 64-bit, /Od), or paste it into episode 9's target project in Visual Studio.
//   Keys:   H take a hit (-10 health)   F fire (-1 ammo)   R reload (ammo back to 30)   Q quit
//
// "target.exe demo" presses H, F, F, R by itself and prints every screen (that is target.out.txt).
#include <cstdio>
#include <cstdint>
#include <cstring>
#include <conio.h>
#include <Windows.h>

struct Player {
    char name[16];   // +0
    int health;      // +10
    int ammo;        // +14
    int coins;       // +18
};

Player* g_player = nullptr;   // a global: it lives inside target.exe

// The one function that takes a round, like the game's dec [eax]. Built with /Od its middle is
// mov eax,[rax+14] (read the ammo), dec eax (FF C8), mov [rcx+14],eax (write it back).
__declspec(noinline) void fire(Player* p)
{
    p->ammo -= 1;
}

// Where fire()'s dec eax is: the first FF C8 in its first 64 bytes. (A Visual Studio Debug build calls
// functions through a jump table: E9 and a distance. Follow it to the real code first.)
unsigned char* find_dec()
{
    unsigned char* code = (unsigned char*)&fire;
    if (code[0] == 0xE9) code += 5 + *(int32_t*)(code + 1);
    for (int i = 0; i < 63; i++)
        if (code[i] == 0xFF && code[i + 1] == 0xC8) return code + i;
    return nullptr;
}

void draw(bool home, unsigned char* dec)
{
    if (home) {
        COORD top = {0, 0};
        SetConsoleCursorPosition(GetStdHandle(STD_OUTPUT_HANDLE), top);
    }
    uintptr_t base = (uintptr_t)GetModuleHandleW(nullptr);
    uintptr_t at = (uintptr_t)&g_player;
    uintptr_t holds = (uintptr_t)g_player;
    printf("pid %lu\n", GetCurrentProcessId());
    printf("target.exe is loaded at %llX\n", base);
    printf("g_player is at target.exe+%llX\n", at - base);
    printf("g_player holds %llX\n\n", holds);
    printf("health %3d   ammo %3d   coins %3d\n\n", g_player->health, g_player->ammo, g_player->coins);
    printf("fire()'s dec eax is at target.exe+%llX\n", (uintptr_t)dec - base);
    printf("its 2 bytes now: %02X %02X\n\n", dec[0], dec[1]);
    printf("H hit   F fire   R reload   Q quit\n");
}

bool key(char k)
{
    if (k == 'h') g_player->health -= 10;
    if (k == 'f' && g_player->ammo > 0) fire(g_player);
    if (k == 'r') g_player->ammo = 30;
    return k != 'q';
}

int main(int argc, char* argv[])
{
    g_player = new Player{ "hero", 100, 30, 250 };   // on the heap
    unsigned char* dec = find_dec();
    if (dec == nullptr) {
        printf("fire() has no FF C8 in this build: build it with build.bat (/Od)\n");
        return 1;
    }
    if (argc > 1 && strcmp(argv[1], "demo") == 0) {
        draw(false, dec);
        for (const char* k = "hffr"; *k; k++) {
            printf("--- key %c\n", *k);
            key(*k);
            draw(false, dec);
        }
        return 0;
    }
    SetConsoleTitleW(L"Target");
    for (;;) {
        draw(true, dec);
        if (_kbhit() && !key((char)(_getch() | 0x20))) break;
        Sleep(100);
    }
    delete g_player;
}
