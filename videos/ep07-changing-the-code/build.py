"""Game Hacking from Scratch, episode 7: Changing the Code (code injection and scripts + shared code and structures).

Long-form YouTube episode. Every screenshot, recording and number is real and from one run of AssaultCube 1.3.0.2 (open source,
offline, first an empty map, then a bot match in the same process) with Cheat Engine attached: the Memory Viewer, "Replace with
code that does nothing", the code list, Auto Assemble and its Code injection template, "Find out what addresses this instruction
accesses", "Show register states" and Dissect data/structures. Raw captures: lab/shots/ep07 (lab/ep07_run.py); prep_clips.py cuts
the recordings.   Run: python build.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from kit import Scene, Shot, bar, build, card, cells, fit_clip, tag, term, tile, txt  # noqa: E402,F401

A = Path(__file__).resolve().parent / "assets"
S = lambda name: A / f"shots/{name}.png"  # noqa: E731

# ---- this run (read from the live process) ----
PLAYER, MAG = "008D6B08", "008D6C48"
BOT_EDI, BOT_EAX = "0B6878B8", "0B6879F0"
GAME = (1582, 930)
HUD = (476, 856, 200, 62)            # the ammo counter in the game window

# ---- Memory Viewer disassembler: the header is at y=88, rows are 22 px from y=112; the dec line is row 8 ----
ROW = lambda k: 112 + 22 * k         # noqa: E731
DEC = 8


def mv(id, name, rows, x, y, w, first=0):
    return Shot(id, S(name), x, y, w, crop=(0, 88 if first == 0 else ROW(first), 655, (24 if first == 0 else 0) + 22 * rows))


# ---- Auto Assemble editor: line n (from 1) starts at y = 66 + 20 (n - 1) ----
def aa(id, name, l0, l1, x, y, w, cw=640):
    return Shot(id, S(name), x, y, w, crop=(0, 62 + 20 * (l0 - 1), cw, 20 * (l1 - l0 + 1) + 8))


def AL(shot, n, w=300, x=46):
    """Source rectangle of editor line n, for Shot.mark."""
    return (x, 66 + 20 * (n - 1), w, 20)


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


MVS, LISTS = (942, 584), (942, 92)
MVC = (0, 88, 655, 24 + 22 * 13)
nop_g, nop_gm = clip("@p-g", "nop_game", 120, 190, 1100, None, GAME, 2.3)
rest_g, rest_gm = clip("@p-g", "rest_game", 120, 190, 1100, None, GAME, 0.0)
on_g, on_gm = clip("@p-g", "tog_on_game", 100, 180, 800, None, GAME, 0.0)
on_m, on_mm = clip("@p-mv", "tog_on_mv", 940, 180, 880, MVC, MVS, 0.0)
on_l, on_lm = clip("@p-l", "tog_on_list", 100, 700, 1720, (0, 0, 942, 88), LISTS, 0.0)
off_g, off_gm = clip("@p-g", "tog_off_game", 100, 180, 800, None, GAME, 0.0)
off_m, off_mm = clip("@p-mv", "tog_off_mv", 940, 180, 880, MVC, MVS, 0.0)
off_l, off_lm = clip("@p-l", "tog_off_list", 100, 700, 1720, (0, 0, 942, 88), LISTS, 0.0)
v2_g, v2_gm = clip("@p-g", "v2_game", 980, 190, 840, None, GAME, 1.0)

mv_before = mv("@p-mv", "n_before", 11, 120, 190, 1250)
mv_b2 = mv("@p-a", "n_before", 5, 120, 210, 1150, first=6)
mv_a2 = mv("@p-b", "n_after", 6, 120, 560, 1150, first=6)
menu = Shot("@p-mn", S("n_menu_mv"), 120, 190, 1060, crop=(0, 262, 830, 420))
ndlg = Shot("@p-dg", S("n_dlg"), 1230, 420, 600)
rlist = Shot("@p-l", S("r_list"), 120, 200, 900, crop=(0, 0, 702, 170))
rmenu = Shot("@p-mn", S("r_menu"), 1090, 200, 560, crop=(0, 0, 406, 120))
rafter = mv("@p-mv", "r_after", 3, 120, 610, 1250, first=7)
tmenu = Shot("@p-tm", S("a_tmenu_win"), 120, 200, 980, crop=(0, 0, 620, 300))
adlg = Shot("@p-d", S("a_dlg"), 120, 760, 980)
tpl = aa("@p-s", "a_template", 1, 21, 120, 190, 1050, cw=760)
tpl_top = aa("@p-s", "a_template", 1, 16, 120, 200, 1000, cw=760)
tpl_hook = aa("@p-s", "a_template", 11, 21, 120, 200, 760, cw=360)
tpl_dis = aa("@p-s", "a_template", 26, 32, 120, 210, 1300, cw=700)
jmp_mv = mv("@p-mv", "j_jmp", 5, 1060, 220, 760, first=6)
v1 = aa("@p-s", "a_v1", 1, 24, 120, 170, 680, cw=420)
v2 = aa("@p-s", "a_v2", 6, 16, 120, 200, 900, cw=420)
t_off = Shot("@p-t0", S("t_off"), 120, 560, 1300, crop=(0, 612, 942, 84))
t_on = Shot("@p-t1", S("t_on"), 120, 790, 1300, crop=(0, 612, 942, 84))
newmem1 = mv("@p-mv", "j_newmem", 4, 120, 210, 1400)
score = Shot("@p-g", S("b_score"), 120, 190, 1150, crop=(470, 300, 660, 370))
many = Shot("@p-c", S("c_many"), 120, 190, 1000, crop=(0, 0, 460, 262))
reg_me = Shot("@p-r1", S("c_reg_me"), 160, 250, 520, crop=(0, 44, 182, 132))
reg_bot = Shot("@p-r2", S("c_reg_bot"), 1000, 250, 520, crop=(0, 44, 182, 132))
newmem2 = Shot("@p-mv", S("j_newmem2"), 120, 210, 1680, crop=(0, 88, 780, 24 + 22 * 5))
v2list = Shot("@p-c", S("c_v2"), 120, 190, 800, crop=(0, 0, 460, 262))
d_top = Shot("@p-d", S("d_top"), 120, 190, 1150, crop=(0, 0, 940, 600))
d_f = Shot("@p-d", S("d_fields"), 120, 180, 900, crop=(0, 130, 720, 620))
d_two = Shot("@p-d", S("d_two_top"), 120, 190, 1300, crop=(0, 60, 940, 390))

V1_CODE = ["newmem:", dimc("  // dec [eax] is not copied here"), "", "originalcode:", "  lea eax,[esp+1C]", "", "exit:", "  jmp returnhere"]

scenes = [
    # ------------------------------------------------------------------ cold open
    Scene("cold", "I am firing, and the counter stays at twenty. Nothing is frozen. No value is being written back. "
                  "I changed two bytes of the game's own code, and it forgot how to take a round.",
          media=nop_gm,
          body=txt("@p-t", 120, 70, "firing. still twenty.", "h", fs=80)
          + nop_g.mark("@p-m", *HUD)
          + txt("@p-a", 1290, 250, "no<br>freeze", "h", fs=110)
          + cells("@p-c", 1290, 560, ["90", "90"], size=170, gap=24, on=range(2))
          + txt("@p-b", 1290, 770, "2 bytes of code,<br>changed", "m", fs=50),
          js="""
    land("#@p-m", <<counter-0.2>>, 1.4);
    blurIn("#@p-a", <<nothing>>);
    each(".c-@p-c", <<two-0.2>>, 0.2); blurIn("#@p-b", <<bytes>>);
