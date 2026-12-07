"""Game Hacking from Scratch, episode 10: Infinite Ammo From Your Own C++ Program: WriteProcessMemory (Arc 3, episode 2).

Long-form YouTube episode. Every screenshot and recording is real: lab/trainer.cpp (built 64-bit with lab/build.bat,
also as trainer_forgot.exe and trainer_noprotect.exe, the two mistakes on purpose) run in a plain console against
lab/target.cpp (the practice target of this episode) and against AssaultCube 1.3.0.2 (open source, single player,
offline). The capture session is lab/ep10_cap.py in the repo's lab folder; prep_clips.py cuts the recordings. All
numbers come from that session (one target.exe run, process 40380; one game run, process 31228) and lab/*.out.txt.
   Run: python build.py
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
CON = (978, 864)                    # a trainer console clip: 60 columns x 24 rows, 16 x 36 px per character, plus the margin
TGT = (788, 576)                    # target.exe's console clip: 48 x 16
GAME = (1580, 890)                  # the game without its title bar
DIMC = "#6A9188"
ACC = "#E8490F"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def hi(s):
    return f'<span class="hi">{s}</span>'


def dimc(s):
    return f'<span class="dimc">{s}</span>'


def src(a, b, f="trainer.cpp"):
    """Lines a..b (1-based, inclusive) of the real file, as plain text. Runs of spaces before a // comment are trimmed
    to two; nothing else changes."""
    lines = (LAB / f).read_text(encoding="utf-8").splitlines()[a - 1:b]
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

    def bottom(self):
        return self.y + 16 + 52 + len(self.lines) * round(self.fs * self.lh)


def shot(id, name, x, y, w, crop=None):
    return Shot(id, A / f"shots/{name}.png", x, y, w, crop=crop)


def con(id, name, x, y, w, r0, r1, cols=60):
    """Rows r0..r1 of a console screenshot (row r spans y = 36r .. 36r+36), `cols` columns wide plus the margin."""
    iw = Image.open(A / f"shots/{name}.png").width
    return shot(id, name, x, y, w, (0, 36 * r0, min(M + 16 * cols + 12, iw), 36 * (r1 - r0 + 1)))


def cm(s, id, row, c0, n, pad=4):
    """A highlight on console text: row (of the source image), first column, number of columns."""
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


def game_pair(name):
    """The game (left) and the trainer's console (right), the same recording."""
    g, gm = clip("@p-g", f"{name}_game", 80, 165, 1000, None, GAME)
    k, km = clip("@p-k", f"{name}_con", 1110, 165, 730, None, CON)
    return g, k, both(gm, km)


def target_pair(name, rows=24, kx=880, kw=960, ty=200, tw=760):
    t, tm = clip("@p-t2", f"{name}_target", 80, ty, tw, None, TGT)
    k, km = clip("@p-k", f"{name}_con", kx, ty, kw, (0, 0, CON[0], 36 * rows), CON)
    return t, k, both(tm, km)


# ---- code cards: the real files (lines picked by number; a shortened card says so) ----
FIRE = src(33, 35, "target.cpp")
TABLE = src(32, 37)
WALK = src(78, 87)
RIGHTS = src(149, 156)
LOOP = src(182, 191)
KEYS = src(120, 127) + [""] + src(199, 204)
PROT = src(89, 98)
WRITE = src(99, 111)
END = src(220, 228)
WAIT = src(176, 180)

C_FIRE = Code(80, 170, 1000, FIRE, 26, 1.42)
C_TABLE = Code(80, 160, 1760, TABLE, 26, 1.5)
C_WALK = Code(80, 160, 1760, WALK, 25, 1.5)
C_RIGHTS = Code(80, 160, 1760, RIGHTS, 30, 1.42)
C_LOOP = Code(80, 160, 1760, LOOP, 28, 1.42)
C_KEYS = Code(80, 150, 1760, KEYS, 27, 1.4)
C_PROT = Code(80, 160, 1760, PROT, 28, 1.42)
C_WRITE = Code(80, 150, 1760, WRITE, 28, 1.36)
C_END = Code(80, 160, 1760, END, 28, 1.42)
C_WAIT = Code(80, 160, 1760, WAIT, 28, 1.42)
C_CODE = Code(80, 180, 1200, ["ac_client.exe+C73EC   8B 46 14      mov eax,[esi+14]",     # thecode: only for mark() positions
                              "ac_client.exe+C73EF   FF 08         dec [eax]"], 34, 1.6)
for _c in (C_FIRE, C_TABLE, C_WALK, C_RIGHTS, C_LOOP, C_KEYS, C_PROT, C_WRITE, C_END, C_WAIT):
    assert _c.width() <= _c.w, (_c.lines[0], _c.width(), _c.w)

DISASM = [ln.split(": ", 1)[1] for ln in (LAB / "fire.disasm.txt").read_text().splitlines() if ln.startswith("  0000")]


# ---- recordings ----
cold_g, cold_k, cold_m = game_pair("patch")
fresh_g, fresh_k, fresh_m = game_pair("fresh")
gfr_g, gfr_k, gfr_m = game_pair("gfreeze")
gpa_g, gpa_k, gpa_m = game_pair("patch")
gend_g, gend_k, gend_m = game_pair("gend")
tfr_t, tfr_k, tfr_m = target_pair("tfreeze", rows=16)
tpa_t, tpa_k, tpa_m = target_pair("tpatch", rows=22, kx=880, kw=960, ty=180, tw=760)
tend_t, tend_k, tend_m = target_pair("tend", rows=24, kx=900, kw=820, ty=180, tw=760)
nop_t, nop_k, nop_m = target_pair("noprot", rows=16)

