"""Game Hacking from Scratch, episode 9: Read a Game's Memory From Your Own C++ Program (the first episode of Arc 3).

Long-form YouTube episode. Every screenshot and recording is real: lab/reader.cpp (built 64-bit with lab/build.bat) run
in a plain console against lab/target.cpp (the practice target of this episode) and against AssaultCube 1.3.0.2 (open
source, single player, offline). The capture session is lab/ep09_cap.py in the repo's lab folder; prep_clips.py cuts
the recordings. All numbers come from that session and from lab/*.out.txt.   Run: python build.py
"""
import re
import sys
from pathlib import Path

from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from kit import Scene, Shot, bar, build, card, cells, fit_clip, tag, term, tile, txt  # noqa: E402,F401

A = Path(__file__).resolve().parent / "assets"
LAB = Path(__file__).resolve().parent / "lab"
M = 20                              # console shots and clips have a 20 px margin (prep_clips.py)
CON = (756, 864)                    # a console clip: 46 columns x 24 rows, 16 x 36 px per character, plus the margin
TGT = (788, 432)                    # target.exe's console clip
GAME = (1580, 890)                  # the game without its title bar
DIMC = "#6A9188"
ACC = "#E8490F"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def hi(s):
    return f'<span class="hi">{s}</span>'


def dimc(s):
    return f'<span class="dimc">{s}</span>'


def src(a, b):
    """Lines a..b (1-based, inclusive) of the real reader.cpp, as plain text. Runs of spaces before a // comment are
    trimmed to two (the cards say so); nothing else changes."""
    lines = (LAB / "reader.cpp").read_text(encoding="utf-8").splitlines()[a - 1:b]
    return [re.sub(r"(\S)\s{3,}//", r"\1  //", ln) for ln in lines]


class Code:
    """A code card from plain lines: comments dimmed, lines in `hot` highlighted. mark() finds a word's column."""

    def __init__(self, x, y, w, lines, fs=30, lh=1.42, hot=(), id="@p-o"):
        self.x, self.y, self.w, self.lines, self.fs, self.lh, self.hot, self.id = x, y, w, lines, fs, lh, hot, id

    def html(self):
        out = []
        for i, ln in enumerate(self.lines):
            code, sep, cmt = ln.partition("//")
            h = esc(code) + (dimc(esc(sep + cmt)) if sep else "")
            out.append(hi(h) if i in self.hot else h)
        return term(self.id, self.x, self.y, self.w, out, fs=self.fs, lh=self.lh)

    def mark(self, id, i, word, k=0, pad=6):
        ln, c0 = self.lines[i], -1
        for _ in range(k + 1):
            c0 = ln.index(word, c0 + 1)
        cw, rh = self.fs * 0.6, round(self.fs * self.lh)
        left, top = self.x + 8 + 34 + c0 * cw, self.y + 8 + 26 + i * rh
        return (f'      <div id="{id}" class="{{p}}-mark" style="left: {left - pad:.0f}px; top: {top - pad + 2}px; '
                f'width: {len(word) * cw + 2 * pad:.0f}px; height: {rh + 2 * pad - 4}px"></div>\n')

    def width(self):
        return 8 * 2 + 34 * 2 + max(len(l) for l in self.lines) * self.fs * 0.6


def shot(id, name, x, y, w, crop=None):
    return Shot(id, A / f"shots/{name}.png", x, y, w, crop=crop)


def con(id, name, x, y, w, r0, r1, cols=46):
    """Rows r0..r1 of a console screenshot (row r spans y = 36r .. 36r+36), `cols` columns wide plus the margin."""
    iw = Image.open(A / f"shots/{name}.png").width
    return shot(id, name, x, y, w, (0, 36 * r0, min(M + 16 * cols + 12, iw), 36 * (r1 - r0 + 1)))


def cm(s, id, row, c0, n, pad=4):
    """A highlight on console text: row, first column, number of columns."""
    return s.mark(id, M + 16 * c0 - 2, 36 * row, 16 * n + 6, 36, pad=pad)


def clip(id, name, x, y, w, crop, size, start=0.0):
    """A recording in a frame: returns (Shot for marks, media function for Scene)."""
    s = Shot(id, A / f"clips/{name}.mp4", x, y, w, crop=crop, size=size)

    def media(dur):
        p = fit_clip(A / f"clips/{name}.mp4", dur, start)
        s.path, s.src = p, f"assets/clips/{p.name}"
        return s.video(0, dur)
    return s, media


def both(*media):
    return lambda dur: "".join(m(dur) for m in media)


# ---- code cards: the real reader.cpp (lines picked by number; a shortened card says so) ----
FIND = src(20, 32)
OPEN = src(131, 136)
BASE = src(36, 49)
READ = src(59, 65)
FAIL = src(51, 57)
# line 55 is 125 characters: the card shortens it, and says so
FAIL[4] = "    FormatMessageA(FORMAT_MESSAGE_FROM_SYSTEM | ..., nullptr, err, 0, text, sizeof(text), nullptr);"
FAIL[0] = "// What went wrong: GetLastError's number, and Windows' own words for it. (line 55 shortened)"
TARGET_SHORT = ["// reader.cpp, watch_target(), shortened: the if/return around each read cut",
                "uintptr_t player = 0;                          // 8 bytes",
                "int health = 0, ammo = 0;",
                "read(h, base + offset, &player, sizeof(player));   // the player",
                "read(h, player + 0x10, &health, sizeof(health));   // health",
                "read(h, player + 0x14, &ammo, sizeof(ammo));       // ammo",
                "if (health != last_health || ammo != last_ammo)",
                '    printf("  health %3d   ammo %3d\\n", health, ammo);',
                "Sleep(100);                                    // and again"]
GAME_SHORT = ["// reader.cpp, watch_game(), shortened: the if/return and the printing cut",
              "typedef uintptr_t gameptr;     // copied from the target: 8 bytes",
              "",
              "gameptr player = 0, weapon = 0, mag_at = 0;",
              "int health = 0, mag = 0;",
              "read(h, base + 0x17E0A8, &player, sizeof(player));  // the player",
              "read(h, player + 0xEC, &health, sizeof(health));    // health",
              "read(h, player + 0x364, &weapon, sizeof(weapon));   // the weapon",
              "read(h, weapon + 0x14, &mag_at, sizeof(mag_at));    // where the magazine is",
              "read(h, mag_at, &mag, sizeof(mag));                 // the magazine"]
TYPEDEF = src(84, 89)
STRUCT = ["// target.cpp (shortened)",
          "struct Player {",
          "    char name[16];   // +00",
          "    int  health;     // +10",
          "    int  ammo;       // +14",
          "    int  coins;      // +18",
          "};",
          "",
          "Player* g_player = nullptr;",
          "// static: inside target.exe",
          'g_player = new Player{"hero", 100, 30, 250};',
          "// the player: on the heap"]