""", early=False),

    Scene("hook", "So far, we changed values. Today we leave the value alone, and change the instruction that writes it. First with the "
                  "bluntest tool there is. Then a script with a switch. And then a script that knows who is firing.",
          body=txt("@p-s", 192, 130, "episodes 5 and 6 changed", "m", fs=56)
          + card("@p-o", 192, 240, 700, 150, "the value", 70, "soft") + txt("@p-ar", 930, 250, "&rarr;", "h", fs=110)
          + tile("@p-k", 1090, 225, 640, 180, "the code", 80)
          + txt("@p-a", 192, 520, "1. replace it with nothing", "h", fs=76)
          + txt("@p-b", 192, 650, "2. a script with a switch", "h", fs=76)
          + txt("@p-c", 192, 780, '3. a script that knows <span class="@p-acc">who is firing</span>', "h", fs=76),
          js="""
    blurIn("#@p-s", 0.3);
    land("#@p-o", <<values-0.3>>, 1.04, 0.4);
    blurIn("#@p-ar", <<leave>>); land("#@p-k", <<instruction-0.3>>);
    wipe("#@p-a", <<bluntest-0.4>>, 0.5);
    wipe("#@p-b", <<script-0.2>>, 0.5);
    wipe("#@p-c", <<script#2-0.2>>, 0.6);
"""),

    Scene("title", "This is Game Hacking from Scratch. Episode seven: changing the code.",
          body=txt("@p-s", 192, 250, "GAME HACKING FROM SCRATCH", "m", fs=64)
          + txt("@p-a", 192, 360, "Changing", "h", fs=150) + txt("@p-b", 192, 520, 'the <span class="@p-acc">Code</span>', "h", fs=150)
          + tile("@p-e", 192, 760, 420, 130, "EPISODE 7", 60),
          js="""
    blurIn("#@p-s", <<game>>);
    wipe("#@p-a", <<changing-0.3>>, 0.6);
    wipe("#@p-b", <<code-0.3>>, 0.6);
    land("#@p-e", <<episode>>);
"""),

    # ------------------------------------------------------------------ the instruction, and why code
    Scene("line", "You have met this line. In episode three, we found the instruction that takes a round when I fire. Two bytes, F F, "
                  "zero eight: D E C, brackets, E A X. Back then, we only read it.",
          body=txt("@p-t", 120, 70, "the instruction that takes a round", "h", fs=72) + mv_before.html()
          + mv_before.mark("@p-m", 2, ROW(DEC), 480, 22, pad=4)
          + tag("@p-g", 1420, 220, "Memory Viewer", 36)
          + card("@p-a", 120, 800, 480, 130, "004C73EF", 64)
          + cells("@p-b", 680, 800, ["FF", "08"], size=130, gap=18, on=range(2))
          + term("@p-o", 1040, 800, 440, ["dec [eax]"], fs=60)
          + txt("@p-n", 1420, 330, "ac_client.exe<br>+C73EF<br>= 004C73EF", "m", fs=40),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-mv", 0.2, 1.03, 0.5); land("#@p-g", 0.8);
    land("#@p-m", <<instruction-0.2>>, 1.05);
    land("#@p-a", <<fire-0.4>>); blurIn("#@p-n", <<fire>>);
    each(".c-@p-b", <<two-0.1>>, 0.3);
    land("#@p-o", <<d-0.2>>, 1.05, 0.4);
"""),

    Scene("why", "Why change code? A freeze means Cheat Engine writes the old number back, on a timer, while the game keeps subtracting."
                  " Two programs, fighting over four bytes. Change the instruction, and the subtraction never happens.",
          body=txt("@p-t", 190, 80, "freeze the value, or change the code?", "h", fs=72)
          + card("@p-a", 190, 250, 420, 130, "the game", 52) + txt("@p-al", 190, 400, "ammo - 1", "m", fs=44, w=420, align="center")
          + bar("@p-b1", 610, 308, 150, 14)
          + tile("@p-v", 760, 235, 400, 160, "20", 90)
          + bar("@p-b2", 1160, 308, 150, 14)
          + card("@p-c", 1310, 250, 460, 130, "Cheat Engine", 52) + txt("@p-cl", 1310, 400, "write 20, again and again", "m", fs=36, w=460, align="center")
          + txt("@p-f", 190, 500, "freeze: two writers, one value", "m", fs=52)
          + card("@p-d", 190, 650, 420, 130, "the game", 52, "soft") + txt("@p-dl", 190, 800, "(no subtraction)", "m", fs=36, w=420, align="center")
          + tile("@p-w", 760, 635, 400, 160, "20", 90)
          + txt("@p-e", 1210, 650, 'change the code:<br><span class="@p-acc">nobody writes at all</span>', "h", fs=48),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-v", <<freeze-0.2>>);
    land("#@p-c", <<cheat-0.3>>); wipe("#@p-b2", <<writes-0.2>>, 0.3); blurIn("#@p-cl", <<writes>>);
    land("#@p-a", <<game-0.3>>); wipe("#@p-b1", <<subtracting-0.4>>, 0.3); blurIn("#@p-al", <<subtracting-0.2>>);
    wipe("#@p-f", <<two-0.2>>, 0.6);
    land("#@p-d", <<change#2-0.3>>); land("#@p-w", <<change#2>>);
    blurIn("#@p-dl", <<never-0.4>>);
    wipe("#@p-e", <<never-0.6>>, 0.7);
"""),

    # ------------------------------------------------------------------ NOP
    Scene("nop", "The simplest change is an instruction that does nothing: NOP, no operation. One byte: nine zero. Our instruction is "
                  "two bytes, so it takes two of them. Never one or three: every byte after it must stay where it was.",
          body=txt("@p-t", 190, 80, "NOP: the instruction that does nothing", "h", fs=72)
          + cells("@p-a", 190, 290, ["FF", "08"], size=190, gap=24) + txt("@p-al", 190, 510, "dec [eax]", "m", fs=54)
          + txt("@p-ar", 660, 310, "&rarr;", "h", fs=130)
          + cells("@p-b", 860, 290, ["90", "90"], size=190, gap=24, on=range(2)) + txt("@p-bl", 860, 510, "nop, nop", "m", fs=54)
          + tile("@p-k", 1400, 300, 380, 170, "90", 100) + txt("@p-kl", 1400, 510, "one byte:<br>no operation", "m", fs=44)
          + txt("@p-d", 190, 720, 'same size in, same size out', "h", fs=80)
          + txt("@p-e", 190, 850, "the code after it must not move", "m", fs=52),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    each(".c-@p-a", 0.5, 0.15); blurIn("#@p-al", 0.8);
    land("#@p-k", <<nop-0.2>>); blurIn("#@p-kl", <<nine-0.3>>);
    blurIn("#@p-ar", <<two-0.3>>); each(".c-@p-b", <<two#2-0.2>>, 0.25); blurIn("#@p-bl", <<two#2+0.3>>);
    wipe("#@p-d", <<never-0.2>>, 0.7);
    blurIn("#@p-e", <<every-0.2>>);
"""),

    Scene("menu", "In the Memory Viewer, right click the line, and choose: replace with code that does nothing. "
                  "Cheat Engine asks for a name, because it keeps the original bytes in a list, so you can put them back.",
          body=txt("@p-t", 120, 70, "right click the line", "h", fs=76) + menu.html()
          + menu.mark("@p-m", 455, 409, 250, 24, pad=4) + ndlg.html()
          + tag("@p-g", 1230, 330, "then it asks for a name", 36)
          + txt("@p-n", 1230, 640, "the original bytes<br>go into a code list", "m", fs=44)
          + txt("@p-d", 120, 790, '"Replace with code that does nothing"', "h", fs=58),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-mn", 0.2, 1.03, 0.5);
    land("#@p-m", <<replace-0.2>>, 1.05); wipe("#@p-d", <<replace>>, 0.8);
    land("#@p-dg", <<asks-0.5>>, 1.03, 0.4); land("#@p-g", <<asks-0.3>>);
    blurIn("#@p-n", <<keeps-0.2>>);
"""),

    Scene("after", "The same address, before and after. F F, zero eight is gone. Nine zero, nine zero: two NOPs where the decrement used "
                  "to be.",
          body=txt("@p-t", 120, 60, "before and after", "h", fs=76) + mv_b2.html() + mv_a2.html()
          + mv_b2.mark("@p-m1", 2, ROW(DEC), 480, 22, pad=4)
          + mv_a2.mark("@p-m2", 2, ROW(DEC), 480, 44, pad=4)
          + tag("@p-g1", 1310, 250, "before", 44) + tag("@p-g2", 1310, 610, "after", 44)
          + cells("@p-c", 1310, 700, ["90", "90"], size=130, gap=18, on=range(2))
          + txt("@p-d", 120, 915, 'still 2 bytes: <span class="@p-acc">everything after them is where it was</span>', "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-a", 0.2, 1.03, 0.5); land("#@p-g1", 0.6); land("#@p-m1", <<f-0.3>>, 1.05);
    land("#@p-b", <<gone-0.4>>, 1.03, 0.5); land("#@p-g2", <<gone-0.2>>);
    land("#@p-m2", <<nine-0.3>>, 1.05); each(".c-@p-c", <<nine>>, 0.5);
    blurIn("#@p-d", <<two-0.2>>);
"""),

    Scene("nopfire", "So I fire. Five clicks, and the magazine stays at twenty. The game still fires, and still draws the flash. "
                     "It just skips the one step that costs a round.",
          media=nop_gm,
          body=txt("@p-t", 120, 70, "fire, with the NOP in place", "h", fs=76)
          + nop_g.mark("@p-m", *HUD)
          + tag("@p-gt", 120, 880, "AssaultCube, offline, an empty map")
          + tile("@p-k", 1290, 300, 480, 220, "20", 130)
          + txt("@p-a", 1290, 570, "5 clicks:<br>still 20", "h", fs=80)
          + txt("@p-b", 1290, 800, "one step is gone,<br>the rest still runs", "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.6); land("#@p-gt", 0.6);
    land("#@p-m", <<magazine-0.3>>, 1.4); land("#@p-k", <<twenty-0.2>>);
    blurIn("#@p-a", <<twenty+0.4>>);
    blurIn("#@p-b", <<skips-0.3>>);
""", early=False),

    Scene("restore", "To undo it, open Advanced Options, at the bottom of the main window: it holds that code list. Right click the entry, "
                  "restore with original code. F F, zero eight is back.",
          body=txt("@p-t", 120, 70, "putting the original bytes back", "h", fs=72) + rlist.html() + rmenu.html() + rafter.html()
          + rmenu.mark("@p-m1", 34, 62, 190, 22, pad=4)
          + rafter.mark("@p-m2", 2, ROW(DEC), 480, 22, pad=4)
          + tag("@p-g1", 120, 470, "Advanced Options: the code list", 36)
          + tag("@p-g2", 1400, 640, "restored", 44),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-l", 0.4, 1.03, 0.5); land("#@p-g1", <<advanced>>);
    land("#@p-mn", <<right-0.3>>, 1.03, 0.4); land("#@p-m1", <<restore-0.2>>, 1.05);
    land("#@p-mv", <<f-0.6>>, 1.03, 0.4); land("#@p-m2", <<f-0.2>>, 1.05); land("#@p-g2", <<back-0.2>>);
"""),

    Scene("restfire", "And the game charges me again. A few test shots already took it to sixteen. Now fourteen. Then twelve. Then ten. This "
                  "lives in the running process only: close the game, and it is gone.",
          media=rest_gm,
          body=txt("@p-t", 120, 70, "fire, with the original code", "h", fs=76)
          + rest_g.mark("@p-m", *HUD)
          + tag("@p-gt", 120, 880, "two rounds per click")
          + txt("@p-a", 1290, 280, "16", "h", fs=110, color="#6A9188") + txt("@p-b", 1290, 410, "14", "h", fs=110, color="#6A9188")
          + txt("@p-c", 1290, 540, "12", "h", fs=110, color="#6A9188") + txt("@p-d", 1290, 670, "10", "h", fs=110)
          + txt("@p-e", 1470, 300, "memory only:<br>the file on disk<br>is untouched", "m", fs=40),
          js="""
    wipe("#@p-t", 0.3, 0.6); land("#@p-gt", 0.6);
    land("#@p-m", <<charges-0.2>>, 1.4);
    blurIn("#@p-a", <<sixteen-0.2>>); blurIn("#@p-b", <<fourteen-0.2>>); blurIn("#@p-c", <<twelve-0.2>>); blurIn("#@p-d", <<ten-0.2>>);
    blurIn("#@p-e", <<lives-0.4>>);
""", early=False),

    Scene("blunt", "A NOP is blunt. It can only delete, it cannot decide, and you redo it by hand on every start. For a change with a "
                  "switch, and room for logic, Cheat Engine has a small language: Auto Assemble.",
          body=txt("@p-t", 190, 100, "what a NOP cannot do", "h", fs=84)
          + card("@p-a", 190, 300, 700, 130, "only deletes", 56) + card("@p-b", 190, 470, 700, 130, "cannot decide", 56)
          + card("@p-c", 190, 640, 700, 130, "by hand, every start", 48)
          + txt("@p-ar", 950, 440, "&rarr;", "h", fs=130)
          + tile("@p-k", 1130, 400, 640, 200, "Auto Assemble", 64)
          + txt("@p-d", 1130, 650, "scripts: assembly,<br>plus a few commands", "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-a", <<delete-0.5>>); land("#@p-b", <<decide-0.6>>); land("#@p-c", <<redo-0.3>>);
    blurIn("#@p-ar", <<switch-0.6>>); land("#@p-k", <<auto-0.2>>); blurIn("#@p-d", <<language-0.3>>);
"""),

    # ------------------------------------------------------------------ the template
    Scene("aaopen", "With our line selected: Tools, Auto Assemble. In its Template menu, pick Cheat Table framework code, then Code "
                  "injection. It asks where the jump should go, and offers our line.",
          body=txt("@p-t", 120, 70, "Tools &rarr; Auto Assemble &rarr; Template", "h", fs=72) + tmenu.html() + adlg.html()
          + tmenu.mark("@p-m1", 120, 277, 200, 20, pad=4) + tmenu.mark("@p-m2", 120, 133, 200, 20, pad=4)
          + adlg.mark("@p-m3", 10, 66, 160, 24, pad=4)
          + tag("@p-g1", 1150, 250, "1. Cheat Table framework code", 36)
          + tag("@p-g2", 1150, 350, "2. Code injection", 36)
          + txt("@p-n", 1150, 780, "the address is<br>already filled in", "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-tm", 0.3, 1.03, 0.5);
    land("#@p-m1", <<cheat-0.2>>, 1.05); land("#@p-g1", <<cheat>>);
    land("#@p-m2", <<injection-0.4>>, 1.05); land("#@p-g2", <<injection-0.2>>);
    land("#@p-d", <<asks-0.3>>, 1.03, 0.4); land("#@p-m3", <<offers-0.2>>, 1.05); blurIn("#@p-n", <<offers>>);
"""),

    Scene("template", "And it writes this. It looks like a lot, but it has two halves. ENABLE runs when you tick the script. DISABLE runs "
                  "when you untick it. Let's read the top half.",
          body=txt("@p-t", 120, 60, "Cheat Engine's own template", "h", fs=72) + tpl.html()
          + tpl.mark("@p-m1", 46, 66, 90, 20, pad=4)
          + tag("@p-g", 1240, 880, "not edited yet", 36)
          + card("@p-a", 1240, 260, 560, 150, "[ENABLE]", 64, "on") + txt("@p-al", 1240, 430, "runs when you tick the box", "m", fs=38)
          + card("@p-b", 1240, 580, 560, 150, "[DISABLE]", 64) + txt("@p-bl", 1240, 750, "runs when you untick it<br>(further down)", "m", fs=38),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-s", 0.3, 1.03, 0.5); land("#@p-g", 0.9);
    land("#@p-m1", <<enable-0.2>>, 1.2); land("#@p-a", <<enable>>); blurIn("#@p-al", <<tick-0.2>>);
    land("#@p-b", <<disable-0.2>>); blurIn("#@p-bl", <<untick-0.2>>);
"""),

    Scene("alloc", "Alloc asks for new memory inside the game, two thousand forty-eight bytes, named newmem. Our code will live there. "
                  "Label only declares names, so that jumps can point at them.",
          body=txt("@p-t", 120, 60, "new memory, and names", "h", fs=76) + tpl_top.html()
          + tpl_top.mark("@p-m1", 46, 106, 200, 20, pad=4) + tpl_top.mark("@p-m2", 46, 126, 200, 60, pad=4)
          + tpl_top.mark("@p-m3", 46, 206, 90, 20, pad=4)
          + card("@p-a", 1180, 220, 620, 120, "alloc(newmem,2048)", 44, "on")
          + txt("@p-al", 1180, 360, "2048 bytes of new memory<br>in the game's process", "m", fs=38)
          + card("@p-b", 1180, 540, 620, 120, "label(...)", 50)
          + txt("@p-bl", 1180, 680, "a name for a place in the code", "m", fs=38)
          + txt("@p-d", 1180, 800, 'newmem: <span class="@p-acc">our code goes here</span>', "m", fs=42),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-s", 0.3, 1.03, 0.5);
    land("#@p-m1", <<alloc-0.1>>, 1.05); land("#@p-a", <<alloc+0.2>>); blurIn("#@p-al", <<two-0.2>>);
    land("#@p-m3", <<live-0.5>>, 1.05); blurIn("#@p-d", <<live-0.3>>);
    land("#@p-m2", <<label-0.2>>, 1.05); land("#@p-b", <<label>>); blurIn("#@p-bl", <<names-0.2>>);
"""),

    Scene("jump", "Then the hook. At our address, the script writes J M P newmem. A jump like this needs five bytes: E nine, then four "
                  "bytes of distance. But our instruction has only two.",
          body=txt("@p-t", 120, 60, "the hook: a 5-byte jump", "h", fs=76) + tpl_hook.html()
          + tpl_hook.mark("@p-m1", 46, 66 + 20 * 18, 220, 40, pad=4)
          + cells("@p-c", 940, 250, ["E9", "0C", "8C", "5B", "00"], size=150, gap=18, on=(0,))
          + txt("@p-cl", 940, 430, "jmp", "m", fs=44, w=150, align="center")
          + txt("@p-dl", 1108, 430, "the distance to newmem (4 bytes)", "m", fs=36)
          + tag("@p-g", 940, 530, "the real bytes of this run", 34)
          + cells("@p-o", 940, 680, ["FF", "08"], size=150, gap=18)
          + txt("@p-ol", 1300, 700, 'dec [eax]:<br><span class="@p-acc">only 2 bytes</span>', "m", fs=48),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-s", 0.3, 1.03, 0.5);
    land("#@p-m1", <<writes-0.3>>, 1.05);
    each(".c-@p-c", <<five-0.2>>, 0.12); blurIn("#@p-cl", <<e-0.1>>); blurIn("#@p-dl", <<four-0.2>>); land("#@p-g", <<distance>>);
    each(".c-@p-o", <<only-0.5>>, 0.2); blurIn("#@p-ol", <<only-0.2>>);
"""),

    Scene("evict", "So the jump also runs over the next instruction, a four byte L E A. Six bytes: five for the jump, one NOP. So the "
                  "template copied both instructions into the new memory. They run there, then J M P returnhere goes back into the game. "
                  "A detour: out, and back.",
          body=txt("@p-t", 120, 60, "why two instructions moved", "h", fs=76)
          + cells("@p-a", 120, 220, ["FF", "08"], size=130, gap=14)
          + cells("@p-b", 420, 220, ["8D", "44", "24", "1C"], size=130, gap=14)
          + txt("@p-al", 120, 370, "dec [eax]", "m", fs=40) + txt("@p-bl", 420, 370, "lea eax,[esp+1C]", "m", fs=40)
          + txt("@p-ar", 120, 440, "&darr; becomes", "m", fs=44)
          + cells("@p-c", 120, 530, ["E9", "0C", "8C", "5B", "00"], size=130, gap=14, on=range(5))
          + cells("@p-n", 840, 530, ["90"], size=130, gap=14)
          + txt("@p-cl", 120, 680, "jmp newmem", "m", fs=40) + txt("@p-nl", 840, 680, "nop", "m", fs=40)
          + jmp_mv.html() + jmp_mv.mark("@p-m", 2, ROW(DEC), 480, 44, pad=4)
          + tag("@p-g", 1060, 400, "in the game, script on", 34)
          + term("@p-o", 1090, 590, 720, ["originalcode:", hi("  dec [eax]"), hi("  lea eax,[esp+1C]"), "  jmp returnhere"], fs=34)
          + txt("@p-d", 120, 890, 'a detour: out, through the new memory, <span class="@p-acc">and back</span>', "h", fs=50),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    each(".c-@p-a", 0.4, 0.1); blurIn("#@p-al", 0.6);
    each(".c-@p-b", <<next-0.2>>, 0.1); blurIn("#@p-bl", <<l-0.2>>);
    blurIn("#@p-ar", <<jump#2-0.3>>); each(".c-@p-c", <<five-0.3>>, 0.1); blurIn("#@p-cl", <<five>>);
    land("#@p-n0", <<one-0.2>>); blurIn("#@p-nl", <<nop-0.2>>);
    land("#@p-mv", <<nop+0.4>>, 1.03, 0.4); land("#@p-m", <<nop+0.7>>, 1.05); land("#@p-g", <<nop+0.8>>);
    land("#@p-o", <<copied-0.3>>, 1.04, 0.4);
    tl.fromTo("#@p-o-l3", { opacity: 0.25 }, { opacity: 1, duration: 0.3 }, <<returnhere-0.3>>);
    wipe("#@p-d", <<detour-0.3>>, 0.8);
"""),

    Scene("disable", "The bottom half undoes it. D B writes raw bytes: the original six, starting F F, zero eight. Dealloc hands the memory "
                  "back. Off must mean: exactly as before.",
          body=txt("@p-t", 120, 60, "[DISABLE]: leave no trace", "h", fs=76) + tpl_dis.html()
          + tpl_dis.mark("@p-m1", 46, 66 + 20 * 29, 240, 20, pad=4) + tpl_dis.mark("@p-m2", 46, 66 + 20 * 27, 150, 20, pad=4)
          + cells("@p-c", 120, 560, ["FF", "08", "8D", "44", "24", "1C"], size=150, gap=18)
          + txt("@p-cl", 120, 740, "db: write these bytes, as they are", "m", fs=44)
          + card("@p-a", 1230, 580, 560, 120, "dealloc(newmem)", 46)
          + txt("@p-al", 1230, 720, "give the memory back", "m", fs=40)
          + txt("@p-d", 120, 880, 'off means <span class="@p-acc">exactly as before</span>', "h", fs=60),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-s", 0.3, 1.03, 0.5);
    land("#@p-m1", <<d-0.2>>, 1.05); blurIn("#@p-cl", <<raw-0.2>>);
    each(".c-@p-c", <<six-0.3>>, 0.12);
    land("#@p-m2", <<dealloc-0.2>>, 1.05); land("#@p-a", <<dealloc>>); blurIn("#@p-al", <<hands-0.2>>);
    wipe("#@p-d", <<off-0.2>>, 0.7);
"""),

    # ------------------------------------------------------------------ our script
    Scene("v1", "Now our change. I removed the template's comments, and deleted one line from the copy: D E C, brackets, E A X. "
                  "I left a note where it was. That is the whole cheat: a detour that forgets to subtract.",
          body=txt("@p-t", 900, 70, "version 1", "h", fs=80) + v1.html()
          + v1.mark("@p-m1", 60, 66 + 20 * 7, 380, 20, pad=4)
          + tag("@p-g", 900, 190, "the template, comments removed", 34)
          + term("@p-o", 900, 300, 820, V1_CODE, fs=36, lh=1.45)
          + txt("@p-d", 900, 820, 'no <span class="@p-acc">dec [eax]</span><br>in the copy', "h", fs=64),
          js="""
    land("#@p-s", 0.2, 1.03, 0.5);
    wipe("#@p-t", 0.3, 0.6); land("#@p-g", <<removed-0.2>>);
    land("#@p-o", <<deleted-0.4>>, 1.04, 0.4); land("#@p-m1", <<deleted>>, 1.05);
    wipe("#@p-d", <<whole-0.3>>, 0.7);
"""),

    Scene("assign", "File, Assign to current cheat table. The script becomes a row in the table, with its own checkbox. And like any row, "
                  "it can have a hotkey.",
          body=txt("@p-t", 120, 70, "File &rarr; Assign to current cheat table", "h", fs=68)
          + card("@p-a", 120, 230, 760, 150, "the script", 60, "soft") + txt("@p-ar", 920, 240, "&rarr;", "h", fs=110)
          + tile("@p-k", 1080, 215, 700, 180, "a row with a box", 56)
          + tag("@p-g0", 120, 480, "the table: unticked", 34) + t_off.html()
          + tag("@p-gr", 560, 480, "I reloaded in between: the magazine is 20 again", 34)
          + t_off.mark("@p-mr", 672, 644, 60, 24, pad=4)
          + tag("@p-g1", 120, 715, "ticked with a click", 34) + t_on.html()
          + t_on.mark("@p-m", 8, 668, 30, 24, pad=4)
          + txt("@p-d", 1480, 600, "any row<br>can have<br>a hotkey", "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-a", 0.5); blurIn("#@p-ar", <<becomes-0.3>>); land("#@p-k", <<row-0.2>>);
    land("#@p-t0", <<table#2-0.3>>, 1.03, 0.4); land("#@p-g0", <<table#2>>);
    land("#@p-gr", <<table#2+0.3>>); land("#@p-mr", <<table#2+0.3>>, 1.2);
    land("#@p-t1", <<checkbox-0.4>>, 1.03, 0.4); land("#@p-g1", <<checkbox-0.2>>); land("#@p-m", <<checkbox>>, 1.4);
    blurIn("#@p-d", <<hotkey-0.4>>);
"""),

    Scene("on", "Watch three windows. I tick the box. In the disassembler, our line turns into a jump. Then I fire: eighteen, and it "
                  "stays eighteen. The jump goes to zero zero A eight, zero zero zero zero: the new memory.",
          media=both(on_gm, on_mm, on_lm),
          body=txt("@p-t", 100, 60, "ticked: the jump appears", "h", fs=72)
          + on_m.mark("@p-m1", 2, ROW(DEC), 480, 44, pad=4) + on_g.mark("@p-m2", *HUD)
          + on_l.mark("@p-m3", 10, 56, 28, 22, pad=4)
          + tag("@p-gt", 1480, 80, "waiting cut out", 32)
          + tag("@p-gr", 120, 200, "after the reload, one test click: 20 &rarr; 18", 28)
          + txt("@p-d", 100, 900, 'script on: <span class="@p-acc">18 stays 18</span>', "h", fs=60),
          js="""
    land("#@p-gt", 0.5); land("#@p-gr", 0.3);
    land("#@p-m3", <<tick-0.2>>, 1.4);
    land("#@p-m1", <<turns-0.2>>, 1.05);
    land("#@p-m2", <<eighteen-0.3>>, 1.4);
    wipe("#@p-d", <<stays-0.3>>, 0.6);
""", early=False),

    Scene("off", "Now I untick it. The jump is gone, D E C is back, and the new memory is freed. Fire again: sixteen. Then thirteen. "
                  "Then eleven. Then nine. A switch, instead of a patch.",
          media=both(off_gm, off_mm, off_lm),
          body=txt("@p-t", 100, 60, "unticked: the original code", "h", fs=72)
          + off_m.mark("@p-m1", 2, ROW(DEC), 480, 22, pad=4) + off_g.mark("@p-m2", *HUD)
          + off_l.mark("@p-m3", 10, 56, 28, 22, pad=4)
          + tag("@p-gt", 1480, 80, "waiting cut out", 32)
          + txt("@p-d", 100, 900, 'script off: <span class="@p-acc">the game pays again</span>', "h", fs=60),
          js="""
    land("#@p-gt", 0.5);
    land("#@p-m3", <<untick-0.2>>, 1.4);
    land("#@p-m1", <<gone-0.2>>, 1.05);
    land("#@p-m2", <<sixteen-0.4>>, 1.4);
    wipe("#@p-d", <<switch-0.3>>, 0.6);
""", early=False),

    # ------------------------------------------------------------------ shared code
    Scene("bots", "One problem is left, and you cannot see it on an empty map. So: same game, new match, this time with seven bots. Four "
                  "on my team, three against us.",
          body=txt("@p-t", 120, 70, "a match with seven bots", "h", fs=76) + score.html()
          + score.mark("@p-m1", 598, 434, 400, 58, pad=4) + score.mark("@p-m2", 598, 534, 400, 78, pad=4)
          + tag("@p-gt", 120, 880, "offline: bots only, no other players", 36)
          + txt("@p-a", 1330, 330, "7 bots", "h", fs=120)
          + txt("@p-b", 1330, 520, "+ me<br>(\"pixel\")", "m", fs=56),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-g", 0.2, 1.03, 0.5); land("#@p-gt", 0.8);
    blurIn("#@p-a", <<bots-0.2>>); blurIn("#@p-b", <<bots+0.4>>);
    land("#@p-m2", <<four-0.2>>, 1.05); land("#@p-m1", <<three-0.2>>, 1.05);
"""),

    Scene("many", "On the original instruction, I ask Cheat Engine: find out what addresses this instruction accesses. I fire, and wait. "
                  "Thirteen addresses. One is my magazine. The other twelve are not mine.",
          body=txt("@p-t", 120, 60, "what addresses does this instruction access?", "h", fs=62) + many.html()
          + many.mark("@p-m0", 4, 70, 440, 20, pad=3) + many.mark("@p-m1", 4, 214, 440, 24, pad=3)
          + tile("@p-k", 1200, 230, 380, 190, "13", 120) + txt("@p-kl", 1200, 450, "addresses,<br>one instruction", "m", fs=48)
          + card("@p-a", 1200, 640, 600, 120, f"{MAG} = mine", 44, "on")
          + txt("@p-al", 1200, 780, "the other 12: not mine", "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-c", 0.3, 1.03, 0.5);
    land("#@p-m0", <<thirteen-0.3>>, 1.05); land("#@p-k", <<thirteen-0.1>>); blurIn("#@p-kl", <<thirteen+0.3>>);
    land("#@p-m1", <<my-0.2>>, 1.05); land("#@p-a", <<my>>);
    blurIn("#@p-al", <<other-0.2>>);
"""),

    Scene("shared", "The game has one firing function, and it runs the same instructions for whoever fires. That is shared code. So my "
                  "first script gave free ammo to the bots too. I checked: with it on, one bot fired four rounds, and its magazine stayed"
                  " at twenty.",
          body=txt("@p-t", 190, 80, "shared code", "h", fs=100)
          + card("@p-a", 190, 280, 330, 110, "me", 54, "on") + card("@p-b", 190, 420, 330, 110, "bot", 54)
          + card("@p-c", 190, 560, 330, 110, "bot", 54) + card("@p-d", 190, 700, 330, 110, "bot ...", 54)
          + bar("@p-b1", 520, 328, 200, 12) + bar("@p-b2", 520, 468, 200, 12) + bar("@p-b3", 520, 608, 200, 12) + bar("@p-b4", 520, 748, 200, 12)
          + bar("@p-bv", 714, 328, 12, 432)
          + bar("@p-b5", 720, 538, 130, 12)
          + tile("@p-k", 850, 450, 520, 190, "dec [eax]", 70)
          + txt("@p-kl", 850, 670, "one function<br>for everyone", "m", fs=44)
          + tag("@p-g", 1100, 250, "measured, script version 1 on", 32)
          + card("@p-e", 1100, 330, 700, 100, "bot: 4 shots, 20 &rarr; 20", 42, "soft")
          + txt("@p-f", 1430, 520, 'version 1:<br><span class="@p-acc">free ammo<br>for the bots too</span>', "h", fs=50),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.4); blurIn("#@p-kl", <<one-0.2>>);
    each(["#@p-a", "#@p-b", "#@p-c", "#@p-d"], <<whoever-0.6>>, 0.15);
    each(["#@p-b1", "#@p-b2", "#@p-b3", "#@p-b4", "#@p-bv", "#@p-b5"], <<same-0.4>>, 0.08, 1);
    wipe("#@p-f", <<free-0.4>>, 0.7);
    land("#@p-g", <<checked-0.2>>); land("#@p-e", <<four-0.3>>);
"""),

    Scene("regs", "So who is firing? Right click an address: show register states. For my address, E D I holds zero zero eight D, six B "
                  "zero eight. For a bot's, something else. E D I is the player who owns the gun.",
          body=txt("@p-t", 120, 60, "show register states", "h", fs=76) + reg_me.html() + reg_bot.html()
          + reg_me.mark("@p-m1", 6, 155, 112, 14, pad=3) + reg_bot.mark("@p-m2", 6, 155, 112, 14, pad=3)
          + tag("@p-g1", 160, 165, f"my address ({MAG})", 34) + tag("@p-g2", 1000, 165, f"a bot's address ({BOT_EAX})", 34)
          + card("@p-a", 160, 690, 520, 110, f"edi = {PLAYER}", 42, "on")
          + card("@p-b", 1000, 690, 520, 110, f"edi = {BOT_EDI}", 42)
          + txt("@p-d", 160, 870, 'edi = <span class="@p-acc">the player who is firing</span>', "h", fs=64),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-r1", 0.4, 1.03, 0.5); land("#@p-g1", <<my-0.2>>);
    land("#@p-m1", <<holds-0.3>>, 1.2); land("#@p-a", <<zero-0.1>>);
    land("#@p-r2", <<bot's-0.5>>, 1.03, 0.5); land("#@p-g2", <<bot's-0.2>>);
    land("#@p-m2", <<something-0.5>>, 1.2); land("#@p-b", <<something-0.2>>);
    wipe("#@p-d", <<owns-0.8>>, 0.8);
"""),

    Scene("ptr", "And we know which player is me: the player pointer from episode two, A C client plus one seven E zero A eight. In this"
                  " run it holds zero zero eight D, six B zero eight. The same number.",
          body=txt("@p-t", 190, 90, "which one is me?", "h", fs=90)
          + card("@p-a", 190, 300, 860, 150, "ac_client.exe+17E0A8", 56) + txt("@p-al", 190, 470, "the player pointer (episodes 2 and 6)", "m", fs=40)
          + bar("@p-b", 1050, 368, 130, 14)
          + tile("@p-k", 1180, 285, 560, 180, PLAYER, 80) + txt("@p-kl", 1180, 490, "my player", "m", fs=44)
          + card("@p-c", 190, 660, 560, 130, f"edi = {PLAYER}", 42, "on")
          + txt("@p-eq", 790, 670, "=", "h", fs=100)
          + card("@p-d", 900, 660, 700, 130, "[ac_client.exe+17E0A8]", 42, "on")
          + txt("@p-e", 190, 860, "equal: it is me. not equal: someone else", "m", fs=48),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<pointer-0.3>>); blurIn("#@p-al", <<episode-0.2>>);
    wipe("#@p-b", <<holds-0.3>>, 0.3); land("#@p-k", <<zero-0.2>>); blurIn("#@p-kl", <<zero+0.4>>);
    land("#@p-c", <<same-0.6>>); blurIn("#@p-eq", <<same-0.3>>); land("#@p-d", <<same-0.1>>);
    blurIn("#@p-e", <<same+0.4>>);
"""),

    Scene("v2", "Three new lines. C M P compares E D I with the value at the player pointer. J E, jump if equal: if it is me, skip past"
                  " the decrement. Anyone else falls through to D E C, and pays. Compare, then jump: the if from episode three.",
          body=txt("@p-t", 1100, 70, "version 2", "h", fs=80) + v2.html()
          + v2.mark("@p-m1", 66, 66 + 20 * 7, 330, 20, pad=3) + v2.mark("@p-m2", 66, 66 + 20 * 8, 180, 20, pad=3)
          + v2.mark("@p-m3", 66, 66 + 20 * 9, 110, 20, pad=3)
          + tag("@p-g", 120, 725, "the newmem part of the script; the rest is unchanged", 30)
          + card("@p-a", 1100, 220, 240, 110, "cmp", 56, "on") + txt("@p-al", 1370, 235, "is edi<br>my player?", "m", fs=38)
          + card("@p-b", 1100, 370, 240, 110, "je", 56, "on") + txt("@p-bl", 1370, 385, "yes: skip<br>the dec", "m", fs=38)
          + card("@p-c", 1100, 520, 240, 110, "dec", 56) + txt("@p-cl", 1370, 535, "no: pay<br>as usual", "m", fs=38)
          + tile("@p-k", 1420, 720, 300, 150, "if", 90)
          + txt("@p-d", 120, 850, 'only <span class="@p-acc">my</span> shots are free', "h", fs=70),
          js="""
    land("#@p-s", 0.2, 1.03, 0.5);
    wipe("#@p-t", 0.3, 0.6); land("#@p-g", 0.9);
    land("#@p-m1", <<c-0.2>>, 1.05); land("#@p-a", <<compares-0.2>>); blurIn("#@p-al", <<compares>>);
    land("#@p-m2", <<j-0.2>>, 1.05); land("#@p-b", <<j>>); blurIn("#@p-bl", <<me-0.2>>);
    land("#@p-m3", <<anyone-0.2>>, 1.05); land("#@p-c", <<anyone>>); blurIn("#@p-cl", <<pays-0.2>>);
    land("#@p-k", <<if#2-0.3>>);
    wipe("#@p-d", <<compare-0.3>>, 0.7);
"""),

    Scene("proof", "Now the proof. I ask the same question about the D E C inside my new memory, fire five more times, and wait. Seven "
                  "addresses went through it. Mine is not one of them, and my magazine has not moved from ten.",
          media=v2_gm,
          body=txt("@p-t", 120, 60, "who still runs the dec?", "h", fs=76) + v2list.html()
          + v2list.mark("@p-m0", 4, 70, 440, 20, pad=3)
          + v2_g.mark("@p-m2", *HUD)
          + card("@p-a", 120, 690, 800, 110, f"{MAG}: not in the list", 40, "on")
          + txt("@p-d", 120, 860, '7 addresses, <span class="@p-acc">none of them mine</span>', "h", fs=56)
          + tag("@p-gt", 980, 720, "my magazine: 10, and it stays 10", 36),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-c", 0.3, 1.03, 0.5);
    land("#@p-m0", <<seven-0.3>>, 1.05);
    land("#@p-a", <<mine-0.2>>);
    land("#@p-m2", <<magazine-0.3>>, 1.4); land("#@p-gt", <<ten-0.3>>);
    wipe("#@p-d", <<moved-0.3>>, 0.7);
""", early=False),

    Scene("rules", "One rule for injected code: leave things as you found them. Push a register before you borrow it, and pop it after. "
                  "And C M P changes the flags: here, nothing after us reads them.",
          body=txt("@p-t", 190, 80, "injected code: give everything back", "h", fs=80)
          + card("@p-a", 190, 260, 760, 130, "a register you borrow", 50, "on")
          + term("@p-o", 190, 430, 760, ["push ecx", dimc("  // ... use ecx ..."), "pop  ecx"], fs=44)
          + card("@p-b", 1010, 260, 760, 130, "the flags", 50, "on")
          + term("@p-p", 1010, 430, 760, ["pushfd", dimc("  // cmp ..."), "popfd"], fs=44)
          + txt("@p-pl", 1010, 712, "pushfd / popfd: for when later code reads them", "m", fs=30)
          + txt("@p-d", 190, 800, "here: after our spot come lea, push, push, mov, call", "m", fs=42)
          + txt("@p-e", 190, 885, 'none of them reads the flags, <span class="@p-acc">so cmp is safe</span>', "m", fs=42),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-a", 0.9); land("#@p-o", <<push-0.3>>, 1.04, 0.4);
    land("#@p-b", <<flags-0.4>>); land("#@p-p", <<flags>>, 1.04, 0.4); blurIn("#@p-pl", <<flags+0.6>>);
    blurIn("#@p-d", <<here-0.2>>); blurIn("#@p-e", <<reads-0.4>>);
"""),

    # ------------------------------------------------------------------ structures
    Scene("dissect", "One more tool. Instead of remembering player plus E C, and player plus one four zero: Tools, Dissect data structures. "
                  "Give it the player's address, define a new structure, and Cheat Engine guesses a type for every field.",
          body=txt("@p-t", 120, 70, "Tools &rarr; Dissect data/structures", "h", fs=72) + d_top.html()
          + d_top.mark("@p-m1", 6, 92, 124, 26, pad=3)
          + tag("@p-g1", 1330, 260, f"the player: {PLAYER}", 34)
          + txt("@p-a", 1330, 400, "offset,<br>guessed type,<br>address : value", "m", fs=44)
          + txt("@p-b", 1330, 700, 'guesses,<br><span class="@p-acc">not facts</span>', "h", fs=60),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-d", 0.3, 1.03, 0.5);
    land("#@p-m1", <<give-0.2>>, 1.2); land("#@p-g1", <<address-0.3>>);
    blurIn("#@p-a", <<define-0.2>>);
    blurIn("#@p-b", <<guesses-0.3>>);
"""),

    Scene("fields", "Scroll down, and there they are. Offset E C: one hundred, my health. Offset one four zero: the magazine, eighteen at "
                  "that moment. I typed those names myself.",
          body=txt("@p-t", 120, 60, "the player, field by field", "h", fs=76) + d_f.html()
          + d_f.mark("@p-m1", 18, 292, 420, 20, pad=3) + d_f.mark("@p-m2", 18, 712, 420, 20, pad=3)
          + card("@p-a", 1240, 330, 560, 130, "+EC &nbsp;health: 100", 44, "on")
          + card("@p-b", 1240, 520, 560, 130, "+140 &nbsp;magazine: 18", 44, "on")
          + txt("@p-c", 1240, 720, "the names are mine;<br>the offsets are the ones<br>from episodes 2 and 3", "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-d", 0.3, 1.03, 0.5);
    land("#@p-m1", <<offset-0.2>>, 1.05); land("#@p-a", <<hundred-0.3>>);
    land("#@p-m2", <<offset#2-0.2>>, 1.05); land("#@p-b", <<magazine-0.2>>);
    blurIn("#@p-c", <<typed-0.3>>);
"""),

    # ------------------------------------------------------------------ outro
    Scene("weak", "Our script has one weakness: it names an address. A C client plus C seven three E F is right for this exact build. "
                  "After an update, the code can move, and the jump would land on the wrong bytes.",
          body=txt("@p-t", 190, 90, "one weakness", "h", fs=100)
          + term("@p-o", 190, 290, 1100, [hi("ac_client.exe+C73EF:"), "  jmp newmem", "  nop"], fs=56)
          + card("@p-a", 190, 660, 620, 130, "this build: dec [eax]", 44, "soft")
          + txt("@p-ar", 850, 660, "&rarr;", "h", fs=100)
          + card("@p-b", 1000, 660, 720, 130, "after an update: ???", 44, "on")
          + txt("@p-d", 190, 870, 'an address is a promise <span class="@p-acc">only for one build</span>', "h", fs=56),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", <<names-0.3>>, 1.04, 0.4);
    land("#@p-a", <<build-0.4>>);
    blurIn("#@p-ar", <<update-0.3>>); land("#@p-b", <<update>>);
    wipe("#@p-d", <<wrong-0.8>>, 0.8);
"""),

    Scene("recap", "Let's recap. A NOP replaces an instruction with nothing, in the same number of bytes. A script jumps to new memory, "
                  "runs the displaced instructions, and jumps back. And code is shared, so compare a register before you act.",
          body=txt("@p-t", 190, 80, "recap", "h", fs=110)
          + txt("@p-a", 190, 270, "NOP (90): nothing, in the same number of bytes", "m", fs=50)
          + txt("@p-b", 190, 390, "jmp newmem &rarr; displaced code &rarr; jmp back", "m", fs=50)
          + txt("@p-c", 190, 510, "[ENABLE] sets up, [DISABLE] restores every byte", "m", fs=50)
          + txt("@p-d", 190, 630, 'shared code: <span class="@p-acc">cmp, then jump</span>, before you act', "m", fs=50)
          + txt("@p-f", 190, 790, "all of it in memory only, on our own offline game", "m", fs=42, color="#6A9188"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    wipe("#@p-a", <<nop-0.3>>, 0.8);
    wipe("#@p-b", <<script-0.3>>, 0.8);
    wipe("#@p-c", <<back-0.3>>, 0.8);
    wipe("#@p-d", <<shared-0.5>>, 0.8);
    blurIn("#@p-f", <<act-0.2>>);
"""),

    Scene("practice", "Your practice. Compile patch me dot C P P from the description: you and two bots fire through one function. Find the "
                  "instruction that writes the ammo, NOP it, restore it. Then write a script, so only you keep your rounds. The screen is"
                  " your answer key.",
          body=txt("@p-t", 190, 70, "practice", "h", fs=110)
          + tag("@p-g", 900, 100, "patchme.cpp: link in the description", 36)
          + term("@p-o", 190, 250, 1000, ["  PATCH ME    pointer to your player: patchme.exe+25B50", "",
                                           "  you    ammo " + hi("20") + "   shots fired 0",
                                           "  bot 1  ammo 30   shots fired 0",
                                           "  bot 2  ammo 25   shots fired 0", "",
                                           "  F fire   R reload   Q quit"], fs=27, lh=1.5)
          + tag("@p-n", 190, 640, "the program's real first screen", 30)
          + txt("@p-a", 1250, 260, "1. find the write", "m", fs=48)
          + txt("@p-b", 1250, 360, "2. NOP it: nobody pays", "m", fs=48)
          + txt("@p-c", 1250, 460, "3. restore it", "m", fs=48)
          + txt("@p-d", 1250, 560, '4. script:<br><span class="@p-acc">only you keep ammo</span>', "m", fs=48)
          + txt("@p-e", 190, 780, "answer key: press F. you stays, both bots count down", "m", fs=46),
          js="""
    wipe("#@p-t", <<practice-0.2>>, 0.5);
    land("#@p-g", <<description-0.4>>);
    land("#@p-o", <<compile-0.3>>, 1.04, 0.4); land("#@p-n", <<two-0.2>>);
    blurIn("#@p-a", <<find>>); blurIn("#@p-b", <<nop-0.2>>); blurIn("#@p-c", <<restore-0.2>>);
    blurIn("#@p-d", <<script-0.2>>);
    blurIn("#@p-e", <<answer-0.4>>);
"""),

    Scene("next", "Next time, we fix that weakness: a script that finds its instruction by its bytes, not by its address, "
                  "so it still works after the game is rebuilt. Scripts that survive an update. One question before you go: "
                  "which game value would you go after first? Tell me in the comments. See you there.",
          body=txt("@p-s", 192, 180, "NEXT EPISODE", "m", fs=64)
          + txt("@p-a", 192, 290, "Scripts That", "h", fs=130) + txt("@p-b", 192, 440, 'Survive an <span class="@p-acc">Update</span>', "h", fs=130)
          + cells("@p-c", 192, 680, ["8B", "46", "14", "FF", "08"], size=140, gap=18, on=(3, 4))
          + txt("@p-d", 1050, 700, "find the code<br>by its bytes", "m", fs=50)
          + txt("@p-q", 192, 890, 'Which game value would you go after first? <span class="@p-acc">Tell me in the comments.</span>', "m", fs=38),
          js="""
    blurIn("#@p-q", <<which-0.2>>);
    blurIn("#@p-s", <<next>>);
    each(".c-@p-c", <<bytes-0.5>>, 0.12); blurIn("#@p-d", <<bytes>>);
    wipe("#@p-a", <<scripts-0.3>>, 0.6); wipe("#@p-b", <<survive-0.2>>, 0.6);
"""),
]

if __name__ == "__main__":
    build(__file__, scenes, "Game Hacking from Scratch 7: Changing the Code")
