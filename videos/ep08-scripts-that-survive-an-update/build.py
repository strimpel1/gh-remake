"""Game Hacking from Scratch, episode 8: Scripts That Survive an Update (floats and multipliers + array-of-bytes signatures).

Long-form YouTube episode, the last of the Cheat Engine track. Every screenshot and recording is real: Cheat Engine 7.7 attached to
lab/findme.cpp (the practice program of this episode, built twice: build1 and build2) and to AssaultCube 1.3.0.2 (open source,
single player, offline). The capture session is lab/ep08_cap.py in the repo's lab folder; prep_clips.py cuts the recordings.
All numbers come from those sessions and from lab/*.txt.   Run: python build.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from kit import Scene, Shot, bar, build, card, cells, fit_clip, tag, term, tile, txt  # noqa: E402,F401

A = Path(__file__).resolve().parent / "assets"
CON = (936, 326)                    # the practice program's console (recordings)
CE, CEW, GAME = (942, 1064), (1602, 1064), (1582, 930)
CONC = (0, 0, 936, 326)             # console stills: the same area as the recordings
LIST3 = (0, 618, 760, 100)          # Cheat Engine's address list: header and three rows
LIST4 = (0, 618, 760, 124)          # ... and four rows
FOUND = (0, 108, 560, 90)           # wide Cheat Engine: "Found: N" and the first result rows
FOUNDN = (0, 108, 444, 90)          # the same in the narrow window
GH = (0, 480, 800, 450)             # the game: lower left, with the ammo counter
AMMO = (478, 855, 195, 65)
ROW = lambda k: 112 + 22 * k        # noqa: E731   Memory Viewer: rows are 22 px, the first one starts at y=112
AAL = lambda k: 65 + 20 * (k - 1)   # noqa: E731   Auto Assemble editor: line k (1-based) starts here, 20 px per line


def shot(id, name, x, y, w, crop=None):
    return Shot(id, A / f"shots/{name}.png", x, y, w, crop=crop)


def mvrows(id, name, first, n, x, y, w, cols=660, header=False):
    """Rows first..first+n-1 of a Memory Viewer screenshot (optionally with the column header)."""
    top = 88 if header else ROW(first)
    return shot(id, name, x, y, w, (0, top, cols, ROW(first + n) - top))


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


def hi(s):
    return f'<span class="hi">{s}</span>'


def dimc(s):
    return f'<span class="dimc">{s}</span>'


def sig(id, x, y, text, fs=44, w=None):
    """A signature as one dark strip; ?? is highlighted."""
    return term(id, x, y, w or 1760, [text.replace("??", hi("??"))], fs=fs, lh=1.3)


SIG_NAIVE = "F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 2F 4B 02 00"
SIG_WILD = "F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 ?? ?? ?? ??"

SRC_HIT = [dimc("// findme.cpp (shortened)"),
           "volatile float armor = 1.0f;",
           "",
           "void hit(Player* p, float damage) {",
           hi("    p-&gt;health = p-&gt;health - damage * armor;"),
           "    hits_taken = hits_taken + 1;",
           "}"]

SRC_REST = [dimc("// findme.cpp, only in build 2 (shortened)"),
            hi("void rest(Player* p, float amount) {"),
            hi("    p-&gt;health = p-&gt;health + amount;"),
            hi("    ...") + dimc("            // never above 100"),
            hi("}"),
            "",
            dimc("// unchanged:"),
            "void hit(Player* p, float damage) {",
            "    ..."]

ANSWER = ["&gt; build1\\findme.exe answer",
          "build 1",
          "the subss of hit():    findme.exe+102A",
          hi("the subss of sprint(): findme.exe+107A"),
          "&gt; build2\\findme.exe answer",
          "build 2",
          "the subss of hit():    findme.exe+108A",
          hi("the subss of sprint(): findme.exe+10DA")]

# ---- recordings ----
cold_k, cold_m = clip("@p-k", "break_con", 80, 160, 1080, (0, 0, 936, 326), CON, 0.0)
mult_k, mult_km = clip("@p-k", "mult_con_clean", 80, 170, 1000, (0, 0, 936, 326), CON, 0.0)
mult_c, mult_cm = clip("@p-ce", "mult_ce_clean", 80, 560, 1000, LIST3, CE, 0.0)
fix_k, fix_km = clip("@p-k", "fixed_con", 80, 170, 1000, (0, 0, 936, 326), CON, 0.0)
fix_c, fix_cm = clip("@p-ce", "fixed_ce", 80, 560, 1000, LIST3, CE, 0.0)
brk_k, brk_m = clip("@p-k", "break_con", 80, 170, 1000, (0, 0, 936, 326), CON, 0.0)
aob_k, aob_km = clip("@p-k", "aob_con", 80, 170, 1000, (0, 0, 936, 326), CON, 0.0)
aob_c, aob_cm = clip("@p-ce", "aob_ce", 80, 560, 1000, LIST4, CEW, 0.0)
gon_g, gon_gm = clip("@p-g", "gon_game", 80, 170, 1000, GH, GAME, 0.0)
gon_c, gon_cm = clip("@p-ce", "gon_ce", 1140, 170, 700, (0, 618, 520, 100), CE, 0.0)
goff_g, goff_gm = clip("@p-g", "goff_game", 80, 170, 1000, GH, GAME, 0.0)
goff_c, goff_cm = clip("@p-ce", "goff_ce", 1140, 170, 700, (0, 618, 520, 100), CE, 0.0)

# ---- stills ----
wo_list = shot("@p-w", "g_wo", 80, 170, 1000, (0, 38, 594, 270))
wo_pane = shot("@p-wp", "g_wo", 1120, 170, 720, (0, 408, 400, 125))
wo_edx = shot("@p-we", "g_wo", 1120, 470, 420, (0, 612, 200, 24))
gfl = mvrows("@p-mv", "g_mv_float", 4, 13, 80, 170, 1130, cols=560)
con1 = shot("@p-k", "con_b1_fresh", 80, 170, 900, CONC)
wh_list = shot("@p-w", "w_health", 80, 170, 1100, (0, 38, 456, 56))
wh_pane = shot("@p-wp", "w_health", 80, 370, 1100, (0, 352, 440, 100))
fn1 = mvrows("@p-mv", "mv_b1", 0, 16, 80, 160, 1120, cols=730, header=True)
aa_fixed = shot("@p-aa", "aa_fixed", 80, 170, 1000, (0, 62, 420, 148))
con2 = shot("@p-k", "con_b2_fresh", 1100, 180, 740, CONC)
mvA = mvrows("@p-sa", "mv_b1", 7, 3, 80, 215, 1200)
mvB = mvrows("@p-sb", "mv_b2_old", 7, 3, 80, 455, 1200)
mvC = mvrows("@p-sc", "mv_b2_new", 7, 3, 80, 695, 1200)
brA = mvrows("@p-sa", "mv_b2_old", 7, 4, 80, 215, 1130, cols=600)
brB = mvrows("@p-sb", "mv_b2_broken", 7, 8, 80, 500, 1130, cols=600)
byA = mvrows("@p-sa", "mv_b1", 8, 4, 80, 215, 1250, cols=520)
byB = mvrows("@p-sb", "mv_b2_new", 8, 4, 80, 525, 1250, cols=520)
opts = shot("@p-o", "scan_b1_naive", 80, 170, 800, (1116, 236, 491, 178))
f1n = shot("@p-f", "scan_b1_naive", 80, 420, 1100, FOUND)
f2n = shot("@p-f", "scan_b2_naive", 80, 420, 1100, FOUND)
dfA = mvrows("@p-sa", "mv_b1", 11, 3, 80, 215, 1200)
dfB = mvrows("@p-sb", "mv_b2_new", 11, 3, 80, 455, 1200)
f2w = shot("@p-f", "scan_b2_wild", 80, 400, 860, FOUND)
f1w = shot("@p-f1", "scan_b1_wild", 980, 400, 860, FOUND)
fshort = shot("@p-f", "scan_b1_short", 80, 400, 1100, FOUND)
aa_aob = shot("@p-aa", "aa_aob", 80, 160, 1760, (0, 62, 1040, 252))
tmpl = shot("@p-aa", "tm_template", 80, 150, 1500, (0, 0, 1090, 370))
gam = mvrows("@p-mv", "g_mv_ammo", 5, 9, 80, 170, 1130, cols=560)
gshort = shot("@p-f", "g_scan_short", 1260, 250, 600, (0, 108, 444, 200))
gsix = shot("@p-f", "g_scan_six", 80, 560, 1000, FOUNDN)
gval = shot("@p-v", "g_scan_six", 80, 360, 860, (488, 188, 390, 28))
g_aa = shot("@p-aa", "g_aa", 80, 160, 1500, (0, 62, 850, 252))
err = shot("@p-er", "err_aob", 80, 170, 800)

scenes = [
    # ------------------------------------------------------------------ cold open
    Scene("cold", "This script worked yesterday. Today I tick it, take one hit, press one more key, and the program is dead. Illegal instruction. The script did not change. The program was rebuilt.",
          media=cold_m,
          body=txt("@p-t", 80, 40, "it worked yesterday", "h", fs=80)
          + cold_k.mark("@p-m2", 30, 232, 720, 36, pad=4)
          + tile("@p-a", 1240, 170, 600, 140, "script: ticked", 52)
          + card("@p-b", 1240, 370, 600, 120, "exit code -1073741795", 38)
          + txt("@p-c", 1240, 520, "= C000001D:<br>illegal instruction", "m", fs=44)
          + txt("@p-d", 80, 660, "the script did not change.", "h", fs=70)
          + txt("@p-e", 80, 760, '<span class="@p-acc">the program was rebuilt.</span>', "h", fs=70)
          + tag("@p-g", 80, 890, "the run starts at 4 hits, health 50: 2 of those hits were blocked by a script shown later", 30),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g", 0.6);
    land("#@p-a", <<tick>>);
    land("#@p-m2", <<dead-0.2>>, 1.2); land("#@p-b", <<dead>>); blurIn("#@p-c", <<illegal>>);
    wipe("#@p-d", <<script#2-0.2>>, 0.7); wipe("#@p-e", <<program#2-0.2>>, 0.7);
"""),

    Scene("hook", "By the end of this video, your scripts will find their code by its bytes, so an update does not break them. "
                  "A script tied to an address is tied to one build. Today we tie it to the code itself, with a signature: an array of bytes. But first: floats.",
          body=txt("@p-t", 190, 100, "tied to an address = tied to one build", "h", fs=72)
          + card("@p-a", 190, 300, 700, 150, "findme.exe+102A", 60, "soft").replace("<div ", "<div data-layout-allow-occlusion ", 1)
          + bar("@p-a1", 170, 368, 740, 12).replace("<div ", "<div data-layout-allow-occlusion ", 1)   # a strike-through, on purpose
          + txt("@p-r", 930, 310, "&rarr;", "h", fs=100)
          + tile("@p-b", 1080, 290, 650, 170, "F3 0F 5C C8", 76)
          + txt("@p-c", 190, 560, "1. floats in code: movss, mulss, and a multiplier", "m", fs=52)
          + txt("@p-d", 190, 670, '2. signatures: <span class="@p-acc">find the code by its bytes</span>', "m", fs=52)
          + txt("@p-e", 190, 780, "3. the end of the Cheat Engine track", "m", fs=52),
          js="""
    land("#@p-b", <<bytes>>); blurIn("#@p-d", <<bytes+0.2>>);
    wipe("#@p-t", <<script-0.3>>, 0.7);
    land("#@p-a", <<address>>); wipe("#@p-a1", <<build-0.2>>, 0.3);
    blurIn("#@p-r", <<code#2-0.3>>);
    blurIn("#@p-c", <<today>>); blurIn("#@p-e", <<array>>);
"""),

    Scene("title", "This is Game Hacking from Scratch. Episode eight: scripts that survive an update.",
          body=txt("@p-s", 192, 250, "GAME HACKING FROM SCRATCH", "m", fs=64)
          + txt("@p-a", 192, 360, "Scripts That", "h", fs=140) + txt("@p-b", 192, 510, '<span class="@p-acc">Survive an Update</span>', "h", fs=140)
          + tile("@p-e", 192, 760, 420, 130, "EPISODE 8", 60),
          js="""
    blurIn("#@p-s", <<game>>);
    wipe("#@p-a", <<scripts-0.3>>, 0.6);
    wipe("#@p-b", <<survive-0.2>>, 0.6);
    land("#@p-e", <<episode>>);
"""),

    # ------------------------------------------------------------------ part 1: floats
    Scene("floats", "Code does not touch a float with move, add and sub. Floats get their own registers, X M M zero and up, and their own instructions. Move S S copies one float. Then add S S, sub S S, and mull S S, for multiply.",
          body=txt("@p-t", 190, 80, "floats have their own instructions", "h", fs=76)
          + txt("@p-h1", 190, 230, "whole numbers", "m", fs=44, color="#6A9188") + txt("@p-h2", 800, 230, "floats", "m", fs=44, color="#6A9188")
          + card("@p-a", 190, 300, 480, 120, "mov", 60, "soft") + card("@p-a2", 800, 300, 480, 120, "movss", 60, "on")
          + card("@p-b", 190, 450, 480, 120, "add", 60, "soft") + card("@p-b2", 800, 450, 480, 120, "addss", 60, "on")
          + card("@p-c", 190, 600, 480, 120, "sub", 60, "soft") + card("@p-c2", 800, 600, 480, 120, "subss", 60, "on")
          + card("@p-d", 190, 750, 480, 120, "imul", 60, "soft") + card("@p-d2", 800, 750, 480, 120, "mulss", 60, "on")
          + tile("@p-x", 1380, 300, 420, 150, "xmm0", 76) + txt("@p-xl", 1380, 480, "registers:<br>xmm0, xmm1, ...", "m", fs=40)
          + txt("@p-s", 1380, 640, "ss = scalar single:<br>one float,<br>four bytes", "m", fs=40, color="#E8490F"),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    blurIn("#@p-h1", 0.6); each(["#@p-a", "#@p-b", "#@p-c", "#@p-d"], <<move-0.2>>, 0.25);
    land("#@p-x", <<registers-0.3>>); blurIn("#@p-xl", <<x>>);
    blurIn("#@p-h2", <<instructions-0.4>>);
    land("#@p-a2", <<move#2>>); blurIn("#@p-s", <<copies>>);
    land("#@p-b2", <<add#2>>); land("#@p-c2", <<sub#2>>); land("#@p-d2", <<mull>>);
"""),

    Scene("gwrites", "Here it is in the real game. I ask Cheat Engine what writes to the player's X position, and walk forward. Ten instructions. Look at the fourth: move S S, brackets E D X plus four, X M M zero. E D X is the player.",
          body=txt("@p-t", 80, 50, "AssaultCube: what writes to the position?", "h", fs=68)
          + wo_list.html() + wo_list.mark("@p-m1", 66, 140, 350, 22, pad=3)
          + wo_pane.html() + wo_pane.mark("@p-m2", 6, 471, 380, 20, pad=3)
          + wo_edx.html()
          + tag("@p-g1", 1120, 560, "edx = 00877B20 = the player", 34)
          + txt("@p-c", 1120, 680, "movss [edx+04],xmm0", "m", fs=50)
          + txt("@p-d", 1120, 770, 'store one float<br>at <span class="@p-acc">player + 4</span>: x', "m", fs=46)
          + txt("@p-e", 80, 740, "counts in the hundreds and thousands:<br>this code runs all the time", "m", fs=40, color="#6A9188")
          + txt("@p-f", 80, 870, "movq = copy two floats at once", "m", fs=40, color="#6A9188"),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-w", 0.3, 1.03, 0.4);
    blurIn("#@p-e", <<ten>>); blurIn("#@p-f", <<ten+0.8>>);
    land("#@p-m1", <<fourth-0.2>>, 1.2); land("#@p-wp", <<fourth>>, 1.03, 0.4); land("#@p-m2", <<move>>, 1.2); blurIn("#@p-c", <<move>>);
    land("#@p-we", <<player-0.6>>, 1.03, 0.4); land("#@p-g1", <<player-0.3>>);
    blurIn("#@p-d", <<brackets>>);
"""),

    Scene("gcode", "In the disassembler, three lines do the work. Mull S S: multiply. Add S S: add the old position. Move S S: store the result. Then the same three lines for Y, and for Z. Load, calculate, store.",
          body=txt("@p-t", 80, 50, "the game's float code", "h", fs=72) + gfl.html()
          + gfl.mark("@p-m1", 330, ROW(6), 200, 22, pad=2) + gfl.mark("@p-m2", 330, ROW(7), 200, 22, pad=2) + gfl.mark("@p-m3", 330, ROW(8), 200, 22, pad=2)
          + gfl.mark("@p-m4", 330, ROW(10), 200, 66, pad=2) + gfl.mark("@p-m5", 330, ROW(14), 200, 66, pad=2)
          + card("@p-a", 1270, 170, 570, 110, "mulss: multiply", 40, "on")
          + card("@p-b", 1270, 310, 570, 110, "addss: + old position", 36, "on")
          + card("@p-c", 1270, 450, 570, 110, "movss: store", 40, "on")
          + txt("@p-y", 1270, 610, "+08: y &nbsp; +0C: z", "m", fs=46)
          + txt("@p-d", 80, 820, 'load, calculate, store: <span class="@p-acc">the same shape as integer code</span>', "h", fs=52)
          + txt("@p-e", 80, 910, "real capture: ac_client.exe+BFDDB to +BFE16", "m", fs=36, color="#6A9188"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-mv", 0.3, 1.03, 0.4); blurIn("#@p-e", 1.2);
    land("#@p-m1", <<mull>>, 1.2); land("#@p-a", <<mull>>);
    land("#@p-m2", <<add>>, 1.2); land("#@p-b", <<add>>);
    land("#@p-m3", <<move>>, 1.2); land("#@p-c", <<move>>);
    land("#@p-m4", <<y-0.3>>, 1.1); land("#@p-m5", <<z-0.3>>, 1.1); blurIn("#@p-y", <<y-0.3>>);
    wipe("#@p-d", <<load>>, 0.9);
"""),

    Scene("fld", "Older thirty-two bit games also use an older family, F L D and F S T P, on a small stack. This game has a few hundred of those, next to thousands of the new kind.",
          body=txt("@p-t", 190, 90, "the older family: the FPU", "h", fs=80)
          + card("@p-a", 190, 290, 440, 130, "fld", 64, "soft") + txt("@p-al", 670, 320, "load a float", "m", fs=48)
          + card("@p-b", 190, 450, 440, 130, "fmul", 64, "soft") + txt("@p-bl", 670, 480, "multiply", "m", fs=48)
          + card("@p-c", 190, 610, 440, 130, "fstp", 64, "soft") + txt("@p-cl", 670, 640, "store it", "m", fs=48)
          + tile("@p-n1", 1200, 300, 560, 150, "fld: ~240", 60) + tile("@p-n2", 1200, 500, 560, 150, "movss: ~8,200", 56)
          + txt("@p-nl", 1200, 690, "in ac_client.exe, counted by a<br>script (linear disassembly)", "m", fs=36, color="#6A9188")
          + txt("@p-d", 190, 840, "a stack of floats instead of named registers", "m", fs=48),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-a", <<f>>); blurIn("#@p-al", <<f+0.2>>);
    land("#@p-b", <<f+0.5>>); blurIn("#@p-bl", <<f+0.7>>);
    land("#@p-c", <<f#2>>); blurIn("#@p-cl", <<f#2+0.2>>);
    blurIn("#@p-d", <<stack-0.5>>);
    land("#@p-n1", <<hundred-0.6>>); land("#@p-n2", <<thousands>>); blurIn("#@p-nl", <<thousands+0.3>>);
"""),

    Scene("findme", "For exact numbers, I wrote a practice program: Find Me. Health: one hundred. Every press of H is a hit of twenty-five. "
                    "But the source has one more factor: damage, times armor. "
                    "Armor is a multiplier, and it starts at one.",
          body=txt("@p-t", 80, 50, "findme.exe: the practice program", "h", fs=72) + con1.html()
          + con1.mark("@p-m1", 30, 118, 290, 36, pad=4) + con1.mark("@p-m2", 30, 232, 200, 36, pad=4)
          + term("@p-o", 80, 550, 1240, SRC_HIT, fs=36, lh=1.4)
          + tile("@p-a", 1400, 600, 440, 150, "armor = 1.0", 54) + txt("@p-al", 1400, 780, "a multiplier", "m", fs=46)
          + txt("@p-e", 1040, 200, "a C++ program of mine,<br>on my own machine", "m", fs=40, color="#6A9188"),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-k", 0.3, 1.03, 0.4); blurIn("#@p-e", <<practice>>);
    land("#@p-m1", <<health>>, 1.2); land("#@p-m2", <<press>>, 1.2);
    land("#@p-o", <<source-0.3>>, 1.03, 0.4);
    land("#@p-a", <<armor#2>>); blurIn("#@p-al", <<multiplier>>);
"""),

    Scene("fwrites", "Same steps as episode six. Find the health as a float, find out what writes to it, and press H. One instruction: move S S, brackets R A X plus four, X M M zero. The health is at offset four.",
          body=txt("@p-t", 80, 50, "what writes to the health?", "h", fs=72)
          + wh_list.html() + wh_list.mark("@p-m1", 66, 70, 380, 22, pad=3)
          + wh_pane.html() + wh_pane.mark("@p-m2", 6, 411, 400, 20, pad=3)
          + card("@p-a", 1260, 170, 580, 120, "rax = the player", 46, "soft")
          + card("@p-b", 1260, 320, 580, 120, "+04 = health", 50, "on")
          + txt("@p-c", 1260, 480, "rax: the 64-bit eax", "m", fs=42, color="#6A9188")
          + txt("@p-d", 80, 740, "movss [rax+04],xmm0", "h", fs=70)
          + txt("@p-e", 80, 850, "store the float in xmm0 at player + 4", "m", fs=48),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-w", 0.3, 1.03, 0.4);
    land("#@p-m1", <<one>>, 1.2); land("#@p-wp", <<one+0.3>>, 1.03, 0.4);
    wipe("#@p-d", <<move>>, 0.8); land("#@p-m2", <<move+0.4>>, 1.2);
    land("#@p-a", <<r+0.4>>); blurIn("#@p-c", <<r+0.8>>);
    land("#@p-b", <<offset-0.4>>); blurIn("#@p-e", <<move+1.0>>);
"""),

    Scene("fcode", "The whole function. Move S S: load a float from a fixed address, Find Me plus two five thousand. Cheat Engine shows its value: one point zero. Mull S S: multiply the damage by it. Load the health. Sub S S. And store.",
          body=txt("@p-t", 80, 40, "hit(), in the Memory Viewer", "h", fs=68) + fn1.html()
          + fn1.mark("@p-m1", 330, ROW(2), 260, 22, pad=2) + fn1.mark("@p-m1b", 660, ROW(2), 52, 22, pad=2)
          + fn1.mark("@p-m2", 330, ROW(4), 200, 22, pad=2) + fn1.mark("@p-m3", 330, ROW(7), 200, 22, pad=2)
          + fn1.mark("@p-m4", 330, ROW(8), 200, 22, pad=2) + fn1.mark("@p-m5", 330, ROW(11), 200, 22, pad=2)
          + card("@p-a", 1230, 160, 610, 110, "load: [findme.exe+25000]", 34, "on")
          + txt("@p-al", 1230, 285, "its value: 1.00", "m", fs=40, color="#E8490F")
          + card("@p-b", 1230, 370, 610, 100, "mulss: damage &times; it", 38, "soft")
          + card("@p-c", 1230, 500, 610, 100, "load the health", 38, "soft")
          + card("@p-d", 1230, 630, 610, 100, "subss: subtract", 38, "on")
          + card("@p-e", 1230, 760, 610, 100, "movss: store", 38, "soft"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-mv", 0.3, 1.02, 0.4);
    land("#@p-m1", <<move>>, 1.1); land("#@p-a", <<fixed-0.3>>);
    land("#@p-m1b", <<shows>>, 1.3); blurIn("#@p-al", <<shows>>);
    land("#@p-m2", <<mull>>, 1.1); land("#@p-b", <<mull>>);
    land("#@p-m3", <<load#2>>, 1.1); land("#@p-c", <<load#2>>);
    land("#@p-m4", <<sub>>, 1.1); land("#@p-d", <<sub>>);
    land("#@p-m5", <<store>>, 1.1); land("#@p-e", <<store>>);
"""),

    Scene("mult", "So that address is the multiplier. I add it to the list as a float. A hit: one hundred, down to seventy-five. Now I change the multiplier to zero point five, and take another hit. Sixty-two point five. Half the damage.",
          media=both(mult_km, mult_cm), early=False,
          body=txt("@p-t", 80, 40, "change the multiplier, not the health", "h", fs=68)
          + mult_k.mark("@p-m1", 30, 118, 290, 36, pad=4) + mult_c.mark("@p-m2", 672, 669, 70, 22, pad=4)
          + tile("@p-a", 1160, 180, 680, 150, "armor: 1 &rarr; 0.5", 60)
          + card("@p-b", 1160, 400, 680, 120, "100 &rarr; 75", 54, "soft")
          + card("@p-c", 1160, 550, 680, 120, "75 &rarr; 62.5", 54, "on")
          + txt("@p-d", 80, 790, '25 &times; 0.5 = <span class="@p-acc">12.5 per hit</span>', "h", fs=64)
          + txt("@p-e", 80, 890, "the game's own code does the multiplying", "m", fs=44, color="#6A9188"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-m1", <<hit>>, 1.2); land("#@p-b", <<seventy-five-0.3>>);
    land("#@p-m2", <<change>>, 1.3); land("#@p-a", <<zero>>);
    land("#@p-c", <<sixty-two>>);
    wipe("#@p-d", <<half>>, 0.8); blurIn("#@p-e", <<half+0.5>>);
"""),

    # ------------------------------------------------------------------ part 2: the fixed address breaks
    Scene("fixed", "Now a script, the way episode seven wrote them. Enable: at Find Me plus one zero two A, our sub S S, write four bytes of ninety: four no-ops. Disable: write the original bytes back.",
          body=txt("@p-t", 80, 50, "a script for one fixed address", "h", fs=72) + aa_fixed.html()
          + aa_fixed.mark("@p-m1", 48, AAL(2), 170, 20, pad=3) + aa_fixed.mark("@p-m2", 66, AAL(3), 150, 20, pad=3)
          + aa_fixed.mark("@p-m3", 66, AAL(7), 150, 20, pad=3)
          + card("@p-a", 1160, 170, 680, 110, "findme.exe+102A", 44, "on")
          + txt("@p-al", 1160, 295, "the subss", "m", fs=40, color="#6A9188")
          + card("@p-b", 1160, 390, 680, 110, "90 90 90 90", 50, "soft") + txt("@p-bl", 1160, 515, "four no-ops", "m", fs=40, color="#6A9188")
          + card("@p-c", 1160, 610, 680, 110, "F3 0F 5C C8", 50, "soft") + txt("@p-cl", 1160, 735, "the original bytes", "m", fs=40, color="#6A9188")
          + txt("@p-d", 80, 820, 'db = "put these bytes here"', "h", fs=60)
          + txt("@p-e", 80, 910, "the whole script: 7 lines, in Cheat Engine's Auto Assemble window", "m", fs=36, color="#6A9188"),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-aa", 0.3, 1.03, 0.4); blurIn("#@p-e", 1.2);
    land("#@p-m1", <<find>>, 1.2); land("#@p-a", <<find>>); blurIn("#@p-al", <<sub>>);
    land("#@p-m2", <<ninety-0.5>>, 1.2); land("#@p-b", <<ninety>>); blurIn("#@p-bl", <<no-ops-0.3>>);
    land("#@p-m3", <<disable>>, 1.2); land("#@p-c", <<original-0.3>>); blurIn("#@p-cl", <<original>>);
    wipe("#@p-d", <<ninety+0.6>>, 0.8);
"""),

    Scene("fixedon", "I tick it, and take two hits. The counter says four, then five. The health stays at fifty. "
                     "I untick it, and the next hit costs twenty-five again.",
          media=both(fix_km, fix_cm), early=False,
          body=txt("@p-t", 80, 40, "build 1: the script works", "h", fs=72)
          + fix_c.mark("@p-m1", 4, 694, 30, 22, pad=4) + fix_k.mark("@p-m2", 190, 118, 430, 36, pad=4)
          + tile("@p-a", 1160, 180, 680, 150, "ticked", 70)
          + card("@p-b", 1160, 400, 680, 120, "hits: 4, 5", 54, "soft")
          + card("@p-c", 1160, 550, 680, 120, "health: 50", 54, "on")
          + txt("@p-d", 80, 800, "unticked: the next hit costs 25 again", "m", fs=52)
          + tag("@p-g", 80, 890, "in between: one more hit at 0.5 (62.5 &rarr; 50, hit 3), then armor set back to 1", 30),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g", 0.4);
    land("#@p-m1", <<tick>>, 1.3); land("#@p-a", <<tick+0.2>>);
    land("#@p-m2", <<counter>>, 1.1); land("#@p-b", <<four>>); land("#@p-c", <<fifty-0.3>>);
    blurIn("#@p-d", <<untick>>);
"""),

    Scene("update", "Then the program gets an update. Build two has one new function, rest, and one new key for it. "
                    "Nothing about taking a hit was touched.",
          body=txt("@p-t", 80, 50, "the update: build 2", "h", fs=76)
          + term("@p-o", 80, 180, 1000, SRC_REST, fs=34, lh=1.42)
          + con2.html() + con2.mark("@p-m1", 548, 232, 130, 36, pad=4) + con2.mark("@p-m0", 378, 42, 140, 36, pad=4)
          + tile("@p-a", 1100, 500, 360, 120, "+1 function", 40)
          + card("@p-b", 1480, 500, 360, 110, "+1 key: E", 42, "soft")
          + txt("@p-d", 80, 760, 'hit() itself: <span class="@p-acc">not one character changed</span>', "h", fs=56),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-o", 0.4, 1.03, 0.4);
    land("#@p-k", <<build-0.3>>, 1.03, 0.4); land("#@p-m0", <<build>>, 1.2);
    land("#@p-a", <<function-0.3>>); land("#@p-m1", <<key-0.2>>, 1.2); land("#@p-b", <<key>>);
    blurIn("#@p-d", <<nothing>>);
"""),

    Scene("moved", "Now the same address in both builds. Build one, plus one zero two A: our sub S S. Build two, the same address: a move S S, in the middle of the new function. Our sub S S moved sixty hex down, to plus one zero eight A.",
          body=txt("@p-t", 80, 40, "the address moved", "h", fs=72)
          + tag("@p-g1", 80, 150, "build 1", 36) + mvA.html() + mvA.mark("@p-m1", 2, ROW(8), 520, 22, pad=3)
          + tag("@p-g2", 80, 390, "build 2: the same address", 36) + mvB.html() + mvB.mark("@p-m2", 2, ROW(8), 520, 22, pad=3)
          + tag("@p-g3", 80, 630, "build 2: where it went", 36) + mvC.html() + mvC.mark("@p-m3", 2, ROW(8), 520, 22, pad=3)
          + tile("@p-a", 1340, 220, 500, 130, "+102A", 70) + txt("@p-al", 1340, 370, "subss", "m", fs=44)
          + card("@p-b", 1340, 460, 500, 130, "+102A", 70, "soft") + txt("@p-bl", 1340, 605, "part of rest()", "m", fs=44, color="#E8490F")
          + tile("@p-c", 1340, 700, 500, 130, "+108A", 70) + txt("@p-cl", 1340, 850, "102A + 60 (hex)", "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-g1", 0.4); land("#@p-sa", 0.5, 1.02, 0.4);
    land("#@p-m1", <<sub>>, 1.1); land("#@p-a", <<sub-0.6>>); blurIn("#@p-al", <<sub>>);
    land("#@p-g2", <<build#2-0.3>>); land("#@p-sb", <<build#2>>, 1.02, 0.4); land("#@p-m2", <<move>>, 1.1); land("#@p-b", <<move-0.6>>); blurIn("#@p-bl", <<middle>>);
    land("#@p-g3", <<our#2-0.3>>); land("#@p-sc", <<our#2>>, 1.02, 0.4); land("#@p-m3", <<moved>>, 1.1); land("#@p-c", <<plus#2>>); blurIn("#@p-cl", <<sixty>>);
"""),

    Scene("broken", "The old script does not know that. It ticks without a complaint, and writes its four no-ops over the wrong instruction. "
                    "That one was five bytes long. Its last byte is left behind, and what follows is nonsense.",
          body=txt("@p-t", 80, 40, "four no-ops in the wrong place", "h", fs=72)
          + tag("@p-g1", 80, 150, "build 2, before", 36) + brA.html() + brA.mark("@p-m1", 2, ROW(8), 500, 22, pad=3)
          + tag("@p-g2", 80, 435, "build 2, the old script ticked", 36) + brB.html()
          + brB.mark("@p-m2", 2, ROW(8), 380, 88, pad=3) + brB.mark("@p-m3", 2, ROW(12), 520, 66, pad=3)
          + card("@p-a", 1270, 215, 570, 120, "F3 0F 10 40 04", 46, "soft") + txt("@p-al", 1270, 350, "five bytes", "m", fs=42)
          + card("@p-b", 1270, 500, 570, 120, "90 90 90 90", 50, "on") + txt("@p-bl", 1270, 635, "four bytes", "m", fs=42)
          + tile("@p-c", 1270, 730, 570, 130, "04 + ... = ?", 54) + txt("@p-cl", 1270, 880, "nonsense", "m", fs=44, color="#E8490F"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-g1", 0.4); land("#@p-sa", 0.5, 1.02, 0.4);
    land("#@p-g2", <<ticks-0.3>>); land("#@p-sb", <<ticks>>, 1.02, 0.4);
    land("#@p-m2", <<four>>, 1.05); land("#@p-b", <<four>>); blurIn("#@p-bl", <<four+0.3>>);
    land("#@p-m1", <<five-0.3>>, 1.1); land("#@p-a", <<five-0.2>>); blurIn("#@p-al", <<five>>);
    land("#@p-m3", <<last>>, 1.05); land("#@p-c", <<last+0.3>>); blurIn("#@p-cl", <<nonsense-0.3>>);
"""),

    Scene("crash", "And the script does not even do its job. A hit still costs twenty-five. Then I press E, to rest. "
                   "The program walks into the nonsense, and dies: illegal instruction.",
          media=brk_m, early=False,
          body=txt("@p-t", 80, 40, "build 2: the old script, ticked", "h", fs=72)
          + brk_k.mark("@p-m1", 30, 232, 720, 36, pad=4)
          + card("@p-a", 1160, 180, 680, 120, "H: 50 &rarr; 25", 54, "soft") + txt("@p-al", 1160, 315, "the hit still counts", "m", fs=42)
          + tile("@p-b", 1160, 430, 680, 150, "E: dead", 70)
          + txt("@p-c", 1160, 610, "exit code -1073741795<br>= C000001D<br>= illegal instruction", "m", fs=42)
          + txt("@p-d", 80, 620, "a wrong address does not fail politely:", "h", fs=50)
          + txt("@p-e", 80, 700, '<span class="@p-acc">it damages other code</span>', "h", fs=60)
          + tag("@p-g", 80, 815, "same run as the signature test at 6:28, recorded after it:", 32)
          + tag("@p-g2", 80, 875, "hits 2 and 3 were blocked by that script (now off): 4 hits, health 50", 32),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g", 0.4); land("#@p-g2", 0.6);
    land("#@p-a", <<hit>>); blurIn("#@p-al", <<twenty-five-0.3>>);
    land("#@p-b", <<dies-0.3>>); land("#@p-m1", <<dies>>, 1.2); blurIn("#@p-c", <<illegal>>);
    wipe("#@p-d", <<walks>>, 0.7); wipe("#@p-e", <<walks+0.6>>, 0.7);
"""),

    Scene("bytes", "But look at the bytes. Build one. Build two. F three, zero F, five C, C eight. The address moved. The bytes did not. So do not remember where the code is. Remember what it looks like.",
          body=txt("@p-t", 80, 40, "the address moved. the bytes did not.", "h", fs=70)
          + tag("@p-g1", 80, 150, "build 1", 36) + byA.html() + byA.mark("@p-m1", 152, ROW(8), 170, 88, pad=3)
          + tag("@p-g2", 80, 460, "build 2", 36) + byB.html() + byB.mark("@p-m2", 152, ROW(8), 170, 88, pad=3)
          + cells("@p-x", 1400, 230, ["F3", "0F"], size=190, gap=24) + cells("@p-y", 1400, 450, ["5C", "C8"], size=190, gap=24)
          + txt("@p-d", 80, 790, "do not remember where the code is.", "h", fs=56)
          + txt("@p-e", 80, 870, '<span class="@p-acc">remember what it looks like.</span>', "h", fs=64),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-g1", 0.4); land("#@p-sa", 0.5, 1.02, 0.4); land("#@p-m1", <<build>>, 1.05);
    land("#@p-g2", <<build#2-0.3>>); land("#@p-sb", <<build#2-0.2>>, 1.02, 0.4); land("#@p-m2", <<build#2+0.2>>, 1.05);
    each(".c-@p-x", <<f>>, 0.3); each(".c-@p-y", <<five>>, 0.3);
    wipe("#@p-d", <<so>>, 0.8); wipe("#@p-e", <<remember#2>>, 0.8);
"""),

    # ------------------------------------------------------------------ signatures
    Scene("aob", "Cheat Engine can search for that. Value type: array of byte. Writable must not be ticked: code is not writable memory. I type our instruction and the lines after it, twenty-three bytes, and scan. Found: one. Plus one zero two A.",
          body=txt("@p-t", 80, 40, "search for the bytes: Array of byte", "h", fs=70) + opts.html()
          + opts.mark("@p-m1", 1128, 264, 300, 24, pad=3) + opts.mark("@p-m2", 1150, 394, 90, 20, pad=3) + opts.mark("@p-m3", 1150, 348, 272, 42, pad=3)
          + sig("@p-s", 80, 560, SIG_NAIVE, fs=40, w=1760)
          + shot("@p-f", "scan_b1_naive", 80, 690, 1100, FOUND).html()
          + shot("@p-f", "scan_b1_naive", 80, 690, 1100, FOUND).mark("@p-m4", 0, 112, 70, 18, pad=4)
          + card("@p-a", 960, 170, 880, 100, "Value Type: Array of byte", 40, "on")
          + card("@p-b", 960, 295, 880, 100, "Writable: not ticked (code is read-only)", 30, "soft")
          + card("@p-c", 960, 420, 880, 100, "Start / Stop: the module findme.exe", 32, "soft")
          + tile("@p-n", 1260, 730, 580, 130, "Found: 1", 70)
          + txt("@p-nl", 1260, 885, "build 1: findme.exe+102A", "m", fs=38),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-o", 0.3, 1.03, 0.4);
    land("#@p-m1", <<array-0.3>>, 1.1); land("#@p-a", <<array>>);
    land("#@p-m2", <<writable>>, 1.2); land("#@p-b", <<writable+0.3>>);
    land("#@p-m3", <<code>>, 1.1); land("#@p-c", <<code+0.3>>);
    land("#@p-s", <<type#2-0.2>>, 1.02, 0.4);
    land("#@p-f", <<scan-0.2>>, 1.02, 0.4); land("#@p-m4", <<found>>, 1.3); land("#@p-n", <<found>>); blurIn("#@p-nl", <<plus>>);
"""),

    Scene("why", "The same scan in build two. Found: zero. Compare the builds: the difference is inside this instruction. It reads a global counter, and its last four bytes are the distance from the instruction to the counter. The code moved. The counter did not. So the distance changed.",
          body=txt("@p-t", 80, 40, "build 2: Found 0. what changed?", "h", fs=68)
          + shot("@p-fs", "scan_b2_naive", 80, 650, 560, (0, 108, 300, 60)).html()
          + tag("@p-g1", 80, 150, "build 1", 36) + dfA.html() + dfA.mark("@p-m1", 192, ROW(12), 74, 22, pad=3)
          + tag("@p-g2", 80, 390, "build 2", 36) + dfB.html() + dfB.mark("@p-m2", 192, ROW(12), 74, 22, pad=3)
          + card("@p-a", 1340, 215, 500, 120, "2F 4B 02 00", 50, "soft") + card("@p-b", 1340, 455, 500, 120, "CF 4A 02 00", 50, "on")
          + txt("@p-c", 1340, 600, "= the distance<br>to the counter", "m", fs=40)
          + txt("@p-d", 700, 670, "the same scan, build 2", "m", fs=40, color="#6A9188")
          + txt("@p-e", 80, 830, 'the code moved, the data did not: <span class="@p-acc">the distance changed</span>', "h", fs=50)
          + txt("@p-f", 80, 910, "24B2F - 24ACF = 60 (hex): exactly how far the code moved", "m", fs=40),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-fs", <<found-0.3>>, 1.03, 0.4);
    land("#@p-g1", <<compare-0.3>>); land("#@p-sa", <<compare-0.2>>, 1.02, 0.4); land("#@p-g2", <<compare>>); land("#@p-sb", <<compare+0.1>>, 1.02, 0.4);
    land("#@p-m1", <<four>>, 1.2); land("#@p-m2", <<four+0.3>>, 1.2); land("#@p-a", <<four+0.2>>); land("#@p-b", <<four+0.5>>);
    blurIn("#@p-d", <<found>>); blurIn("#@p-c", <<distance-0.3>>);
    wipe("#@p-e", <<code>>, 0.9); blurIn("#@p-f", <<distance#2-0.4>>);
"""),

    Scene("wild", "So those four bytes become wildcards: two question marks each, meaning any byte. "
                  "Build two: found one, at plus one zero eight A. Build one: found one, at plus one zero two A. One signature. Both builds.",
          body=txt("@p-t", 80, 40, "wildcards: ?? = any byte", "h", fs=72)
          + sig("@p-s", 80, 180, SIG_WILD, fs=40, w=1760)
          + tag("@p-g2", 80, 330, "build 2", 36) + f2w.html() + f2w.mark("@p-m2", 6, 158, 140, 18, pad=4)
          + tag("@p-g1", 980, 330, "build 1", 36) + f1w.html() + f1w.mark("@p-m1", 6, 158, 140, 18, pad=4)
          + tile("@p-a", 80, 600, 860, 130, "Found: 1 &nbsp;+108A", 60) + tile("@p-b", 980, 600, 860, 130, "Found: 1 &nbsp;+102A", 60)
          + txt("@p-d", 80, 810, 'one signature, <span class="@p-acc">both builds</span>', "h", fs=70),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-s", 0.4, 1.02, 0.4);
    land("#@p-g2", <<build-0.3>>); land("#@p-f", <<build-0.2>>, 1.02, 0.4); land("#@p-m2", <<plus>>, 1.2); land("#@p-a", <<found#1>>);
    land("#@p-g1", <<build#2-0.3>>); land("#@p-f1", <<build#2-0.2>>, 1.02, 0.4); land("#@p-m1", <<plus#2>>, 1.2); land("#@p-b", <<found#2>>);
    wipe("#@p-d", <<one#6>>, 0.8);
"""),

    Scene("which", "Which bytes need a wildcard? The target of a call or a long jump. The address of a global. The opcode itself is stable, and so, usually, is a small offset inside a structure, like our plus four.",
          body=txt("@p-t", 190, 80, "which bytes change in a rebuild?", "h", fs=76)
          + card("@p-a", 190, 260, 760, 120, "call / jmp target", 46, "soft") + card("@p-a1", 1000, 260, 420, 120, "E8 ?? ?? ?? ??", 38) + tile("@p-a2", 1470, 255, 300, 130, "??", 70)
          + card("@p-b", 190, 420, 760, 120, "address of a global", 46, "soft") + card("@p-b1", 1000, 420, 420, 120, "8B 05 ?? ?? ?? ??", 34) + tile("@p-b2", 1470, 415, 300, 130, "??", 70)
          + card("@p-c", 190, 620, 760, 120, "the opcode", 46, "soft") + card("@p-c1", 1000, 620, 420, 120, "F3 0F 5C", 42) + card("@p-c2", 1470, 620, 300, 120, "keep", 50, "on")
          + card("@p-d", 190, 780, 760, 120, "offset in a structure", 46, "soft") + card("@p-d1", 1000, 780, 420, 120, "... 40 04", 42) + card("@p-d2", 1470, 780, 300, 120, "keep*", 50, "on")
          + txt("@p-e", 190, 925, "* until the structure itself changes", "m", fs=34, color="#6A9188"),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-a", <<target-0.3>>); land("#@p-a1", <<call>>); land("#@p-a2", <<call+0.4>>);
    land("#@p-b", <<global-0.5>>); land("#@p-b1", <<global>>); land("#@p-b2", <<global+0.4>>);
    land("#@p-c", <<opcode-0.3>>); land("#@p-c1", <<opcode>>); land("#@p-c2", <<stable>>);
    land("#@p-d", <<small-0.3>>); land("#@p-d1", <<offset>>); land("#@p-d2", <<structure>>); blurIn("#@p-e", <<structure+0.3>>);
"""),

    Scene("short", "How long should it be? Try only the four bytes of the instruction itself. Found: two. The second is the sprint function, which subtracts the same way. Add neighbouring bytes until exactly one result is left.",
          body=txt("@p-t", 80, 40, "too short: more than one result", "h", fs=72)
          + sig("@p-s", 80, 200, "F3 0F 5C C8", fs=56, w=560) + fshort.html()
          + fshort.mark("@p-m0", 0, 112, 70, 18, pad=4) + fshort.mark("@p-m1", 6, 158, 140, 18, pad=3) + fshort.mark("@p-m2", 6, 179, 140, 18, pad=3)
          + tile("@p-n", 1260, 410, 580, 150, "Found: 2", 76)
          + txt("@p-a", 1260, 590, "+102A: hit()", "m", fs=44) + txt("@p-b", 1260, 660, "+107A: sprint()", "m", fs=44, color="#E8490F")
          + txt("@p-d", 80, 760, "long enough to be unique:", "h", fs=56)
          + txt("@p-e", 80, 840, '<span class="@p-acc">exactly one result</span>, in the module', "h", fs=60),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-s", <<four-0.3>>, 1.03, 0.4);
    land("#@p-f", <<found-0.4>>, 1.02, 0.4); land("#@p-m0", <<found>>, 1.3); land("#@p-n", <<two>>);
    land("#@p-m1", <<two+0.3>>, 1.1); blurIn("#@p-a", <<two+0.3>>);
    land("#@p-m2", <<second>>, 1.1); blurIn("#@p-b", <<sprint>>);
    wipe("#@p-d", <<add>>, 0.7); wipe("#@p-e", <<exactly-0.3>>, 0.7);
"""),

    Scene("script", "Now the script. One new line. A O B scan module: search the module Find Me dot E X E for these bytes, and call the place HIT. Register symbol keeps that name, so the disable part finds the place again. And where the fixed address stood, it now says HIT.",
          body=txt("@p-t", 80, 40, "the script, with a signature", "h", fs=68) + aa_aob.html()
          + aa_aob.mark("@p-m1", 48, AAL(2), 990, 20, pad=3) + aa_aob.mark("@p-m2", 48, AAL(3), 200, 20, pad=3)
          + aa_aob.mark("@p-m3", 48, AAL(5), 44, 20, pad=3) + aa_aob.mark("@p-m3b", 48, AAL(9), 44, 20, pad=3)
          + card("@p-a", 80, 640, 560, 110, "aobscanmodule", 46, "on") + txt("@p-al", 670, 650, "find the bytes,<br>name the place", "m", fs=36)
          + card("@p-b", 80, 780, 560, 110, "registersymbol", 46, "soft") + txt("@p-bl", 670, 805, "keep the name for [DISABLE]", "m", fs=36)
          + txt("@p-c", 1300, 650, "HIT: instead of<br>findme.exe+102A:", "m", fs=38, color="#E8490F")
          + txt("@p-e", 80, 920, "the whole script: 12 lines. unregistersymbol forgets the name again", "m", fs=34, color="#6A9188"),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-aa", 0.3, 1.02, 0.4); blurIn("#@p-e", 1.2);
    land("#@p-m1", <<a>>, 1.03); land("#@p-a", <<a>>); blurIn("#@p-al", <<search>>);
    land("#@p-m2", <<register>>, 1.1); land("#@p-b", <<register>>); blurIn("#@p-bl", <<keeps>>);
    land("#@p-m3", <<where>>, 1.3); land("#@p-m3b", <<where+0.3>>, 1.3); blurIn("#@p-c", <<where>>);
"""),

    Scene("aobon", "Build two, the signature script. Ticked: two hits, the counter moves on, the health stays at seventy-five. "
                   "Unticked: fifty. And the very same script works in build one.",
          media=both(aob_km, aob_cm), early=False,
          body=txt("@p-t", 80, 40, "build 2: the signature script works", "h", fs=68)
          + aob_c.mark("@p-m1", 4, 718, 30, 22, pad=4) + aob_k.mark("@p-m2", 190, 118, 430, 36, pad=4)
          + tile("@p-a", 1160, 180, 680, 150, "ticked", 70)
          + card("@p-b", 1160, 400, 680, 120, "hits: 2, 3", 54, "soft")
          + card("@p-c", 1160, 550, 680, 120, "health: 75", 54, "on")
          + txt("@p-d", 80, 830, 'the same script: <span class="@p-acc">build 1 and build 2</span>', "h", fs=58)
          + tag("@p-g", 80, 920, "a fresh run of build 2: one hit before ticking, 100 &rarr; 75", 30),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g", 0.4);
    land("#@p-m1", <<ticked>>, 1.3); land("#@p-a", <<ticked>>);
    land("#@p-m2", <<counter>>, 1.1); land("#@p-b", <<counter>>); land("#@p-c", <<seventy-five-0.3>>);
    wipe("#@p-d", <<very-0.3>>, 0.8);
"""),

    Scene("template", "Cheat Engine can write this for you: Template, A O B Injection. It chooses a signature by itself. Always read it. If it holds an address, put question marks there, and scan to check it is still unique.",
          body=txt("@p-t", 80, 40, "Template &rarr; AOB Injection", "h", fs=72) + tmpl.html()
          + tmpl.mark("@p-m1", 48, 43, 830, 20, pad=3) + tmpl.mark("@p-m2", 48, 303, 130, 60, pad=3)
          + tag("@p-g", 80, 690, "Cheat Engine's own template for findme.exe+102A (shortened: comments and [DISABLE] cut)", 28)
          + txt("@p-a", 1000, 780, "its signature: 17 bytes", "m", fs=40, color="#6A9188")
          + txt("@p-b", 1000, 850, "jmp newmem: episode 7", "m", fs=40, color="#6A9188")
          + txt("@p-c", 80, 770, "1. read the signature it chose", "m", fs=42)
          + txt("@p-d", 80, 840, '2. an address inside? <span class="@p-acc">??</span>', "m", fs=42)
          + txt("@p-e", 80, 910, "3. scan: still exactly one result?", "m", fs=42),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-aa", 0.3, 1.02, 0.4); land("#@p-g", 1.0);
    land("#@p-m1", <<chooses>>, 1.03); blurIn("#@p-a", <<chooses>>);
    land("#@p-m2", <<always-0.6>>, 1.1); blurIn("#@p-b", <<always-0.6>>);
    blurIn("#@p-c", <<always>>); blurIn("#@p-d", <<holds-0.3>>); blurIn("#@p-e", <<scan-0.3>>);
"""),

    # ------------------------------------------------------------------ the game
    Scene("gbytes", "Back to the game, and to the line from episode three: D E C, brackets E A X. Two bytes: F F, zero eight. "
                    "As a signature, that is hopeless. Found: fifty-three.",
          body=txt("@p-t", 80, 40, "AssaultCube: the line that takes a round", "h", fs=66) + gam.html()
          + gam.mark("@p-m1", 2, ROW(8), 440, 22, pad=3)
          + cells("@p-x", 1260, 620, ["FF", "08"], size=170, gap=24)
          + gshort.html() + gshort.mark("@p-m2", 0, 112, 80, 18, pad=4)
          + tile("@p-n", 1260, 830, 580, 130, "Found: 53", 66)
          + txt("@p-d", 80, 700, "ac_client.exe+C73EF &nbsp; FF 08 &nbsp; dec [eax]", "m", fs=44)
          + txt("@p-e", 80, 790, "two bytes are not a signature", "h", fs=56),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-mv", 0.3, 1.02, 0.4);
    land("#@p-m1", <<d>>, 1.1); blurIn("#@p-d", <<d>>);
    each(".c-@p-x", <<f>>, 0.3);
    wipe("#@p-e", <<hopeless-0.6>>, 0.7);
    land("#@p-f", <<found-0.3>>, 1.02, 0.4); land("#@p-m2", <<found>>, 1.3); land("#@p-n", <<fifty-three>>);
"""),

    Scene("gsix", "So add the next instruction, the L E A. Six bytes. Found: one. A C client dot E X E, plus C seven three E F.",
          body=txt("@p-t", 80, 40, "six bytes: exactly one result", "h", fs=72)
          + mvrows("@p-mv", "g_mv_ammo", 8, 2, 80, 170, 1000, cols=500).html()
          + mvrows("@p-mv", "g_mv_ammo", 8, 2, 80, 170, 1000, cols=500).mark("@p-m1", 152, ROW(8), 110, 44, pad=3)
          + gval.html() + gsix.html() + gsix.mark("@p-m2", 6, 158, 180, 18, pad=4) + gsix.mark("@p-m0", 0, 112, 70, 18, pad=4)
          + cells("@p-x", 1140, 180, ["FF", "08"], size=110, gap=12) + cells("@p-y", 1140, 310, ["8D", "44", "24", "1C"], size=110, gap=12)
          + tile("@p-n", 1140, 570, 700, 140, "Found: 1", 76)
          + txt("@p-d", 80, 800, "ac_client.exe+C73EF", "h", fs=76)
          + txt("@p-e", 80, 900, "found by its bytes, not by its address", "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-mv", 0.3, 1.02, 0.4); each(".c-@p-x", 0.6, 0.2);
    land("#@p-m1", <<next>>, 1.1); each(".c-@p-y", <<l>>, 0.2);
    land("#@p-v", <<six-0.3>>, 1.02, 0.4);
    land("#@p-f", <<found-0.3>>, 1.02, 0.4); land("#@p-m0", <<found>>, 1.3); land("#@p-n", <<one>>);
    land("#@p-m2", <<a#2>>, 1.1); wipe("#@p-d", <<a#2>>, 1.0); blurIn("#@p-e", <<plus>>);
"""),

    Scene("gscript", "Here is episode seven's cheat as a signature script. A few more bytes, up to the call, whose target is four wildcards. Enable writes two no-ops. Disable writes F F, zero eight back.",
          body=txt("@p-t", 80, 40, "the game's script, by signature", "h", fs=70) + g_aa.html()
          + g_aa.mark("@p-m1", 380, AAL(2), 330, 20, pad=3) + g_aa.mark("@p-m2", 708, AAL(2), 120, 20, pad=3)
          + g_aa.mark("@p-m3", 66, AAL(6), 90, 20, pad=3) + g_aa.mark("@p-m4", 66, AAL(10), 90, 20, pad=3)
          + card("@p-a", 80, 660, 540, 110, "E8 = call", 46, "soft") + txt("@p-al", 650, 685, "its target: ?? ?? ?? ??", "m", fs=40)
          + card("@p-b", 80, 800, 540, 110, "90 90", 50, "on") + txt("@p-bl", 650, 825, "instead of FF 08: no round is taken", "m", fs=40)
          + txt("@p-e", 1300, 700, "the whole script:<br>12 lines", "m", fs=34, color="#6A9188"),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-aa", 0.3, 1.02, 0.4); blurIn("#@p-e", 1.2);
    land("#@p-m1", <<bytes-0.3>>, 1.03);
    land("#@p-m2", <<target>>, 1.2); land("#@p-a", <<call>>); blurIn("#@p-al", <<wildcards-0.3>>);
    land("#@p-m3", <<enable>>, 1.2); land("#@p-b", <<two>>); blurIn("#@p-bl", <<no-ops>>);
    land("#@p-m4", <<disable>>, 1.2);
"""),

    Scene("gon", "Ticked. I fire, and keep firing. The magazine stays at eighteen.",
          media=both(gon_gm, gon_cm), early=False,
          body=txt("@p-t", 80, 40, "ticked: the magazine stays", "h", fs=72)
          + gon_g.mark("@p-m1", *AMMO) + gon_c.mark("@p-m2", 4, 694, 30, 22, pad=4)
          + tile("@p-a", 1140, 360, 700, 170, "18", 110)
          + txt("@p-al", 1140, 560, "the script found +C73EF<br>by itself", "m", fs=42),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-m2", <<ticked>>, 1.3);
    land("#@p-m1", <<magazine>>, 1.3); land("#@p-a", <<eighteen-0.3>>); blurIn("#@p-al", <<keep>>);
"""),

    Scene("goff", "Unticked: the original bytes are back, and every shot costs a round again. If this game is ever rebuilt, this script has a good chance of still working.",
          media=both(goff_gm, goff_cm), early=False,
          body=txt("@p-t", 80, 40, "unticked: it counts down again", "h", fs=72)
          + goff_g.mark("@p-m1", *AMMO) + goff_c.mark("@p-m2", 4, 694, 30, 22, pad=4)
          + card("@p-a", 1140, 360, 700, 120, "FF 08 is back", 50, "soft")
          + txt("@p-d", 1140, 540, "after a rebuild:", "m", fs=44)
          + card("@p-b", 1140, 620, 700, 110, "a fixed address: broken", 40, "soft")
          + card("@p-c", 1140, 760, 700, 110, "a signature: a good chance", 38, "on")
          + txt("@p-e", 80, 880, "automatic fire: a click here costs two or three rounds", "m", fs=36, color="#6A9188"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-m2", <<unticked>>, 1.3); land("#@p-a", <<original-0.3>>);
    land("#@p-m1", <<shot-0.2>>, 1.3); blurIn("#@p-e", <<shot>>);
    blurIn("#@p-d", <<rebuilt-0.4>>); land("#@p-b", <<rebuilt>>); land("#@p-c", <<chance-0.4>>);
"""),

    # ------------------------------------------------------------------ when it still breaks
    Scene("still", "A signature does not survive everything. If an update changes the instructions themselves, the scan finds nothing, and Cheat Engine says so. Then you find the code again: scan for the value, find out what writes to it, and take a new signature.",
          body=txt("@p-t", 80, 40, "when the code itself changed", "h", fs=72) + err.html()
          + tag("@p-g", 80, 520, "real message: the signature without wildcards, in build 2", 30)
          + txt("@p-c", 960, 200, "no match = no write.<br>nothing gets damaged.", "m", fs=44)
          + card("@p-a", 80, 640, 540, 130, "scan for the value", 40, "soft") + txt("@p-al", 80, 785, "episode 5", "m", fs=36, color="#6A9188")
          + bar("@p-b1", 620, 698, 70, 14)
          + card("@p-b", 690, 640, 540, 130, "what writes to it?", 40, "soft") + txt("@p-bl", 690, 785, "episode 6", "m", fs=36, color="#6A9188")
          + bar("@p-b2", 1230, 698, 70, 14)
          + card("@p-d", 1300, 640, 540, 130, "new signature", 44, "on") + txt("@p-dl", 1300, 785, "episode 7 and today", "m", fs=36, color="#6A9188")
          + txt("@p-e", 80, 880, "several scripts for one object broke together? its structure probably grew", "m", fs=36),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-er", <<nothing-0.6>>, 1.03, 0.4); land("#@p-g", <<nothing>>);
    blurIn("#@p-c", <<says>>);
    land("#@p-a", <<scan#2>>); blurIn("#@p-al", <<scan#2+0.2>>);
    wipe("#@p-b1", <<writes-0.6>>, 0.2); land("#@p-b", <<writes-0.4>>); blurIn("#@p-bl", <<writes>>);
    wipe("#@p-b2", <<take-0.2>>, 0.2); land("#@p-d", <<take>>); blurIn("#@p-dl", <<new>>);
    blurIn("#@p-e", <<again>>);
"""),

    # ------------------------------------------------------------------ recap of the track, practice, next
    Scene("recap", "That closes the Cheat Engine track. Scan memory for a value. Follow the code to a pointer, and save it in a table. Change the instruction, and wrap that change in a script. And find the code by a signature, so the script survives an update.",
          body=txt("@p-t", 190, 60, "the Cheat Engine track", "h", fs=90)
          + card("@p-a", 190, 220, 300, 110, "ep 5", 50, "soft") + txt("@p-al", 540, 245, "scan memory for a value", "m", fs=50)
          + card("@p-b", 190, 350, 300, 110, "ep 6", 50, "soft") + txt("@p-bl", 540, 375, "a pointer that survives a restart", "m", fs=50)
          + card("@p-c", 190, 480, 300, 110, "ep 6", 50, "soft") + txt("@p-cl", 540, 505, "a cheat table, and hotkeys", "m", fs=50)
          + card("@p-d", 190, 610, 300, 110, "ep 7", 50, "soft") + txt("@p-dl", 540, 635, "change the instruction itself", "m", fs=50)
          + card("@p-e", 190, 740, 300, 110, "ep 7", 50, "soft") + txt("@p-el", 540, 765, "a script: enable and disable", "m", fs=50)
          + card("@p-f", 190, 870, 300, 110, "ep 8", 50, "on") + txt("@p-fl", 540, 895, '<span class="@p-acc">a signature: survive an update</span>', "m", fs=50),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-a", <<scan-0.3>>); blurIn("#@p-al", <<scan>>);
    land("#@p-b", <<follow-0.3>>); blurIn("#@p-bl", <<pointer-0.3>>);
    land("#@p-c", <<save-0.3>>); blurIn("#@p-cl", <<table-0.3>>);
    land("#@p-d", <<change-0.3>>); blurIn("#@p-dl", <<instruction-0.3>>);
    land("#@p-e", <<wrap-0.3>>); blurIn("#@p-el", <<script-0.3>>);
    land("#@p-f", <<signature-0.6>>); blurIn("#@p-fl", <<signature>>);
"""),

    Scene("practice", "Your practice. Find me dot C P P is in the description. Build both versions, and write a signature that finds the sub S S of the sprint function: exactly one result, in both builds. Run Find Me with the word answer to check.",
          body=txt("@p-t", 80, 40, "practice", "h", fs=96)
          + tag("@p-g", 620, 70, "findme.cpp + build_both.bat: link in the description", 34)
          + txt("@p-a", 80, 200, "1. build both versions", "m", fs=48)
          + txt("@p-b", 80, 280, "2. a signature for the subss of sprint()", "m", fs=48)
          + txt("@p-c", 80, 360, '3. <span class="@p-acc">exactly one result, in both builds</span>', "m", fs=48)
          + term("@p-o", 80, 480, 1200, ANSWER, fs=36, lh=1.42)
          + txt("@p-d", 1340, 520, "the answer key:<br>your one result<br>must be this<br>address", "m", fs=44),
          js="""
    wipe("#@p-t", <<practice-0.2>>, 0.5);
    land("#@p-g", <<description-0.4>>); blurIn("#@p-a", <<build-0.3>>);
    blurIn("#@p-b", <<write>>); blurIn("#@p-c", <<exactly>>);
    land("#@p-o", <<exactly+0.6>>, 1.02, 0.4); blurIn("#@p-d", <<run-0.3>>);
"""),

    Scene("next", "Until now, Cheat Engine did all of this for us: reading memory, writing it, scanning it for bytes. "
                  "Next, we stop borrowing the tool, and write our own trainer: a small program in C plus plus that does the same from the outside. "
                  "One question before you go: which value would your first trainer change? Tell me in the comments. See you there.",
          body=txt("@p-s", 192, 150, "WHAT COMES NEXT", "m", fs=64)
          + txt("@p-a", 192, 250, "Your own trainer,", "h", fs=120) + txt("@p-b", 192, 390, 'in <span class="@p-acc">C++</span>', "h", fs=120)
          + card("@p-x", 192, 580, 420, 120, "read memory", 44, "soft") + card("@p-y", 652, 580, 420, 120, "write memory", 44, "soft")
          + card("@p-z", 1112, 580, 520, 120, "scan for bytes", 44, "soft")
          + txt("@p-c", 192, 740, "what Cheat Engine did for us, written by you", "m", fs=44)
          + txt("@p-q", 192, 850, 'Which value would your first trainer change?<br><span class="@p-acc">Tell me in the comments.</span>', "m", fs=46),
          js="""
    blurIn("#@p-s", 0.3);
    land("#@p-x", <<reading>>); land("#@p-y", <<writing>>); land("#@p-z", <<scanning>>);
    wipe("#@p-a", <<trainer-0.4>>, 0.6); wipe("#@p-b", <<c-0.3>>, 0.5);
    blurIn("#@p-c", <<outside-0.3>>);
    blurIn("#@p-q", <<question-0.2>>);
"""),
]

if __name__ == "__main__":
    build(__file__, scenes, "Game Hacking from Scratch 8: Scripts That Survive an Update")