# ---- stills ----
t_fresh = shot("@p-s", "t_fresh", 80, 175, 860)
g_frame = shot("@p-g", "g_frame", 980, 300, 860)
forgot_top = con("@p-k", "g_forgot_top", 80, 170, 860, 1, 11, cols=53)
forgot_bot = con("@p-k2", "g_forgot_con", 980, 170, 860, 6, 12, cols=44)
closed = con("@p-k", "g_closed", 1000, 190, 840, 1, 15, cols=58)
g_start = con("@p-k", "g_start", 1180, 560, 660, 6, 7, cols=24)
build_s = con("@p-k", "p_build", 80, 180, 480, 1, 5, cols=18)


def chain_row(y):
    """Episode 6's chain, with this run's real values (game process 31228)."""
    return (card("@p-c0", 80, y, 470, 120, "ac_client.exe+17E0A8", 34, "on") + txt("@p-v0", 80, y + 135, "holds<br>009358C8", "m", fs=34)
            + bar("@p-b0", 550, y + 54, 50, 12)
            + card("@p-c1", 600, y, 360, 120, "player", 50) + txt("@p-v1", 600, y + 135, "+364 holds<br>00924770", "m", fs=34)
            + bar("@p-b1", 960, y + 54, 50, 12)
            + card("@p-c2", 1010, y, 360, 120, "weapon", 50) + txt("@p-v2", 1010, y + 135, "+14 holds<br>00935A08", "m", fs=34)
            + bar("@p-b2", 1370, y + 54, 50, 12)
            + tile("@p-c3", 1420, y - 10, 300, 140, "20", 90) + txt("@p-v3", 1420, y + 150, "the magazine", "m", fs=34))


