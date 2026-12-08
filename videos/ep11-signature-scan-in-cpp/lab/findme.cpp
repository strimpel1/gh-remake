// findme.cpp: one tiny console "game", built twice, to practise signatures on. Yours, offline, nothing to break.
// Game Hacking from Scratch, episode 8.
//
//   Build both versions (MSVC, 64-bit):   build.bat (episode 11 lab)
//       build1\findme.exe    the game as it shipped
//       build2\findme.exe    the same game after an "update": one new function (rest) and one new key
//   Run:  build1\findme.exe      or      build2\findme.exe
//
//   H  take a hit       health = health - damage * armor      (damage is 25, armor starts at 1.0)
//   S  sprint           energy = energy - cost * effort       (cost is 10, effort starts at 1.0)
//   E  rest             only in build 2: health goes up by 5
//   Q  quit
//
// Your tasks, with Cheat Engine attached to findme.exe:
//   1. Find the health (Float). "Find out what writes to this address", press H. In the disassembler, the line
//      with mulss shows where the multiplier lives. Add that address as a Float and set it to 0.5: a hit costs 12.5.
//   2. Note the address of the subss line in build 1, then look at the same address in build 2. Different code.
//   3. Write an array of bytes that finds the subss of hit() in BOTH builds, exactly once (Value Type: Array of
//      byte, Writable unticked). Then do the same for the subss of sprint().
//   Answer key: "findme.exe answer" prints where both instructions really are in that build. Your scan must return
//   one result, and its address must be the one printed.
//
// "findme.exe demo" plays a fixed sequence of keys and prints every screen (that is findme_build1.out.txt and
// findme_build2.out.txt).
#include <conio.h>
#include <cstdio>
#include <cstring>
#include <windows.h>

#ifndef BUILD
#define BUILD 1
#endif

struct Player {
    int   id;
    float health;      // offset 4
    float energy;      // offset 8
};

// volatile = always read the value from memory again, so a change made from outside shows up.
volatile float armor = 1.0f;       // the multiplier of every hit
volatile float effort = 1.0f;      // the multiplier of every sprint
volatile int hits_taken = 0;
volatile int sprints = 0;

#if BUILD == 2
// The "update": one new function. It sits in front of hit(), so everything after it moves.
__declspec(noinline) static void rest(Player* p, float amount) {
    p->health = p->health + amount;
    if (p->health > 100.0f) p->health = 100.0f;
}
#endif

__declspec(noinline) static void hit(Player* p, float damage) {
    p->health = p->health - damage * armor;       // the line this episode is about
    hits_taken = hits_taken + 1;
}

__declspec(noinline) static void sprint(Player* p, float cost) {
    p->energy = p->energy - cost * effort;
    sprints = sprints + 1;
}

static void draw(const Player* p, bool home) {
    if (home) {
        COORD top = {0, 0};
        SetConsoleCursorPosition(GetStdHandle(STD_OUTPUT_HANDLE), top);
    }
    printf("  FIND ME            build %d\n\n", BUILD);
    printf("  health   %-10.2f hits taken %-6d\n", p->health, (int)hits_taken);
    printf("  energy   %-10.2f sprints    %-6d\n\n", p->energy, (int)sprints);
#if BUILD == 2
    printf("  H hit (25)   S sprint (10)   E rest   Q quit\n");
#else
    printf("  H hit (25)   S sprint (10)   Q quit\n");
#endif
}

static bool key(Player* p, int c) {
    switch (c) {
    case 'h': hit(p, 25.0f); break;
    case 's': sprint(p, 10.0f); break;
#if BUILD == 2
    case 'e': rest(p, 5.0f); break;
#endif
    case 'q': return false;
    }
    return true;
}

// The answer key: where is the first subss (F3 0F 5C) inside a function, as module+offset?
static unsigned long long subss_in(void (*fn)(Player*, float)) {
    const unsigned char* c = (const unsigned char*)fn;
    for (int i = 0; i < 200; i++)
        if (c[i] == 0xF3 && c[i + 1] == 0x0F && c[i + 2] == 0x5C)
            return (unsigned long long)(c + i - (const unsigned char*)GetModuleHandleA(nullptr));
    return 0;
}

int main(int argc, char** argv) {
    Player* player = new Player{1, 100.0f, 100.0f};     // on the heap: a new address on every run

    if (argc > 1 && std::strcmp(argv[1], "answer") == 0) {
        printf("build %d\n", BUILD);
        printf("the subss of hit():    findme.exe+%llX\n", subss_in(hit));
        printf("the subss of sprint(): findme.exe+%llX\n", subss_in(sprint));
        return 0;
    }
    if (argc > 1 && std::strcmp(argv[1], "demo") == 0) {
        draw(player, false);
        for (const char* k = BUILD == 2 ? "hhse" : "hhs"; *k; k++) {
            printf("--- key %c\n", *k);
            key(player, *k);
            draw(player, false);
        }
        return 0;
    }

    SetConsoleTitleA("Find Me");
    system("mode con: cols=52 lines=8");
    for (;;) {
        draw(player, true);
        if (_kbhit() && !key(player, _getch() | 0x20)) break;
        Sleep(100);
    }
    delete player;
    return 0;
}
