#include <cstdio>
#include <cstdint>
#include <conio.h>
#include <Windows.h>

struct Player {
    char name[16];   // +0
    int health;      // +10
    int ammo;        // +14
    int coins;       // +18
};

Player* g_player = nullptr;   // a global: it lives inside target.exe

int main()
{
    g_player = new Player{ "hero", 100, 30, 250 };   // on the heap

    uintptr_t base = (uintptr_t)GetModuleHandleW(nullptr);
    uintptr_t at = (uintptr_t)&g_player;
    uintptr_t holds = (uintptr_t)g_player;
    printf("pid %lu\n", GetCurrentProcessId());
    printf("target.exe is loaded at %llX\n", base);
    printf("g_player is at target.exe+%llX\n", at - base);
    printf("g_player holds %llX\n\n", holds);

    char key = 0;
    while (key != 'q') {
        printf("health %d   ammo %d   coins %d\n",
               g_player->health, g_player->ammo, g_player->coins);
        key = _getch();
        if (key == 'h') g_player->health -= 10;
        if (key == 'f') g_player->ammo -= 1;
    }
    delete g_player;
}