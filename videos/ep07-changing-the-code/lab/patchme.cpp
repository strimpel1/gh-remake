// patchme.cpp: a tiny console "match" to practise changing code on. Yours, offline, nothing to break.
// Game Hacking from Scratch, episode 7.   Build (MSVC):  cl /Od /EHsc patchme.cpp     Run:  patchme.exe
//
//   F  everyone fires one round: you and both bots, all through the same function fire()
//   R  everyone reloads
//   Q  quit
//
// Your tasks, with Cheat Engine attached to patchme.exe:
//   1. Find your ammo (an exact value scan), then "Find out what writes to this address" and press F.
//   2. Show that instruction in the disassembler and "Replace with code that does nothing". Press F:
//      nobody loses ammo any more, the bots included. Restore the original code from the code list.
//   3. Tools > Auto Assemble, Template > Cheat Table framework code, Template > Code injection.
//      In newmem, compare the register that holds the player with the pointer printed on the first
//      line of the screen, and skip the write only when they are equal.
//   Answer key: with your script ticked, F leaves "you" where it is while both bots keep counting down.
//
// "patchme.exe demo" plays a fixed sequence of keys and prints every screen (that is patchme.out.txt).
#include <conio.h>
#include <cstdio>
#include <cstring>
#include <windows.h>

struct Player {
    int id;
    int health;
    volatile int ammo;     // volatile = always read it from memory again, so an outside change shows up
    int shots;
};

Player* local_player;      // a global that points at YOUR player, like the game's player pointer

// One function for every player. It does not know, or care, who p is.
__declspec(noinline) static void fire(Player* p) {
    if (p->ammo <= 0) return;
    p->ammo = p->ammo - 1;          // the write you are looking for
    p->shots = p->shots + 1;
}

static void draw(Player** all, int n, bool home) {
    if (home) {
        COORD top = {0, 0};
        SetConsoleCursorPosition(GetStdHandle(STD_OUTPUT_HANDLE), top);
    }
    unsigned long long off = (unsigned long long)((char*)&local_player - (char*)GetModuleHandleA(nullptr));
    printf("  PATCH ME           pointer to your player: patchme.exe+%llX\n\n", off);
    for (int i = 0; i < n; i++)
        printf("  %-6s ammo %-4d shots fired %-4d\n", all[i] == local_player ? "you" : (i == 1 ? "bot 1" : "bot 2"),
               all[i]->ammo, all[i]->shots);
    printf("\n  F fire   R reload   Q quit\n");
}

static bool key(Player** all, int n, int c) {
    switch (c) {
    case 'f': for (int i = 0; i < n; i++) fire(all[i]); break;
    case 'r': all[0]->ammo = 20; all[1]->ammo = 30; all[2]->ammo = 25; break;
    case 'q': return false;
    }
    return true;
}

int main(int argc, char** argv) {
    // on the heap: new addresses on every run
    Player* all[3] = {new Player{1, 100, 20, 0}, new Player{2, 100, 30, 0}, new Player{3, 100, 25, 0}};
    local_player = all[0];

    if (argc > 1 && std::strcmp(argv[1], "demo") == 0) {
        const char* keys = "fffr";
        draw(all, 3, false);
        for (const char* k = keys; *k; k++) {
            printf("\n> %c\n", *k);
            key(all, 3, *k);
            draw(all, 3, false);
        }
        return 0;
    }

    system("cls");
    for (;;) {
        draw(all, 3, true);
        int c = _getch();
        if (c >= 'A' && c <= 'Z') c += 32;
        if (!key(all, 3, c)) break;
    }
    return 0;
}