C_FIND = Code(80, 160, 1760, FIND, 30, 1.42)
C_OPEN = Code(80, 160, 1760, OPEN, 28, 1.45)
C_BASE = Code(80, 160, 1760, BASE, 29, 1.38)
C_READ = Code(80, 170, 1760, READ, 32, 1.45)
C_TARGET = Code(80, 160, 1760, TARGET_SHORT, 32, 1.45)
C_GAME = Code(80, 150, 1760, GAME_SHORT, 29, 1.42, hot=(1,))
C_FAIL = Code(80, 160, 1760, FAIL, 28, 1.42)
C_TYPEDEF = Code(80, 180, 1760, TYPEDEF, 29, 1.5, hot=(4,))
C_STRUCT = Code(1000, 175, 840, STRUCT, 28, 1.42, hot=(8,))
for _c in (C_FIND, C_OPEN, C_BASE, C_READ, C_TARGET, C_GAME, C_FAIL, C_TYPEDEF, C_STRUCT):
    assert _c.width() <= _c.w, (_c.lines[0], _c.width(), _c.w)

# ---- recordings ----
cold_g, cold_gm = clip("@p-g", "cold_game", 80, 175, 1150, None, GAME)
cold_k, cold_km = clip("@p-k", "cold_con", 1270, 175, 570, (0, 0, 756, 864), CON)
live_g, live_gm = clip("@p-g", "live_game", 80, 175, 1150, None, GAME)
live_k, live_km = clip("@p-k", "live_con", 1270, 175, 570, (0, 0, 756, 864), CON)
tl_t, tl_tm = clip("@p-t2", "tlive_target", 80, 220, 860, None, TGT)
tl_k, tl_km = clip("@p-k", "tlive_con", 1000, 220, 840, (0, 0, 756, 360), CON)

# ---- stills ----
t_fresh = shot("@p-s", "t_fresh", 80, 175, 880)
t_before = shot("@p-s2", "t_before", 80, 220, 860)
r_target = con("@p-k", "r_target", 1000, 220, 840, 1, 6)
modules = con("@p-k", "g_modules", 80, 175, 1000, 1, 11, cols=40)
mistake = con("@p-k", "g_mistake", 80, 175, 1080, 1, 9, cols=42)
mistake_err = con("@p-k", "g_mistake", 80, 600, 1080, 7, 9, cols=42)
g_reader = con("@p-k", "g_reader", 80, 175, 1000, 1, 8, cols=40)
notrun = con("@p-k", "e_notrunning", 80, 230, 860, 1, 3, cols=36)
wrongname = con("@p-k2", "e_wrongname", 980, 230, 860, 1, 3, cols=36)
closed = con("@p-k", "g_closed", 80, 175, 1240, 1, 12, cols=46)
build_s = con("@p-k", "p_build", 80, 180, 560, 1, 5, cols=18)
gframe = shot("@p-g", "g_frame", 980, 300, 860)
title_s = shot("@p-ti", "r_title", 80, 700, 900, (0, 0, 738, 44))


CH = Code(80, 520, 1760, ["read 1: [400000+17E0A8] = [57E0A8] = 007F6208"], 34, 1.55)   # geometry of the chain card's first line


def chain_row(y):
    """Episode 6's chain, with this run's real values (reader.exe, process 32092)."""
    return (card("@p-c0", 80, y, 470, 120, "ac_client.exe+17E0A8", 34, "on") + txt("@p-v0", 80, y + 135, "holds 007F6208", "m", fs=34)
            + bar("@p-b0", 550, y + 54, 50, 12)
            + card("@p-c1", 600, y, 360, 120, "player", 50) + txt("@p-v1", 600, y + 135, "+364 holds 007E5140", "m", fs=34)
            + bar("@p-b1", 960, y + 54, 50, 12)
            + card("@p-c2", 1010, y, 360, 120, "weapon", 50) + txt("@p-v2", 1010, y + 135, "+14 holds 007F6348", "m", fs=34)
            + bar("@p-b2", 1370, y + 54, 50, 12)
            + tile("@p-c3", 1420, y - 10, 300, 140, "20", 90) + txt("@p-v3", 1420, y + 150, "the magazine", "m", fs=34))