scenes = [
    # ------------------------------------------------------------------ cold open
    Scene("cold", "This is AssaultCube, offline, and I am holding the trigger. The magazine stays at twenty. The window on the right is my "
                  "own C plus plus program. It turned the two bytes of code that take a round into two NOPs.",
          media=cold_m, early=False,
          body=txt("@p-t", 80, 40, "my own program, keeping the magazine full", "h", fs=66)
          + tag("@p-a", 1110, 860, "trainer.exe: F8 pressed", 28)
          + tag("@p-b", 80, 860, "AssaultCube 1.3.0.2, offline, single player", 28)
          + txt("@p-e", 80, 940, "the HUD, bottom left of the game: magazine 20, reserve 60", "m", fs=30, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-b", 0.5); land("#@p-a", 1.6);
    blurIn("#@p-e", <<stays>>);
"""),

    Scene("hook", "By the end of this video, you will have written it. Episode nine's reader could only read. Today it writes: a value, then "
                  "the game's own code, and when it quits, it puts every byte back.",
          body=txt("@p-t", 190, 80, "today: write it back", "h", fs=90)
          + card("@p-a", 190, 250, 640, 130, "reader.exe", 60, "soft") + txt("@p-al", 190, 400, "episode 9: read only", "m", fs=40, color=DIMC)
          + txt("@p-r", 880, 260, "&rarr;", "h", fs=100)
          + tile("@p-b", 1040, 240, 640, 150, "trainer.exe", 66)
          + card("@p-c1", 190, 560, 480, 120, "write a value", 44, "soft") + card("@p-c2", 710, 560, 480, 120, "write the code", 44, "soft")
          + card("@p-c3", 1230, 560, 480, 120, "put it back", 44, "on")
          + txt("@p-d", 190, 760, 'and leave the game <span class="@p-acc">as it was</span>', "h", fs=64),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-b", <<written>>);
    land("#@p-a", <<reader>>); blurIn("#@p-al", <<only>>); blurIn("#@p-r", <<today>>);
    land("#@p-c1", <<value>>); land("#@p-c2", <<code>>);
    land("#@p-c3", <<quits>>); wipe("#@p-d", <<every>>, 0.6);
"""),

    Scene("title", "This is Game Hacking from Scratch. Episode ten: infinite ammo from your own program.",
          body=txt("@p-s", 192, 250, "GAME HACKING FROM SCRATCH", "m", fs=64)
          + txt("@p-a", 192, 360, "Infinite Ammo From", "h", fs=130) + txt("@p-b", 192, 510, '<span class="@p-acc">Your Own Program</span>', "h", fs=120)
          + tile("@p-e", 192, 760, 460, 130, "EPISODE 10", 60),
          js="""
    blurIn("#@p-s", <<game>>);
    wipe("#@p-a", <<infinite-0.3>>, 0.6);
    wipe("#@p-b", <<own-0.4>>, 0.6);
    land("#@p-e", <<episode>>);
"""),

    # ------------------------------------------------------------------ the plan
    Scene("twoways", "Cheat Engine showed us two ways to keep the ammo. Episode five froze the value: write it back, over and over. Episode "
                     "seven changed the code: the instruction that takes the round became two NOPs. Today, both, from C plus plus.",
          body=txt("@p-t", 80, 50, "two ways to keep the ammo", "h", fs=80)
          + card("@p-a", 80, 220, 860, 130, "1. freeze the value", 50, "soft") + txt("@p-al", 80, 380, "episode 5: write the value back,<br>again and again", "m", fs=40)
          + card("@p-b", 980, 220, 860, 130, "2. change the code", 50, "on") + txt("@p-bl", 980, 380, "episode 7: dec [eax]<br>FF 08 &rarr; 90 90", "m", fs=40)
          + txt("@p-e", 80, 700, 'today: both, <span class="@p-acc">from our own program</span>', "h", fs=64)
          + txt("@p-f", 80, 820, "no Cheat Engine", "m", fs=44, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<froze-0.4>>); blurIn("#@p-al", <<over>>);
    land("#@p-b", <<changed-0.4>>); blurIn("#@p-bl", <<nops-0.4>>);
    wipe("#@p-e", <<today>>, 0.6); blurIn("#@p-f", <<plus#1>>);
"""),


    Scene("targets", "Two targets again. First Target, episode nine's practice program, with one change. Then the game.",
          body=txt("@p-t", 80, 50, "two targets", "h", fs=80)
          + tag("@p-g1", 80, 210, "1. target.exe: my practice program", 34) + shot("@p-s", "t_fresh", 80, 300, 860).html()
          + tag("@p-g2", 980, 210, "2. ac_client.exe: AssaultCube, offline", 34) + g_frame.html()
          + txt("@p-e", 980, 820, "exact numbers first, then the game", "m", fs=40),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-g1", <<first-0.2>>); land("#@p-s", <<target>>, 1.03, 0.4);
    blurIn("#@p-e", <<change>>);
    land("#@p-g2", <<then-0.2>>); land("#@p-g", <<game>>, 1.03, 0.4);
"""),

    Scene("fire", "Firing now goes through a small function, fire. Its middle: read the ammo, dec E A X, write it back. Dec E A X is two "
                  "bytes, F F C eight, and Target prints where they are: plus one zero zero D.",
          body=txt("@p-t", 80, 40, "target.exe: fire()", "h", fs=72)
          + C_FIRE.html()
          + term("@p-d", 80, 470, 1000, [esc(l) if "dec" not in l else hi(esc(l)) for l in DISASM[:7]], fs=26, lh=1.4)
          + tag("@p-g", 80, 895, "dumpbin /disasm of target.exe as build.bat builds it (fire.disasm.txt)", 26)
          + con("@p-s", "t_fresh", 1130, 300, 710, 10, 11, cols=46).html()
          + tag("@p-g2", 1130, 220, "target.exe's own screen", 28)
          + card("@p-a", 1130, 480, 710, 120, "FF C8 = dec eax", 46, "on")
          + txt("@p-e", 1130, 650, "90 90: two NOPs,<br>the same size", "m", fs=40, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4);
    land("#@p-d", <<middle>>, 1.02, 0.4); land("#@p-g", <<middle+0.4>>);
    tl.fromTo("#@p-d-l3", { opacity: 0.3 }, { opacity: 1, duration: 0.3 }, <<dec#1>>);
    land("#@p-a", <<bytes>>);
    land("#@p-g2", <<prints-0.2>>); land("#@p-s", <<prints>>, 1.03, 0.4);
    blurIn("#@p-e", <<zero#2>>);
"""),

    Scene("table", "Each target is a few numbers. Target: the static pointer at plus two five B eight zero, one offset, eight-byte pointers, "
                   "the code at plus one zero zero D. The game: episode six's chain, three offsets, four-byte pointers, the dec at plus C "
                   "seven three E F.",
          body=txt("@p-t", 80, 40, "what the trainer knows", "h", fs=72)
          + C_TABLE.html()
          + C_TABLE.mark("@p-m1", 2, "0x25B80") + C_TABLE.mark("@p-m2", 2, "{0x14}") + C_TABLE.mark("@p-m3", 2, "8,")
          + C_TABLE.mark("@p-m4", 2, "0x100D")
          + C_TABLE.mark("@p-m5", 4, "0x17E0A8") + C_TABLE.mark("@p-m6", 4, "{0x364, 0x14, 0x0}") + C_TABLE.mark("@p-m7", 4, " 4,")
          + C_TABLE.mark("@p-m8", 4, "0xC73EF")
          + card("@p-a", 80, 560, 860, 110, "target.exe: 64-bit, 8-byte pointers", 34, "soft")
          + card("@p-b", 980, 560, 860, 110, "the game: 32-bit, 4-byte pointers", 34, "on")
          + txt("@p-e", 80, 760, "lab/trainer.cpp, lines 32 to 37: the real file", "m", fs=34, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); blurIn("#@p-e", 1.0);
    land("#@p-m1", <<static>>, 1.05); land("#@p-m2", <<offset>>, 1.05); land("#@p-m3", <<eight-byte>>, 1.1); land("#@p-a", <<eight-byte>>);
    land("#@p-m4", <<code>>, 1.05);
    land("#@p-m5", <<chain>>, 1.05); land("#@p-m6", <<three>>, 1.03); land("#@p-m7", <<four-byte>>, 1.1); land("#@p-b", <<four-byte>>);
    land("#@p-m8", <<dec>>, 1.05);
"""),

    # ------------------------------------------------------------------ walk the chain, fresh
    Scene("walk", "Walk turns the chain into an address, fresh every time. From the base plus the static pointer, for each offset: read a "
                  "pointer, add the offset. One read per pair of brackets. P has room for eight bytes; for the game, it reads four.",
          body=txt("@p-t", 80, 40, "walk(): one read per pair of brackets", "h", fs=64)
          + C_WALK.html()
          + C_WALK.mark("@p-m1", 2, "base + t.start") + C_WALK.mark("@p-m2", 3, "for (int i = 0; i < t.count; i++)")
          + C_WALK.mark("@p-m3", 5, "ReadProcessMemory") + C_WALK.mark("@p-m4", 6, "+ t.offsets[i]")
          + C_WALK.mark("@p-m5", 4, "uint64_t p = 0;") + C_WALK.mark("@p-m6", 5, "t.ptr_size")
          + txt("@p-e", 80, 820, "lab/trainer.cpp, lines 78 to 87", "m", fs=34, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); blurIn("#@p-e", 1.0);
    land("#@p-m1", <<base>>, 1.05); land("#@p-m2", <<each>>, 1.03);
    land("#@p-m3", <<read#1>>, 1.05); land("#@p-m4", <<add>>, 1.05);
    land("#@p-m5", <<room-0.4>>, 1.05); land("#@p-m6", <<four>>, 1.05);
"""),

    Scene("chain", "Four zero zero zero zero zero plus one seven E zero A eight holds the player: nine three five eight C eight. Plus three "
                   "six four: the weapon. Plus one four: nine three five A zero eight, the magazine, twenty. The address the trainer printed.",
          body=txt("@p-t", 80, 40, "[[[ac_client.exe+17E0A8]+364]+14]", "h", fs=66)
          + chain_row(190)
          + term("@p-o", 80, 520, 1060, ["read 1: [400000+17E0A8] = [57E0A8] = " + hi("009358C8"),
                                          "read 2: [009358C8+364]  = [935C2C] = " + hi("00924770"),
                                          "read 3: [00924770+14]   = [924784] = " + hi("00935A08")], fs=30, lh=1.6)
          + g_start.html() + tag("@p-g2", 1180, 470, "the trainer, same run", 28)
          + cm(g_start, "@p-m1", 6, 11, 6)
          + tag("@p-g", 80, 880, "game process 31228; 00935A08 = player+140 (episode 6)", 28),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-o", 0.6, 1.02, 0.4);
    land("#@p-c0", <<four>>); blurIn("#@p-v0", <<plus#1>>); wipe("#@p-b0", <<player>>, 0.3); land("#@p-c1", <<player+0.2>>);
    blurIn("#@p-v1", <<weapon-0.2>>); wipe("#@p-b1", <<weapon>>, 0.3); land("#@p-c2", <<weapon+0.2>>);
    blurIn("#@p-v2", <<plus#3>>); wipe("#@p-b2", <<magazine-0.3>>, 0.3); land("#@p-c3", <<twenty>>); blurIn("#@p-v3", <<twenty+0.2>>);
    land("#@p-g2", <<address-0.2>>); land("#@p-k", <<address>>, 1.03, 0.4); land("#@p-m1", <<printed>>, 1.1); land("#@p-g", <<printed+0.3>>);
"""),

    Scene("fresh", "Why fresh? The chain's middle can change. I press two: the pistol, and a new address. One: the rifle, the old one back. "
                   "An address walked once, at the start, would have missed the switch: the pistol's magazine is at nine three five nine F "
                   "four.",
          media=fresh_m, early=False,
          body=txt("@p-t", 80, 40, "why fresh every time", "h", fs=72)
          + tag("@p-a", 80, 850, "pistol: [player+364] = 00924860, its magazine at player+12C", 28)
          + tag("@p-b", 1110, 920, "the same game run", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-b", 0.5);
    land("#@p-a", <<new>>);
"""),

    # ------------------------------------------------------------------ the rights
    Scene("rights", "Now the handle: four rights, and the comments say why. V M read, to walk the chain and read bytes back. V M write and V M "
                    "operation: Write Process Memory needs both, says Microsoft's documentation, and Virtual Protect Ex needs operation. "
                    "Synchronize, to wait on the process.",
          body=txt("@p-t", 80, 40, "OpenProcess: four rights", "h", fs=72)
          + C_RIGHTS.html()
          + C_RIGHTS.mark("@p-m1", 1, "PROCESS_VM_READ") + C_RIGHTS.mark("@p-m2", 2, "PROCESS_VM_WRITE")
          + C_RIGHTS.mark("@p-m3", 3, "PROCESS_VM_OPERATION") + C_RIGHTS.mark("@p-m4", 4, "SYNCHRONIZE")
          + txt("@p-e", 80, 700, 'each right for <span class="@p-acc">a call we make</span>: nothing more', "h", fs=56)
          + txt("@p-f", 80, 800, "episode 9: PROCESS_VM_READ only", "m", fs=40, color=DIMC)
          + C_RIGHTS.mark("@p-m5", 3, "VirtualProtectEx")
          + tag("@p-g", 80, 890, "Microsoft Learn, WriteProcessMemory: the handle must have PROCESS_VM_WRITE and PROCESS_VM_OPERATION", 26),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); blurIn("#@p-f", 1.0);
    wipe("#@p-e", <<comments>>, 0.6);
    land("#@p-m1", <<read#1>>, 1.05); land("#@p-m2", <<write>>, 1.05); land("#@p-m3", <<operation>>, 1.05);
    land("#@p-g", <<documentation>>); land("#@p-m5", <<virtual>>, 1.05);
    land("#@p-m4", <<synchronize>>, 1.05);
"""),

    Scene("forgot", "Leave one out, and Windows says no. This build forgets V M operation, on purpose. F eight: Virtual Protect Ex fails, "
                    "error five, access is denied. F seven: Write Process Memory fails too, even on the magazine.",
          body=txt("@p-t", 80, 40, "trainer_forgot.exe: one right missing", "h", fs=62)
          + forgot_top.html() + forgot_bot.html()
          + cm(forgot_top, "@p-m1", 3, 11, 28) + cm(forgot_top, "@p-m2", 9, 0, 33) + cm(forgot_top, "@p-m3", 11, 2, 35)
          + cm(forgot_bot, "@p-m4", 7, 0, 34)
          + tile("@p-a", 980, 560, 300, 130, "5", 80) + txt("@p-al", 1310, 590, "ERROR_ACCESS_DENIED", "m", fs=36)
          + tag("@p-g", 80, 665, "the same game run: 13 rounds left from the End test", 26)
          + txt("@p-e", 80, 790, 'VM_WRITE <span class="@p-acc">alone is not enough</span>', "h", fs=60),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4); land("#@p-g", 0.8);
    land("#@p-m1", <<forgets>>, 1.05);
    land("#@p-m2", <<fails>>, 1.05); land("#@p-a", <<five>>); blurIn("#@p-al", <<access>>);
    land("#@p-m3", <<denied>>, 1.05);
    land("#@p-k2", <<seven-0.2>>, 1.03, 0.4); land("#@p-m4", <<fails#2>>, 1.05);
    wipe("#@p-e", <<magazine>>, 0.6);
"""),

    # ------------------------------------------------------------------ freeze from a loop
    Scene("wpm", "Write Process Memory is Read Process Memory the other way round: the handle, their address, our variable, a size. Every "
                 "pass of the loop walks the chain and reads the ammo. If the freeze is on and the ammo changed, it writes the held number "
                 "back.",
          body=txt("@p-t", 80, 40, "freeze: WriteProcessMemory in a loop", "h", fs=64)
          + C_LOOP.html()
          + C_LOOP.mark("@p-m1", 5, "WriteProcessMemory") + C_LOOP.mark("@p-m2", 5, "h,") + C_LOOP.mark("@p-m3", 5, "(LPVOID)addr")
          + C_LOOP.mark("@p-m4", 5, "&held") + C_LOOP.mark("@p-m5", 5, "sizeof(held)")
          + C_LOOP.mark("@p-m6", 0, "walk(h, base, *t)") + C_LOOP.mark("@p-m7", 2, "ReadProcessMemory")
          + C_LOOP.mark("@p-m8", 4, "freeze && value != held")
          + txt("@p-e", 80, 820, "lab/trainer.cpp, lines 182 to 191", "m", fs=34, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); blurIn("#@p-e", 1.0);
    land("#@p-m1", <<round>>, 1.05); land("#@p-m2", <<handle>>, 1.1); land("#@p-m3", <<address>>, 1.05);
    land("#@p-m4", <<variable>>, 1.1); land("#@p-m5", <<size>>, 1.05);
    land("#@p-m6", <<walks>>, 1.05); land("#@p-m7", <<reads>>, 1.05); land("#@p-m8", <<changed>>, 1.05);
"""),

    Scene("keys", "The game has the focus, so our console never sees the keys. Get Async Key State asks Windows if a key is down right now, "
                  "whatever has the focus. Pressed keeps the last answer: one press, one toggle. F seven and F eight are keys AssaultCube "
                  "leaves free.",
          body=txt("@p-t", 80, 40, "a hotkey: GetAsyncKeyState", "h", fs=72)
          + C_KEYS.html()
          + C_KEYS.mark("@p-m1", 3, "GetAsyncKeyState(vk) & 0x8000") + C_KEYS.mark("@p-m2", 4, "now && !down[vk]")
          + C_KEYS.mark("@p-m3", 9, "pressed(VK_F7)")
          + tag("@p-g2", 80, 830, "any window: the game has the focus, not the trainer", 26)
          + tag("@p-g", 80, 900, "AssaultCube's default keys (config/resetbinds.cfg): bind F7 [], bind F8 [], bind END []", 26),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4);
    land("#@p-m1", <<get>>, 1.03); land("#@p-g2", <<whatever>>); land("#@p-m2", <<keeps>>, 1.05);
    land("#@p-m3", <<seven-0.3>>, 1.05); land("#@p-g", <<free-0.3>>);
"""),

    Scene("tfreeze", "On Target: F seven, holding thirty. I fire three times: Target's screen stays at thirty. F seven off, and the next shots "
                     "count down: twenty-nine, twenty-eight. Only the trainer's log saw the dips: three times it found twenty-nine, and wrote "
                     "thirty back.",
          media=tfr_m, early=False,
          body=txt("@p-t", 80, 40, "freeze, on the target", "h", fs=72)
          + tag("@p-g1", 80, 140, "target.exe (F: fire)", 30) + tag("@p-g2", 880, 140, "trainer.exe target.exe", 30)
          + txt("@p-e", 80, 820, "the hotkeys were pressed with target.exe in front", "m", fs=32, color=DIMC)
          + tfr_k.mark("@p-m1", M, 36 * 9, 16 * 24, 36 * 3, pad=6),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g1", 0.3); land("#@p-g2", 0.4); blurIn("#@p-e", 0.8);
    land("#@p-m1", <<log>>, 1.05);
"""),

    Scene("gfreeze", "In the game: F seven. I hold the trigger: the H U D flickers, nineteen, twenty, and the log fills: nineteen, wrote "
                     "twenty. F seven off: the magazine runs down to thirteen. The game took every round; the loop put it back, up to a tenth "
                     "of a second later.",
          media=gfr_m, early=False,
          body=txt("@p-t", 80, 40, "freeze, in the game", "h", fs=72)
          + tag("@p-a", 80, 850, "HUD: 19 and 20 in turn while the freeze is on", 28)
          + tag("@p-b", 1110, 850, "the same game run", 28)
          + tag("@p-c", 80, 920, "the view climbs from the recoil while I hold the trigger", 26),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-b", 0.5);
    land("#@p-a", <<flickers>>); land("#@p-c", <<trigger>>);
"""),

    Scene("weakness", "That is the weakness of a freeze. The game's code still takes the round; the loop only undoes it afterwards, ten times a "
                      "second, for as long as it runs. In between, the value is wrong: the H U D showed it. Better: stop the game from taking "
                      "the round.",
          body=txt("@p-t", 80, 40, "the weakness of a freeze", "h", fs=72)
          + txt("@p-l1", 80, 190, "the magazine, over time:", "m", fs=40)
          + cells("@p-x", 80, 260, ["20", "19", "20", "19", "20", "19", "20"], size=170, gap=26, on=(1, 3, 5))
          + txt("@p-g1", 80, 470, 'orange: the game took a round (dec)<br>white: the loop wrote 20 back', "m", fs=36)
          + txt("@p-h", 1000, 470, 'in between: <span class="@p-acc">the value is 19</span>', "m", fs=36)
          + tag("@p-g2", 1000, 540, "the HUD showed 19 and 20 in turn", 28)
          + card("@p-a", 80, 620, 840, 110, "the game's code: still runs", 38, "soft")
          + card("@p-b", 960, 620, 880, 110, "the loop: every 100 ms, forever", 36, "soft")
          + txt("@p-e", 80, 800, 'better: <span class="@p-acc">never take the round</span>', "h", fs=64),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    blurIn("#@p-l1", 0.6); each(".c-@p-x", 0.8, 0.12);
    blurIn("#@p-g1", <<takes>>);
    land("#@p-a", <<code>>); land("#@p-b", <<ten>>);
    blurIn("#@p-h", <<between>>); land("#@p-g2", <<showed>>);
    wipe("#@p-e", <<stop>>, 0.6);
"""),

    # ------------------------------------------------------------------ change the code
    Scene("thecode", "Episode three found that instruction: dec, at the address in E A X, at plus C seven three E F. Two bytes, F F zero eight, "
                     "read here from this game before any write. Two NOPs, nine zero nine zero, are the same size, and do nothing.",
          body=txt("@p-t", 80, 40, "the code that takes the round", "h", fs=70)
          + term("@p-o", 80, 180, 1200, ["ac_client.exe+C73EC   8B 46 14      mov eax,[esi+14]",
                                          "ac_client.exe+C73EF   " + hi("FF 08") + "         " + hi("dec [eax]"),
                                          "ac_client.exe+C73F1   8D 44 24 1C   lea eax,[esp+1C]"], fs=34, lh=1.6)
          + C_CODE.mark("@p-m1", 1, "ac_client.exe+C73EF") + C_CODE.mark("@p-m2", 1, "FF 08")
          + tag("@p-g", 80, 440, "bytes read from this game run (31228) before the first write; instructions: episode 7", 26)
          + card("@p-a", 80, 560, 520, 130, "FF 08", 70, "soft") + txt("@p-ar", 640, 575, "&rarr;", "h", fs=90)
          + tile("@p-b", 800, 550, 520, 150, "90 90", 80)
          + txt("@p-al", 80, 720, "dec [eax]", "m", fs=40) + txt("@p-bl", 800, 730, "nop, nop: the same 2 bytes", "m", fs=40)
          + txt("@p-e", 80, 850, "the magazine is never touched", "h", fs=56),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4);
    land("#@p-m1", <<plus>>, 1.05); land("#@p-m2", <<bytes>>, 1.1);
    land("#@p-a", <<dec-0.2>>); blurIn("#@p-al", <<address>>);
    land("#@p-g", <<read>>);
    blurIn("#@p-ar", <<nops-0.3>>); land("#@p-b", <<nine>>); blurIn("#@p-bl", <<size>>);
    wipe("#@p-e", <<nothing>>, 0.6);
"""),

    Scene("protect", "But the code's page is marked Execute Read: episode four saw it in the section table. Virtual Protect Ex asks for forty, page "
                     "execute read write, and hands back the old protection: twenty, page execute read.",
          body=txt("@p-t", 80, 40, "VirtualProtectEx: make it writable", "h", fs=66)
          + C_PROT.html()
          + C_PROT.mark("@p-m1", 4, "VirtualProtectEx") + C_PROT.mark("@p-m2", 4, "PAGE_EXECUTE_READWRITE") + C_PROT.mark("@p-m3", 4, "&old")
          + card("@p-a", 80, 680, 860, 110, "40 = PAGE_EXECUTE_READWRITE", 36, "on")
          + card("@p-b", 980, 680, 860, 110, "20 = PAGE_EXECUTE_READ", 38, "soft")
          + txt("@p-e", 80, 840, "episode 4: .text is execute and read", "m", fs=40, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); blurIn("#@p-e", <<four>>);
    land("#@p-m1", <<virtual>>, 1.05);
    land("#@p-m2", <<forty>>, 1.03); land("#@p-a", <<forty+0.4>>);
    land("#@p-m3", <<old>>, 1.1); land("#@p-b", <<twenty>>);
"""),

    Scene("writecode", "Then Write Process Memory puts the two bytes in, and the old protection goes back. Flush Instruction Cache: Microsoft's "
                       "documentation asks for it once new code is in place. Then the trainer reads the bytes back, to show what is really there.",
          body=txt("@p-t", 80, 30, "write, protection back, flush", "h", fs=66)
          + C_WRITE.html()
          + C_WRITE.mark("@p-m1", 0, "WriteProcessMemory") + C_WRITE.mark("@p-m2", 5, "VirtualProtectEx(h, (LPVOID)at, n, old, &was)")
          + C_WRITE.mark("@p-m3", 9, "FlushInstructionCache")
          + txt("@p-q", 80, 740, "Microsoft Learn, VirtualProtectEx: the caller must call FlushInstructionCache", "m", fs=30)
          + txt("@p-q2", 80, 790, "once the code is in place, or running it may give unpredictable results", "m", fs=30)
          + tag("@p-g", 80, 900, "then show_code(): ReadProcessMemory of the same 2 bytes, printed", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4);
    land("#@p-m1", <<write>>, 1.05); land("#@p-m2", <<back>>, 1.03);
    land("#@p-m3", <<flush>>, 1.05);
    blurIn("#@p-q", <<documentation>>); blurIn("#@p-q2", <<place>>);
    land("#@p-g", <<reads>>);
"""),

    Scene("tpatch", "On Target first. F eight. Now I fire, twice: the ammo stays at twenty-eight, and Target's own screen reads nine zero nine "
                    "zero. The trainer printed every step: protection twenty to forty, two bytes, protection back, flush, and the bytes read "
                    "back.",
          media=tpa_m, early=False,
          body=txt("@p-t", 80, 40, "the patch, on the target", "h", fs=72)
          + tag("@p-g1", 80, 120, "target.exe", 30) + tag("@p-g2", 880, 120, "trainer.exe target.exe (same run)", 30)
          + tpa_t.mark("@p-m1", M + 16 * 30, 36 * 11, 16 * 5, 36, pad=6)
          + tpa_t.mark("@p-m2", M + 16 * 2, 36 * 7, 16 * 12, 36, pad=6),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g1", 0.3); land("#@p-g2", 0.4);
    land("#@p-m1", <<screen>>, 1.1); land("#@p-m2", <<stays>>, 1.1);
"""),

    Scene("noprot", "This build leaves Virtual Protect Ex out. F eight: on this PC, Write Process Memory alone changed the code, nine zero "
                    "nine zero, read back. Microsoft's documentation does not promise that, so the trainer does it the documented way.",
          media=nop_m, early=False,
          body=txt("@p-t", 80, 40, "trainer_noprotect.exe: no VirtualProtectEx", "h", fs=60)
          + tag("@p-g1", 80, 140, "target.exe", 30) + tag("@p-g2", 880, 140, "trainer_noprotect.exe target.exe", 30)
          + card("@p-a", 80, 800, 1760, 150, "", 30, "soft")
          + txt("@p-q", 110, 815, "WriteProcessMemory, Microsoft Learn: &quot;The entire area to be written to must be", "m", fs=32)
          + txt("@p-q2", 110, 870, "accessible, and if it is not accessible, the function fails.&quot;", "m", fs=32),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g1", 0.3); land("#@p-g2", 0.4);
    land("#@p-a", <<promise-0.3>>); blurIn("#@p-q", <<promise>>); blurIn("#@p-q2", <<promise+0.2>>);
"""),

    Scene("gpatch", "Now the game. F eight: F F zero eight becomes nine zero nine zero. I hold the trigger: the gun fires, and the magazine "
                    "stays at twenty. No loop fights the game: the instruction that took the round is gone.",
          media=gpa_m, early=False,
          body=txt("@p-t", 80, 40, "the patch, in the game", "h", fs=72)
          + tag("@p-a", 80, 850, "the same recording as the cold open", 28)
          + tag("@p-b", 1110, 850, "ac_client.exe+C73EF: 90 90", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", 0.5);
    land("#@p-b", <<becomes>>);
"""),

    Scene("compare", "A freeze leaves the code alone, but the value is wrong for a moment, and the loop runs as long as you play. The patch is "
                     "written once, and the round is never taken. But that instruction serves every player: episode seven showed the bots going "
                     "through it too.",
          body=txt("@p-t", 80, 40, "freeze or patch?", "h", fs=80)
          + card("@p-a", 80, 190, 860, 120, "freeze (F7)", 54, "soft") + card("@p-b", 980, 190, 860, 120, "patch (F8)", 54, "on")
          + txt("@p-a1", 80, 350, "+ the game's code untouched", "m", fs=38) + txt("@p-a2", 80, 420, "- wrong for a moment", "m", fs=38)
          + txt("@p-a3", 80, 490, "- a loop, as long as you play", "m", fs=38)
          + txt("@p-b1", 980, 350, "+ written once", "m", fs=38) + txt("@p-b2", 980, 420, "+ the round is never taken", "m", fs=38)
          + txt("@p-b3", 980, 490, "- one instruction, every player", "m", fs=38, color=ACC)
          + txt("@p-e", 80, 700, "episode 7: bots go through", "h", fs=56) + txt("@p-f", 80, 780, "ac_client.exe+C73EF too", "h", fs=56),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<freeze>>); land("#@p-b", <<patch>>);
    blurIn("#@p-a1", <<alone>>); blurIn("#@p-a2", <<wrong>>); blurIn("#@p-a3", <<loop>>);
    blurIn("#@p-b1", <<once>>); blurIn("#@p-b2", <<never>>); blurIn("#@p-b3", <<every>>);
    wipe("#@p-e", <<bots-0.3>>, 0.5); wipe("#@p-f", <<bots>>, 0.5);
"""),

    # ------------------------------------------------------------------ put it back
    Scene("endcode", "When the trainer quits, the game must be left as it was. End checks whether the code is patched, puts the original bytes "
                     "back the same careful way, and reads them back. Only then does it stop. This trainer restores only on End: other ways out "
                     "are for episode twelve.",
          body=txt("@p-t", 80, 40, "End: put the bytes back", "h", fs=72)
          + C_END.html()
          + C_END.mark("@p-m1", 1, "if (patched)") + C_END.mark("@p-m2", 4, "write_code(h, code, t->original, 2)")
          + C_END.mark("@p-m3", 4, "show_code(h, *t, code)") + C_END.mark("@p-m4", 7, "break;")
          + txt("@p-e", 80, 720, "lab/trainer.cpp, lines 220 to 228", "m", fs=34, color=DIMC)
          + card("@p-a", 80, 800, 1060, 110, "other ways out: episode 12", 40, "soft"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); blurIn("#@p-e", 1.0);
    land("#@p-m1", <<checks>>, 1.05); land("#@p-m2", <<original>>, 1.03); land("#@p-m3", <<reads>>, 1.05);
    land("#@p-m4", <<stop>>, 1.1); land("#@p-a", <<twelve-0.4>>);
"""),


    Scene("gend", "In the game: End, and F F zero eight is back. I fire: the magazine drops again, to thirteen. The trainer said bye, and "
                  "the game is as it was.",
          media=gend_m, early=False,
          body=txt("@p-t", 80, 40, "End, in the game", "h", fs=72)
          + tag("@p-a", 80, 850, "the same game run: right after the patch recording", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", 0.5);
"""),

    Scene("closed", "And if the game closes first? Wait For Single Object with a timeout of zero asks: has it ended? That needs synchronize. I "
                    "patched the code, then typed quit in the game's console: the trainer noticed, and stopped. The patch lived only in "
                    "memory: the file on disk has the same SHA two fifty-six before and after.",
          body=txt("@p-t", 80, 40, "the game closed first", "h", fs=72)
          + Code(80, 170, 880, ["if (WaitForSingleObject(h, 0)", "        == WAIT_OBJECT_0)", "    // the process has ended"], 30, 1.42, id="@p-o").html()
          + tag("@p-g0", 80, 390, "lab/trainer.cpp line 177, wrapped to fit", 26)
          + card("@p-a", 80, 470, 860, 100, "0 ms: do not wait, just answer", 36, "soft")
          + card("@p-b", 80, 600, 860, 100, "needs SYNCHRONIZE", 42, "on")
          + closed.html() + tag("@p-g", 1000, 718, "quit typed in the game's console", 26)
          + cm(closed, "@p-m1", 8, 0, 39) + cm(closed, "@p-m2", 14, 0, 56)
          + term("@p-h", 80, 800, 1760, ["SHA-256 of ac_client.exe on disk, before: " + hi("5b588e6ff7710fa0170553506a50bfa14750ccb438a154e4ea0e0b1ba621cefb"),
                                         "                              and after: " + hi("5b588e6ff7710fa0170553506a50bfa14750ccb438a154e4ea0e0b1ba621cefb")],
                 fs=24, lh=1.5),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g0", 0.6);
    land("#@p-a", <<zero>>); land("#@p-b", <<synchronize>>);
    land("#@p-g", <<patched-0.2>>); land("#@p-k", <<patched>>, 1.02, 0.4); land("#@p-m1", <<patched+0.4>>, 1.05);
    land("#@p-m2", <<noticed>>, 1.05);
    land("#@p-h", <<disk>>, 1.02, 0.4);
"""),


    # ------------------------------------------------------------------ recap, practice, next
    Scene("recap", "So: walk the chain fresh, one read per pair of brackets. Open with the rights you use. Freeze with Write Process Memory "
                   "in a loop, or patch the code: protect, write, protect back, flush, read back. And before you go, put every byte back.",
          body=txt("@p-t", 190, 50, "your own trainer", "h", fs=90)
          + card("@p-a", 190, 210, 300, 110, "walk", 50, "soft") + txt("@p-al", 540, 235, "fresh, one read per [ ]", "m", fs=44)
          + card("@p-b", 190, 340, 300, 110, "open", 50, "soft") + txt("@p-bl", 540, 365, "VM_READ, VM_WRITE, VM_OPERATION, SYNCHRONIZE", "m", fs=32)
          + card("@p-c", 190, 470, 300, 110, "freeze", 50, "soft") + txt("@p-cl", 540, 495, "WriteProcessMemory in a loop", "m", fs=44)
          + card("@p-d", 190, 600, 300, 110, "patch", 50, "on") + txt("@p-dl", 540, 625, "protect, write, back, flush, read", "m", fs=40)
          + card("@p-e", 190, 730, 300, 110, "End", 50, "soft") + txt("@p-el", 540, 755, 'every byte <span class="@p-acc">back</span>', "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-a", <<walk-0.3>>); blurIn("#@p-al", <<brackets>>);
    land("#@p-b", <<open-0.3>>); blurIn("#@p-bl", <<rights>>);
    land("#@p-c", <<freeze-0.3>>); blurIn("#@p-cl", <<loop>>);
    land("#@p-d", <<patch-0.3>>); blurIn("#@p-dl", <<protect#1>>);
    land("#@p-e", <<before-0.3>>); blurIn("#@p-el", <<every>>);
"""),

    Scene("practice", "Your practice: the files are in the description. Build with build dot bat, start Target, then trainer target dot E X E. "
                      "Try F seven and F eight: Target's screen shows every step. Then add F six, to freeze the health at player plus one zero. "
                      "Press H in Target: it must stay at one hundred.",
          body=txt("@p-t", 80, 40, "practice", "h", fs=96)
          + tag("@p-g", 620, 70, "target.cpp, trainer.cpp, build.bat: links in the description", 32)
          + build_s.html() + tag("@p-g2", 80, 470, "trainer.cpp 3 times: 2 mistakes on purpose", 22)
          + txt("@p-a", 700, 200, "1. target.exe, then trainer.exe target.exe:", "m", fs=40)
          + txt("@p-a2", 700, 255, 'F7 and F8, <span class="@p-acc">checked on target.exe\'s screen</span>', "m", fs=40)
          + txt("@p-b", 700, 360, "2. add F6: freeze the health at player+10", "m", fs=40)
          + txt("@p-b2", 700, 415, "(H in target.exe takes 10: it must stay 100)", "m", fs=40, color=DIMC)
          + con("@p-s", "t_fresh", 700, 520, 700, 6, 7, cols=34).html(),
          js="""
    wipe("#@p-t", <<practice-0.2>>, 0.5);
    land("#@p-g", <<description-0.4>>);
    land("#@p-k", <<build-0.2>>, 1.02, 0.4); land("#@p-g2", <<build>>);
    blurIn("#@p-a", <<start>>); blurIn("#@p-a2", <<try>>); land("#@p-s", <<shows>>, 1.03, 0.4);
    blurIn("#@p-b", <<six>>); blurIn("#@p-b2", <<press>>);
"""),

    Scene("next", "Next time: the trainer knows plus C seven three E F only because episode seven told it, and an update can move it. "
                  "Episode eleven finds code by its bytes, from your own program. Freeze or patch: which would you use for the health, and "
                  "why? Tell me in the comments.",
          body=txt("@p-s", 192, 130, "WHAT COMES NEXT", "m", fs=64)
          + txt("@p-a", 192, 230, "Find Code by Its Bytes", "h", fs=104) + txt("@p-b", 192, 350, '<span class="@p-acc">From Your Own Program</span>', "h", fs=96)
          + card("@p-x", 192, 520, 760, 120, "+C73EF can move", 50, "soft")
          + tag("@p-g", 192, 660, "episode 8: an update moves the code", 26) + card("@p-y", 992, 520, 760, 120, "FF 08 ... by its bytes", 42, "on")
          + txt("@p-q", 192, 740, "Freeze or patch: which would you use", "m", fs=46)
          + txt("@p-q2", 192, 810, "for the health, and why?", "m", fs=46)
          + txt("@p-q3", 192, 880, '<span class="@p-acc">Tell me in the comments.</span>', "m", fs=46),
          js="""
    blurIn("#@p-s", 0.3);
    land("#@p-x", <<knows>>); land("#@p-g", <<told>>);
    wipe("#@p-a", <<finds-0.3>>, 0.6); wipe("#@p-b", <<own-0.3>>, 0.5); land("#@p-y", <<bytes>>);
    blurIn("#@p-q", <<freeze-0.2>>); blurIn("#@p-q2", <<health>>); blurIn("#@p-q3", <<tell-0.2>>);
"""),
]

if __name__ == "__main__":
    build(__file__, scenes, "Game Hacking from Scratch 10: Infinite Ammo From Your Own Program")