scenes = [
    # ------------------------------------------------------------------ cold open
    Scene("cold", "This is AssaultCube, running offline. And this window is not Cheat Engine. It is a small program I wrote in C plus plus. "
                  "Every round I fire, it reads the magazine straight out of the game's memory, and prints the new count.",
          media=both(cold_gm, cold_km), early=False,
          body=txt("@p-t", 80, 45, "my own program, reading the game", "h", fs=72)
          + tag("@p-a", 1270, 850, "reader.exe: 151 lines of C++", 28)
          + tag("@p-b", 80, 920, "AssaultCube 1.3.0.2, offline. nothing hit me in this run: health stays 100", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-b", 0.5);
    land("#@p-a", <<program>>);
"""),

    Scene("hook", "By the end of this video, you will have written it. Until now, Cheat Engine did this for us. "
                  "Today, your own program does it, with four Windows calls: find the game, open it, find where it is loaded, and read.",
          body=txt("@p-t", 190, 90, "no Cheat Engine this time", "h", fs=84)
          + card("@p-a", 190, 260, 760, 130, "Cheat Engine", 60, "soft").replace("<div ", "<div data-layout-allow-occlusion ", 1)
          + bar("@p-a1", 170, 320, 800, 12).replace("<div ", "<div data-layout-allow-occlusion ", 1)
          + txt("@p-r", 1000, 270, "&rarr;", "h", fs=100)
          + tile("@p-b", 1150, 250, 600, 160, "reader.exe", 70)
          + card("@p-c1", 190, 520, 360, 120, "1 find", 50, "soft") + card("@p-c2", 590, 520, 360, 120, "2 open", 50, "soft")
          + card("@p-c3", 990, 520, 360, 120, "3 base", 50, "soft") + card("@p-c4", 1390, 520, 360, 120, "4 read", 50, "on")
          + txt("@p-d", 190, 720, 'four Windows calls, <span class="@p-acc">in C++</span>', "h", fs=64),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-b", <<written>>);
    land("#@p-a", <<cheat-0.2>>); wipe("#@p-a1", <<us>>, 0.3); blurIn("#@p-r", <<today>>);
    wipe("#@p-d", <<four>>, 0.6);
    land("#@p-c1", <<find>>); land("#@p-c2", <<open>>); land("#@p-c3", <<loaded>>); land("#@p-c4", <<read>>);
"""),

    Scene("title", "This is Game Hacking from Scratch. Episode nine: read a game's memory from your own program.",
          body=txt("@p-s", 192, 250, "GAME HACKING FROM SCRATCH", "m", fs=64)
          + txt("@p-a", 192, 360, "Read a Game's Memory", "h", fs=130) + txt("@p-b", 192, 510, '<span class="@p-acc">From Your Own Program</span>', "h", fs=120)
          + tile("@p-e", 192, 760, 420, 130, "EPISODE 9", 60),
          js="""
    blurIn("#@p-s", <<game>>);
    wipe("#@p-a", <<read-0.3>>, 0.6);
    wipe("#@p-b", <<own-0.4>>, 0.6);
    land("#@p-e", <<episode>>);
"""),

    # ------------------------------------------------------------------ the plan
    Scene("jobs", "Before Cheat Engine showed us a single value, it did four jobs. It found the game in the list of running processes. "
                  "It opened it. It found where the game's E X E sits in memory. And it read. Each job is one Windows call, or a pair.",
          body=txt("@p-t", 80, 50, "four jobs, four calls", "h", fs=80)
          + tile("@p-n1", 80, 200, 120, 120, "1", 64) + txt("@p-j1", 240, 225, "find the process", "m", fs=46)
          + card("@p-a1", 860, 205, 980, 110, "CreateToolhelp32Snapshot + Process32FirstW / NextW", 28, "soft")
          + tile("@p-n2", 80, 370, 120, 120, "2", 64) + txt("@p-j2", 240, 395, "open it", "m", fs=46)
          + card("@p-a2", 860, 375, 980, 110, "OpenProcess", 44, "soft")
          + tile("@p-n3", 80, 540, 120, 120, "3", 64) + txt("@p-j3", 240, 565, "where is the EXE?", "m", fs=46)
          + card("@p-a3", 860, 545, 980, 110, "Module32FirstW / NextW", 40, "soft")
          + tile("@p-n4", 80, 710, 120, 120, "4", 64) + txt("@p-j4", 240, 735, "read", "m", fs=46)
          + card("@p-a4", 860, 715, 980, 110, "ReadProcessMemory", 44, "on")
          + txt("@p-e", 80, 900, "all four live in kernel32.dll", "m", fs=36, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-n1", <<found-0.2>>); blurIn("#@p-j1", <<found>>);
    land("#@p-n2", <<opened-0.2>>); blurIn("#@p-j2", <<opened>>);
    land("#@p-n3", <<sits-0.6>>); blurIn("#@p-j3", <<sits-0.4>>);
    land("#@p-n4", <<read-0.3>>); blurIn("#@p-j4", <<read>>);
    each(["#@p-a1", "#@p-a2", "#@p-a3", "#@p-a4"], <<each>>, 0.2); blurIn("#@p-e", <<each>>);
"""),

    Scene("targets", "We do it twice. First on a practice program of my own, Target, where nothing is hidden: it prints its own addresses. "
                     "Then on the game.",
          body=txt("@p-t", 80, 50, "two targets", "h", fs=80)
          + tag("@p-g1", 80, 210, "1. target.exe: my practice program", 34) + shot("@p-s", "t_fresh", 80, 300, 860).html()
          + tag("@p-g2", 980, 210, "2. ac_client.exe: AssaultCube, offline", 34) + gframe.html()
          + txt("@p-e", 80, 820, "exact numbers first, then the real thing", "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-g1", <<first-0.2>>); land("#@p-s", <<practice>>, 1.03, 0.4);
    blurIn("#@p-e", <<hidden>>);
    land("#@p-g2", <<then-0.2>>); land("#@p-g", <<game>>, 1.03, 0.4);
"""),

    Scene("target", "Target has the same shape as the game: a player on the heap, and one static pointer to it, G player. "
                    "Target prints where G player is, target dot E X E plus two five B eight zero, and what it holds: the player's address, eight bytes.",
          body=txt("@p-t", 80, 45, "target.exe tells the truth", "h", fs=72) + t_fresh.html()
          + t_fresh.mark("@p-m1", M + 16 * 1, 36 * 3, 16 * 46, 36, pad=4) + t_fresh.mark("@p-m2", M + 16 * 1, 36 * 4, 16 * 46, 36, pad=4)
          + t_fresh.mark("@p-m3", M + 16 * 1, 36 * 6, 16 * 29, 108, pad=4)
          + C_STRUCT.html()
          + C_STRUCT.mark("@p-m4", 8, "Player* g_player")
          + tag("@p-g", 80, 700, "static: the same offset every run of this build", 30)
          + txt("@p-e", 80, 820, 'static pointer &rarr; <span class="@p-acc">player on the heap</span>', "h", fs=56),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-s", 0.3, 1.03, 0.4);
    land("#@p-o", <<shape>>, 1.03, 0.4);
    land("#@p-m3", <<heap>>, 1.05);
    wipe("#@p-e", <<static-0.2>>, 0.7);
    land("#@p-m4", <<prints>>, 1.05); land("#@p-m1", <<target#3>>, 1.05); land("#@p-g", <<two>>); land("#@p-m2", <<holds>>, 1.05);
"""),

    # ------------------------------------------------------------------ job 1: find
    Scene("find", "Job one: find the process by its name. Create Toolhelp thirty-two Snapshot takes a snapshot of every running process. "
                  "Process thirty-two First W gives the first entry. Process thirty-two Next W, the next one, until the list runs out.",
          body=txt("@p-t", 80, 40, "1. find the process", "h", fs=72)
          + C_FIND.html()
          + C_FIND.mark("@p-m1", 1, "CreateToolhelp32Snapshot") + C_FIND.mark("@p-m2", 5, "Process32FirstW") + C_FIND.mark("@p-m3", 8, "Process32NextW")
          + txt("@p-e", 80, 900, "reader.cpp, lines 20 to 32: the real file", "m", fs=34, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); blurIn("#@p-e", 1.0);
    land("#@p-m1", <<snapshot>>, 1.05); land("#@p-m2", <<first>>, 1.05); land("#@p-m3", <<next>>, 1.05);
"""),

    Scene("match", "Each entry carries S Z Exe File, the file name, and the process I D. "
                   "We compare the name, ignoring upper and lower case. When it matches, we keep the process I D, and stop.",
          body=txt("@p-t", 80, 40, "compare the file name", "h", fs=72)
          + C_FIND.html()
          + C_FIND.mark("@p-m1", 7, "pe.szExeFile") + C_FIND.mark("@p-m2", 7, "_wcsicmp") + C_FIND.mark("@p-m3", 7, "pid = pe.th32ProcessID")
          + card("@p-a", 80, 840, 860, 100, "_wcsicmp: case does not matter", 34, "soft")
          + card("@p-b", 980, 840, 860, 100, "th32ProcessID = the PID", 38, "on"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4);
    land("#@p-m1", <<file>>, 1.05);
    land("#@p-m2", <<compare>>, 1.05); land("#@p-a", <<ignoring>>);
    land("#@p-m3", <<keep>>, 1.05); land("#@p-b", <<keep+0.2>>);
"""),

    # ------------------------------------------------------------------ job 2: open
    Scene("open", "Job two: open it. Open Process takes the process I D and returns a handle: our ticket into that process. "
                  "The first argument says what the ticket allows. We ask for one right: process V M read. Read memory. That is all.",
          body=txt("@p-t", 80, 40, "2. open it", "h", fs=72)
          + C_OPEN.html()
          + C_OPEN.mark("@p-m1", 0, "OpenProcess") + C_OPEN.mark("@p-m2", 0, "PROCESS_VM_READ") + C_OPEN.mark("@p-m3", 0, "HANDLE h")
          + tile("@p-a", 80, 560, 820, 150, "PROCESS_VM_READ", 60)
          + txt("@p-al", 80, 740, "= read memory. nothing else.", "h", fs=50)
          + card("@p-b", 1000, 560, 840, 150, "HANDLE h = a ticket", 50, "soft")
          + txt("@p-bl", 1000, 740, "every later call takes h", "m", fs=40, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4);
    land("#@p-m1", <<open#2>>, 1.05);
    land("#@p-m3", <<handle>>, 1.05); land("#@p-b", <<ticket>>); blurIn("#@p-bl", <<ticket+0.4>>);
    land("#@p-m2", <<allows-0.5>>, 1.05);
    land("#@p-a", <<right>>); wipe("#@p-al", <<read>>, 0.6);
"""),

    Scene("least", "Ask only for what you use. A handle that can only read cannot change a byte of the game, even by mistake. "
                   "Writing needs other rights: next episode. And the reader runs as the normal user, not as administrator, like Cheat Engine in this series.",
          body=txt("@p-t", 80, 40, "least access", "h", fs=80)
          + card("@p-a", 80, 180, 900, 110, "PROCESS_VM_READ: read", 42, "on") + txt("@p-al", 1020, 205, "what this program does", "m", fs=40)
          + card("@p-b", 80, 320, 900, 110, "PROCESS_VM_WRITE: write", 42, "soft") + txt("@p-bl", 1020, 345, "not asked for: episode 10", "m", fs=40, color=DIMC)
          + card("@p-c", 80, 460, 900, 110, "PROCESS_ALL_ACCESS", 42, "soft") + txt("@p-cl", 1020, 485, "never: more than we use", "m", fs=40, color=DIMC)
          + title_s.html() + tag("@p-g", 80, 790, "no &quot;Administrator:&quot; in the console's title: not elevated", 30)
          + txt("@p-e", 1020, 700, "the game and the reader:<br>the same user", "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<only>>); blurIn("#@p-al", <<use>>);
    land("#@p-b", <<writing-0.2>>); blurIn("#@p-bl", <<next>>);
    land("#@p-c", <<cannot>>); blurIn("#@p-cl", <<mistake>>);
    land("#@p-ti", <<normal-0.2>>, 1.03, 0.4); land("#@p-g", <<administrator>>);
    blurIn("#@p-e", <<user>>);
"""),

    # ------------------------------------------------------------------ job 3: base
    Scene("base", "Job three: where is the E X E loaded? A second snapshot, this time of the modules inside one process: its E X E, and every D L L it loaded. "
                  "Module thirty-two First W, Next W, compare the module's name, and keep mod Base Addr: the base address.",
          body=txt("@p-t", 80, 40, "3. where is it loaded?", "h", fs=72)
          + C_BASE.html()
          + C_BASE.mark("@p-m1", 1, "TH32CS_SNAPMODULE | TH32CS_SNAPMODULE32") + C_BASE.mark("@p-m2", 6, "Module32FirstW")
          + C_BASE.mark("@p-m3", 8, "_wcsicmp(me.szModule, name)") + C_BASE.mark("@p-m4", 8, "me.modBaseAddr")
          + C_BASE.mark("@p-m5", 1, "pid")
          + card("@p-a", 1100, 820, 740, 90, "its EXE + every DLL", 38, "soft")
          + txt("@p-e", 80, 920, "reader.cpp, lines 36 to 49", "m", fs=34, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); blurIn("#@p-e", 1.0);
    land("#@p-m1", <<second>>, 1.03); land("#@p-m5", <<one>>, 1.1); land("#@p-a", <<every>>);
    land("#@p-m2", <<thirty-two>>, 1.05); land("#@p-m3", <<compare>>, 1.05); land("#@p-m4", <<mod>>, 1.05);
"""),

    Scene("snap32", "Notice the two flags. Our reader is sixty-four bit; the game is thirty-two bit. "
                    "With snap module alone, a sixty-four bit reader sees seven modules of the game, and S D L two, a D L L the game loaded, is missing. "
                    "Add snap module thirty-two: ninety-five.",
          body=txt("@p-t", 80, 40, "why SNAPMODULE32?", "h", fs=72) + modules.html()
          + cm(modules, "@p-m1", 2, 0, 17) + cm(modules, "@p-m2", 5, 2, 9) + cm(modules, "@p-m6", 5, 13, 11)
          + cm(modules, "@p-m3", 7, 0, 39) + cm(modules, "@p-m4", 10, 2, 32) + cm(modules, "@p-m5", 11, 2, 10)
          + card("@p-a", 1150, 180, 690, 110, "reader.exe: 64-bit", 44, "soft") + card("@p-b", 1150, 310, 690, 110, "ac_client.exe: 32-bit", 44, "on")
          + tile("@p-c", 1150, 480, 330, 140, "7", 80) + tile("@p-d", 1510, 480, 330, 140, "95", 80)
          + txt("@p-cl", 1150, 640, "SNAPMODULE", "m", fs=34) + txt("@p-dl", 1510, 640, "+ SNAPMODULE32", "m", fs=34)
          + txt("@p-sl", 1150, 740, "SDL2.dll: only with SNAPMODULE32", "m", fs=34, color=ACC)
          + tag("@p-g", 80, 920, "modules.exe, a small test in the lab folder, run on the game", 30),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4); land("#@p-g", 0.8);
    land("#@p-a", <<sixty-four-0.2>>); land("#@p-b", <<thirty-two-0.2>>);
    land("#@p-m1", <<alone-0.4>>, 1.05); land("#@p-m2", <<seven-0.2>>, 1.05); land("#@p-c", <<seven>>); blurIn("#@p-cl", <<seven>>);
    land("#@p-m6", <<s>>, 1.05); blurIn("#@p-sl", <<missing>>);
    land("#@p-m3", <<add>>, 1.05); land("#@p-m4", <<add+0.4>>, 1.05); land("#@p-m5", <<ninety-five-0.3>>, 1.05); land("#@p-d", <<ninety-five>>); blurIn("#@p-dl", <<ninety-five>>);
"""),

    Scene("whybase", "Why look the base up at all? An offset only means something next to a base, and Windows can load a program at a different base: "
                     "the same Target, after a rebuild, got another one. AssaultCube has no dynamic base, episode four: it always sits at four zero zero zero zero zero.",
          body=txt("@p-t", 80, 40, "base + offset", "h", fs=80)
          + term("@p-o", 80, 190, 1200, ["target.exe is loaded at     " + hi("7FF711E90000"), dimc("  (the capture run, process 40608)"),
                                         "target.exe is loaded at     " + hi("7FF61C5C0000"), dimc("  (target.out.txt, after a rebuild)")], fs=34, lh=1.5)
          + card("@p-a", 1330, 200, 510, 110, "+25B80", 54, "on") + txt("@p-al", 1330, 325, "the same in both", "m", fs=36, color=DIMC)
          + card("@p-b", 80, 560, 760, 120, "ac_client.exe: 400000", 46, "soft") + txt("@p-bl", 80, 700, "no dynamic base (episode 4)", "m", fs=40, color=DIMC)
          + txt("@p-e", 80, 820, 'the reader <span class="@p-acc">asks every time</span>', "h", fs=64),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<offset>>); blurIn("#@p-al", <<offset+0.4>>);
    land("#@p-o", <<different-0.3>>, 1.02, 0.4);
    land("#@p-b", <<assaultcube-0.2>>); blurIn("#@p-bl", <<dynamic>>);
    wipe("#@p-e", <<always>>, 0.6);
"""),

    # ------------------------------------------------------------------ job 4: read, on the target
    Scene("rpm", "Job four: Read Process Memory. Give it the handle, an address in the other process, a variable in ours, and a size in bytes. "
                 "It copies those bytes across. If it cannot, it returns false, and then we ask why.",
          body=txt("@p-t", 80, 40, "4. read", "h", fs=80)
          + C_READ.html()
          + C_READ.mark("@p-m1", 2, "ReadProcessMemory") + C_READ.mark("@p-m2", 2, "h,") + C_READ.mark("@p-m3", 2, "(LPCVOID)addr")
          + C_READ.mark("@p-m4", 2, "out") + C_READ.mark("@p-m5", 2, "n,")
          + card("@p-a", 80, 620, 400, 100, "h: the handle", 36, "soft") + card("@p-b", 510, 620, 420, 100, "addr: theirs", 36, "soft")
          + card("@p-c", 960, 620, 400, 100, "out: ours", 36, "soft") + card("@p-d", 1390, 620, 450, 100, "n: how many bytes", 34, "soft")
          + txt("@p-e", 80, 790, 'false? <span class="@p-acc">ask why</span> (fail() prints the reason)', "h", fs=54),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4);
    land("#@p-m1", <<read>>, 1.05);
    land("#@p-m2", <<handle>>, 1.1); land("#@p-a", <<handle>>);
    land("#@p-m3", <<address>>, 1.05); land("#@p-b", <<address>>);
    land("#@p-m4", <<variable>>, 1.1); land("#@p-c", <<variable>>);
    land("#@p-m5", <<size>>, 1.1); land("#@p-d", <<size>>);
    wipe("#@p-e", <<false>>, 0.7);
"""),

    Scene("wtarget", "For Target: read eight bytes at the base plus two five B eight zero. That is the player. "
                     "Then four bytes at player plus one zero, the health, and at plus one four, the ammo. "
                     "Ten times a second, printing a line whenever something changed.",
          body=txt("@p-t", 80, 40, "reading the target", "h", fs=72)
          + C_TARGET.html()
          + C_TARGET.mark("@p-m1", 3, "base + offset") + C_TARGET.mark("@p-m2", 4, "player + 0x10") + C_TARGET.mark("@p-m3", 5, "player + 0x14")
          + C_TARGET.mark("@p-m4", 8, "Sleep(100)")
          + card("@p-a", 80, 790, 540, 110, "[base+25B80] = player", 36, "on")
          + card("@p-b", 650, 790, 540, 110, "player+10 = health", 36, "soft") + card("@p-c", 1220, 790, 540, 110, "player+14 = ammo", 36, "soft"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4);
    land("#@p-m1", <<eight>>, 1.05); land("#@p-a", <<player>>);
    land("#@p-m2", <<four>>, 1.05); land("#@p-b", <<health>>);
    land("#@p-m3", <<ammo-0.4>>, 1.05); land("#@p-c", <<ammo>>);
    land("#@p-m4", <<ten>>, 1.05);
"""),

    Scene("runtarget", "I start Target, then the reader, with the name target dot E X E. Process I D four zero six zero eight: the same as Target says. "
                       "The same base. The same player. Health one hundred, ammo thirty.",
          body=txt("@p-t", 80, 40, "the reader against the target", "h", fs=70)
          + tag("@p-g1", 80, 150, "target.exe", 32) + t_before.html() + tag("@p-g2", 1000, 150, "reader.exe target.exe", 32) + r_target.html()
          + t_before.mark("@p-a1", M + 16 * 30, 0, 16 * 9, 36) + cm(r_target, "@p-b1", 2, 26, 5)
          + t_before.mark("@p-a2", M + 16 * 30, 72, 16 * 12, 36) + cm(r_target, "@p-b2", 4, 27, 12)
          + t_before.mark("@p-a3", M + 16 * 30, 144, 16 * 16, 36) + cm(r_target, "@p-b3", 5, 21, 16)
          + t_before.mark("@p-a4", M + 16 * 2, 216, 16 * 12, 72) + cm(r_target, "@p-b4", 6, 2, 21)
          + txt("@p-e", 80, 820, 'every number <span class="@p-acc">matches</span>', "h", fs=64),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-g1", 0.3); land("#@p-s2", 0.4, 1.02, 0.4);
    land("#@p-g2", <<reader-0.2>>); land("#@p-k", <<reader>>, 1.02, 0.4);
    land("#@p-b1", <<four-0.2>>, 1.05); land("#@p-a1", <<same-0.2>>, 1.05);
    land("#@p-a2", <<base-0.3>>, 1.05); land("#@p-b2", <<base-0.2>>, 1.05);
    land("#@p-a3", <<player-0.3>>, 1.05); land("#@p-b3", <<player-0.2>>, 1.05);
    land("#@p-a4", <<health>>, 1.05); land("#@p-b4", <<health>>, 1.05);
    wipe("#@p-e", <<thirty>>, 0.6);
"""),

    Scene("livetarget", "Now I press H in Target, and the reader prints the new health a moment later: ninety. "
                        "F, and F again: twenty-nine, twenty-eight. One program is reading the other one's memory.",
          media=both(tl_tm, tl_km), early=False,
          body=txt("@p-t", 80, 40, "two programs, one memory", "h", fs=72)
          + tag("@p-g1", 80, 150, "target.exe", 32) + tag("@p-g2", 1000, 150, "reader.exe", 32)
          + card("@p-a", 80, 760, 380, 110, "H: 100 &rarr; 90", 40, "soft") + card("@p-b", 490, 760, 380, 110, "F, F: 29, 28", 40, "soft")
          + txt("@p-e", 80, 910, "reader.exe only reads: target.exe changes its own values", "m", fs=34, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g1", 0.3); land("#@p-g2", 0.4);
    land("#@p-a", <<ninety>>); land("#@p-b", <<twenty-eight>>);
    blurIn("#@p-e", <<one-0.3>>);
"""),

    Scene("ptr8", "Why is the player read into a U int pointer T? Target is a sixty-four bit program, so its pointers are eight bytes. "
                  "Our reader is sixty-four bit too, and U int pointer T is eight bytes. Same size. It fits.",
          body=txt("@p-t", 80, 50, "the target's pointer: 8 bytes", "h", fs=72)
          + cells("@p-x", 80, 220, ["00", "00", "01", "35", "E7", "94", "EF", "B0"], size=180, gap=24, on=(4, 5, 6, 7))
          + txt("@p-a", 80, 440, "g_player holds 00000135E794EFB0", "m", fs=44)
          + card("@p-b", 80, 590, 860, 120, "target.exe: 64-bit", 50, "soft") + card("@p-c", 980, 590, 860, 120, "uintptr_t: 8 bytes", 50, "on")
          + txt("@p-e", 80, 780, 'same size: <span class="@p-acc">it fits</span>', "h", fs=72),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    each(".c-@p-x", <<pointer-0.2>>, 0.08); blurIn("#@p-a", <<eight>>);
    land("#@p-b", <<target>>); land("#@p-c", <<pointer#2>>);
    wipe("#@p-e", <<same-0.2>>, 0.6);
"""),

    # ------------------------------------------------------------------ the game
    Scene("togame", "Now the game. I copy the target's code, change the name to A C client dot E X E, and the offsets to the ones from episode six: "
                    "the player at plus one seven E zero A eight, the health at plus E C, and the magazine through the weapon. And I leave U int pointer T as it was.",
          body=txt("@p-t", 80, 40, "the same code, pointed at the game", "h", fs=68)
          + C_GAME.html()
          + C_GAME.mark("@p-m1", 5, "base + 0x17E0A8") + C_GAME.mark("@p-m2", 6, "player + 0xEC")
          + C_GAME.mark("@p-m3", 7, "player + 0x364") + C_GAME.mark("@p-m4", 8, "weapon + 0x14")
          + card("@p-n", 1240, 650, 600, 90, "name: ac_client.exe", 36, "on")
          + tag("@p-g", 80, 770, "build.bat builds this version on purpose: reader_mistake.exe", 30)
          + txt("@p-e", 80, 860, "episode 6: [[[ac_client.exe+17E0A8]+364]+14]", "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4);
    land("#@p-n", <<name>>); blurIn("#@p-e", <<offsets>>);
    land("#@p-m1", <<player>>, 1.05); land("#@p-m2", <<health>>, 1.05);
    land("#@p-m3", <<magazine>>, 1.05); land("#@p-m4", <<weapon>>, 1.05);
    land("#@p-g", <<leave>>);
"""),

    Scene("mistake", "Run it. The first line looks right: the player, seven F six two zero eight, with zeros in front. "
                     "The second does not: seven E five one four zero, twice in a row. And the next read fails.",
          body=txt("@p-t", 80, 40, "reader_mistake.exe ac_client.exe", "h", fs=66) + mistake.html()
          + cm(mistake, "@p-m1", 5, 25, 16) + cm(mistake, "@p-m2", 6, 25, 16) + cm(mistake, "@p-m3", 7, 0, 35)
          + card("@p-a", 1210, 380, 630, 110, "007F6208: the player", 36, "soft")
          + card("@p-b", 1210, 520, 630, 110, "007E5140, twice", 40, "on")
          + txt("@p-e", 80, 880, "the same game process, 32092, as every game shot in this episode", "m", fs=32, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4); blurIn("#@p-e", 1.0);
    land("#@p-m1", <<first>>, 1.05); land("#@p-a", <<player>>);
    land("#@p-m2", <<second>>, 1.05); land("#@p-b", <<twice>>);
    land("#@p-m3", <<fails-0.4>>, 1.03);
"""),

    Scene("glued", "AssaultCube is thirty-two bit: its pointers are four bytes. An eight-byte variable takes the pointer, and the four bytes after it. "
                   "After the player pointer, those happen to be zero: the first read looked right, by luck. "
                   "After the weapon pointer, the next four bytes hold the weapon again. Glued together: an address that does not exist.",
          body=txt("@p-t", 80, 40, "4 bytes of pointer + 4 bytes of whatever is next", "h", fs=58)
          + txt("@p-l1", 80, 180, "ac_client.exe+17E0A8, 8 bytes:", "m", fs=38)
          + cells("@p-x", 80, 240, ["08", "62", "7F", "00"], size=150, gap=18, on=(0, 1, 2, 3)) + cells("@p-y", 780, 240, ["00", "00", "00", "00"], size=150, gap=18)
          + txt("@p-ly", 1470, 270, "zero:<br>luck", "m", fs=40, color=DIMC)
          + txt("@p-l2", 80, 460, "player+364, 8 bytes:", "m", fs=38)
          + cells("@p-z", 80, 520, ["40", "51", "7E", "00"], size=150, gap=18, on=(0, 1, 2, 3)) + cells("@p-w", 780, 520, ["40", "51", "7E", "00"], size=150, gap=18)
          + txt("@p-lw", 1470, 530, "player+368:<br>the weapon<br>again", "m", fs=40, color=ACC)
          + txt("@p-e", 80, 740, "= 007E5140007E5140", "h", fs=64)
          + txt("@p-f", 80, 840, "+14 = 7E5140007E5154: nothing lives there", "m", fs=44)
          + tag("@p-g", 80, 920, "bytes read from the game at the moment of that run (lowest byte first)", 28),
          js="""
    wipe("#@p-t", 0.3, 0.6); land("#@p-g", 0.5);
    blurIn("#@p-l1", <<four#1>>); each(".c-@p-x", <<four#1>>, 0.08);
    each(".c-@p-y", <<after-0.2>>, 0.08);
    blurIn("#@p-ly", <<luck-0.6>>);
    blurIn("#@p-l2", <<weapon-0.4>>); each(".c-@p-z", <<weapon-0.2>>, 0.08); each(".c-@p-w", <<again-0.6>>, 0.08); blurIn("#@p-lw", <<again>>);
    wipe("#@p-e", <<glued>>, 0.6); blurIn("#@p-f", <<exist-0.6>>);
"""),

    Scene("lasterror", "So Read Process Memory returned false. Get Last Error says why, as a number: nine nine eight. "
                       "Format Message turns that number into Windows' own words: invalid access to memory location.",
          body=txt("@p-t", 80, 40, "GetLastError: why it failed", "h", fs=72)
          + C_FAIL.html()
          + C_FAIL.mark("@p-m1", 2, "GetLastError()") + C_FAIL.mark("@p-m2", 4, "FormatMessageA")
          + mistake_err.html() + cm(mistake_err, "@p-m3", 7, 26, 9) + cm(mistake_err, "@p-m4", 8, 2, 34)
          + tile("@p-a", 1260, 620, 580, 150, "998", 90) + txt("@p-al", 1260, 790, "ERROR_NOACCESS", "m", fs=40),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-k", 0.5, 1.02, 0.4);
    land("#@p-m1", <<get>>, 1.05); land("#@p-m3", <<number>>, 1.05); land("#@p-a", <<nine>>); blurIn("#@p-al", <<nine+0.8>>);
    land("#@p-m2", <<format>>, 1.05); land("#@p-m4", <<words>>, 1.03);
"""),

    Scene("fix", "The fix is one word. U int thirty-two T: four bytes, exactly the size of the game's pointers. "
                 "The target keeps its U int pointer T, because its pointers really are eight bytes.",
          body=txt("@p-t", 80, 40, "the fix: uint32_t", "h", fs=80)
          + C_TYPEDEF.html()
          + C_TYPEDEF.mark("@p-m1", 4, "uint32_t") + C_TYPEDEF.mark("@p-m2", 2, "uintptr_t")
          + card("@p-a", 80, 560, 860, 130, "game: uint32_t, 4 bytes", 46, "on") + card("@p-b", 980, 560, 860, 130, "target: uintptr_t, 8 bytes", 42, "soft")
          + txt("@p-e", 80, 760, 'the variable is <span class="@p-acc">the size of their pointer</span>,', "h", fs=56)
          + txt("@p-f", 80, 850, "not the size of yours", "h", fs=56),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4);
    land("#@p-m1", <<thirty-two-0.3>>, 1.05); land("#@p-a", <<four>>);
    land("#@p-m2", <<keeps>>, 1.05); land("#@p-b", <<keeps+0.3>>);
    wipe("#@p-e", <<pointers>>, 0.6); wipe("#@p-f", <<pointers+0.8>>, 0.5);
"""),

    Scene("fixedrun", "Run it again. The player: seven F six two zero eight, now in eight digits, four bytes. Then the weapon, and the magazine's address. "
                      "Health one hundred, magazine twenty, exactly what the game shows.",
          body=txt("@p-t", 80, 40, "reader.exe ac_client.exe", "h", fs=72) + g_reader.html()
          + cm(g_reader, "@p-m1", 5, 25, 8) + cm(g_reader, "@p-m2", 6, 25, 8) + cm(g_reader, "@p-m3", 7, 25, 8) + cm(g_reader, "@p-m4", 8, 2, 25)
          + shot("@p-g", "g_hud", 1140, 300, 700, (0, 840, 700, 90)).html()
          + tag("@p-g1", 1140, 220, "the game, same run", 30)
          + txt("@p-e", 1140, 470, "health 100<br>magazine 20", "m", fs=44)
          + card("@p-d", 80, 660, 760, 100, "8 hex digits = 4 bytes", 40, "on"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4);
    land("#@p-m1", <<player>>, 1.05); land("#@p-d", <<digits>>); land("#@p-m2", <<weapon>>, 1.05); land("#@p-m3", <<address>>, 1.05);
    land("#@p-m4", <<health>>, 1.05);
    land("#@p-g1", <<shows-0.6>>); land("#@p-g", <<shows-0.4>>, 1.03, 0.4); blurIn("#@p-e", <<shows>>);
"""),

    Scene("chain", "Three pairs of brackets: three reads, from the inside out. Read one: four zero zero zero zero zero plus one seven E zero A eight holds the player. "
                   "Read two: player plus three six four holds the weapon. Read three: weapon plus one four holds where the magazine is. "
                   "And one last read there: twenty.",
          body=txt("@p-t", 80, 40, "[[[ac_client.exe+17E0A8]+364]+14]", "h", fs=66)
          + chain_row(190)
          + term("@p-o", 80, 520, 1760, ["read 1: [400000+17E0A8] = [57E0A8] = " + hi("007F6208") + "  " + dimc("the player"),
                                         "read 2: [007F6208+364]  = [7F656C] = " + hi("007E5140") + "  " + dimc("the weapon"),
                                         "read 3: [007E5140+14]   = [7E5154] = " + hi("007F6348") + "  " + dimc("the magazine's address"),
                                         "then:   [007F6348]                 = " + hi("20") + "        " + dimc("the magazine")], fs=34, lh=1.55)
          + CH.mark("@p-h0", 0, "[400000+17E0A8]")
          + tag("@p-g", 80, 880, "007F6348 = player+140: the magazine sits inside the player (episode 6)", 30),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-o", <<three-0.2>>, 1.02, 0.4);
    land("#@p-c0", <<one>>); land("#@p-h0", <<plus>>, 1.05); blurIn("#@p-v0", <<player-0.4>>); wipe("#@p-b0", <<player-0.3>>, 0.3); land("#@p-c1", <<player>>);
    tl.fromTo("#@p-o-l1", { opacity: 0 }, { opacity: 1, duration: 0.3 }, <<two-0.2>>); blurIn("#@p-v1", <<weapon-0.4>>); wipe("#@p-b1", <<weapon-0.3>>, 0.3); land("#@p-c2", <<weapon>>);
    tl.fromTo("#@p-o-l2", { opacity: 0 }, { opacity: 1, duration: 0.3 }, <<three#4-0.3>>); blurIn("#@p-v2", <<magazine-0.6>>); wipe("#@p-b2", <<magazine-0.3>>, 0.3);
    land("#@p-g", <<magazine>>);
    tl.fromTo("#@p-o-l3", { opacity: 0 }, { opacity: 1, duration: 0.3 }, <<last>>); land("#@p-c3", <<twenty>>); blurIn("#@p-v3", <<twenty+0.2>>);
"""),

    Scene("live", "Now I play. Every round I fire, the reader prints the new count, a moment after the game. "
                  "Empty, the game reloads, and the reader shows twenty again. Nothing hit me in this run, so the health stays at one hundred.",
          media=both(live_gm, live_km), early=False,
          body=txt("@p-t", 80, 45, "live, while I play", "h", fs=72)
          + tag("@p-a", 1270, 920, "the same run as the cold open", 28)
          + tag("@p-b", 80, 920, "one line per round: automatic fire, two rounds per click", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-b", 0.5); land("#@p-a", <<moment>>);
"""),

    # ------------------------------------------------------------------ the errors you will meet
    Scene("names", "The errors you will meet. The game is not running yet: no process has that name. "
                   "Or the name is wrong. AssaultCube is the window's title, but the file is A C client dot E X E. "
                   "The snapshot compares file names: the names in Task Manager's Details tab.",
          body=txt("@p-t", 80, 40, "not running? wrong name?", "h", fs=72)
          + tag("@p-g1", 80, 150, "before the game started", 30) + notrun.html()
          + tag("@p-g2", 980, 150, "the game running", 30) + wrongname.html()
          + card("@p-a", 80, 500, 860, 110, "window title: AssaultCube", 40, "soft") + card("@p-b", 980, 500, 860, 110, "file name: ac_client.exe", 40, "on")
          + txt("@p-e", 80, 700, "the snapshot compares file names", "h", fs=60)
          + txt("@p-f", 80, 800, "Task Manager, Details tab: the Name column", "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-g1", <<running-0.4>>); land("#@p-k", <<running-0.2>>, 1.02, 0.4);
    land("#@p-g2", <<wrong-0.2>>); land("#@p-k2", <<wrong>>, 1.02, 0.4);
    land("#@p-a", <<title>>); land("#@p-b", <<file>>);
    wipe("#@p-e", <<snapshot>>, 0.6); blurIn("#@p-f", <<task>>);
"""),

    Scene("closed", "And when the game closes under the reader, the next read fails too: error two nine nine, only part of the request was completed. "
                    "The reader prints the reason, and stops.",
          body=txt("@p-t", 80, 40, "the game closed under the reader", "h", fs=68) + closed.html()
          + cm(closed, "@p-m0", 8, 2, 25) + cm(closed, "@p-m1", 9, 0, 35) + cm(closed, "@p-m2", 10, 2, 44) + cm(closed, "@p-m4", 11, 0, 33) + cm(closed, "@p-m3", 12, 2, 19)
          + tile("@p-a", 1390, 300, 450, 150, "299", 90) + txt("@p-al", 1390, 470, "ERROR_PARTIAL_COPY", "m", fs=34),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4);
    land("#@p-m0", <<closes>>, 1.05); land("#@p-m1", <<error-0.3>>, 1.05); land("#@p-a", <<two>>); blurIn("#@p-al", <<two+0.6>>);
    land("#@p-m2", <<only>>, 1.03); land("#@p-m4", <<only>>, 1.03); land("#@p-m3", <<stops-0.8>>, 1.05);
"""),

    # ------------------------------------------------------------------ recap, practice, next
    Scene("recap", "So: find the process in a snapshot. Open it with only the rights you use. Find the module's base. "
                   "Read, one pair of brackets at a time, into variables the size of the game's pointers. And when a call fails, ask Get Last Error.",
          body=txt("@p-t", 190, 60, "your own reader", "h", fs=90)
          + card("@p-a", 190, 220, 300, 110, "find", 50, "soft") + txt("@p-al", 540, 245, "Process32FirstW / NextW", "m", fs=46)
          + card("@p-b", 190, 350, 300, 110, "open", 50, "soft") + txt("@p-bl", 540, 375, "OpenProcess(PROCESS_VM_READ)", "m", fs=46)
          + card("@p-c", 190, 480, 300, 110, "base", 50, "soft") + txt("@p-cl", 540, 505, "Module32FirstW: modBaseAddr", "m", fs=46)
          + card("@p-d", 190, 610, 300, 110, "read", 50, "on") + txt("@p-dl", 540, 635, 'ReadProcessMemory, <span class="@p-acc">uint32_t</span>', "m", fs=46)
          + card("@p-e", 190, 740, 300, 110, "why?", 50, "soft") + txt("@p-el", 540, 765, "GetLastError + FormatMessage", "m", fs=46),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-a", <<find-0.3>>); blurIn("#@p-al", <<snapshot>>);
    land("#@p-b", <<open-0.3>>); blurIn("#@p-bl", <<rights>>);
    land("#@p-c", <<base-0.5>>); blurIn("#@p-cl", <<base>>);
    land("#@p-d", <<read-0.3>>); blurIn("#@p-dl", <<size>>);
    land("#@p-e", <<fails-0.3>>); blurIn("#@p-el", <<get>>);
"""),

    Scene("practice", "Your practice. The files are in the description. Build them with build dot bat, start Target, then the reader: every number must match. "
                      "Then make the reader print the coins at player plus one eight: Target shows the answer. "
                      "And in the game, the reserve ammo at player plus one one C: the H U D shows forty.",
          body=txt("@p-t", 80, 40, "practice", "h", fs=96)
          + tag("@p-g", 620, 70, "target.cpp, reader.cpp, build.bat: links in the description", 32)
          + build_s.html() + tag("@p-g2", 80, 430, "build.bat, for real", 28)
          + txt("@p-a", 700, 200, "1. target.exe, then reader.exe target.exe:", "m", fs=40)
          + txt("@p-a2", 700, 255, '<span class="@p-acc">every number matches</span>', "m", fs=40)
          + txt("@p-b", 700, 360, "2. read the coins at player+18", "m", fs=40)
          + txt("@p-b2", 700, 415, "(target.exe shows them: 250)", "m", fs=40, color=DIMC)
          + txt("@p-c", 700, 520, "3. the game: reserve ammo at player+11C", "m", fs=40)
          + txt("@p-c2", 700, 575, "(the HUD shows it: 40)", "m", fs=40, color=DIMC)
          + shot("@p-hud", "g_hud", 700, 680, 500, (470, 840, 230, 90)).html(),
          js="""
    wipe("#@p-t", <<practice-0.2>>, 0.5);
    land("#@p-g", <<description-0.4>>);
    land("#@p-k", <<build-0.2>>, 1.02, 0.4); land("#@p-g2", <<build>>);
    blurIn("#@p-a", <<start>>); blurIn("#@p-a2", <<match>>);
    blurIn("#@p-b", <<coins>>); blurIn("#@p-b2", <<answer-0.3>>);
    blurIn("#@p-c", <<reserve-0.3>>); land("#@p-hud", <<h>>, 1.03, 0.4); blurIn("#@p-c2", <<forty-0.3>>);
"""),

    Scene("next", "Next time, the reader learns to write. Infinite ammo from your own program, with Write Process Memory, and the rights it needs. "
                  "One question before you go: what would you add to your reader first? The reserve ammo, the armor, or your position? "
                  "Tell me in the comments. See you there.",
          body=txt("@p-s", 192, 150, "WHAT COMES NEXT", "m", fs=64)
          + txt("@p-a", 192, 250, "Infinite Ammo From", "h", fs=110) + txt("@p-b", 192, 380, 'Your Own Program', "h", fs=110)
          + card("@p-x", 192, 560, 760, 120, "WriteProcessMemory", 50, "on") + card("@p-y", 992, 560, 640, 120, "+ PROCESS_VM_WRITE", 42, "soft")
          + txt("@p-q", 192, 750, "What would you add to your reader first?", "m", fs=46)
          + txt("@p-q2", 192, 820, "reserve ammo, armor, or your position?", "m", fs=46)
          + txt("@p-q3", 192, 890, '<span class="@p-acc">Tell me in the comments.</span>', "m", fs=46),
          js="""
    blurIn("#@p-s", 0.3);
    wipe("#@p-a", <<infinite-0.3>>, 0.6); wipe("#@p-b", <<own-0.3>>, 0.5);
    land("#@p-x", <<write>>); land("#@p-y", <<rights>>);
    blurIn("#@p-q", <<question-0.2>>); blurIn("#@p-q2", <<reserve-0.2>>); blurIn("#@p-q3", <<tell-0.2>>);
"""),
]

if __name__ == "__main__":
    build(__file__, scenes, "Game Hacking from Scratch 9: Read a Game's Memory From Your Own Program")
