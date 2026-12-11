"""Game Hacking from Scratch, episode 12: Build a Real Trainer: Hotkeys, Toggles and a Clean Exit (Arc 3, episode 4).

Long-form YouTube episode. Every screenshot and recording is real: lab/trainer.cpp (built 64-bit with lab/build.bat) run
in a plain console against episode 10's practice target (lab/target.cpp, the same code) and against AssaultCube 1.3.0.2
(open source, single player, offline); episode 10's trainer.cpp is built unchanged as trainer_ep10.exe to show the problem;
lab/peek.cpp reads the bytes back with PROCESS_VM_READ only. The capture session is lab/ep12_cap.py in the repo's lab
folder; prep_clips.py cuts the recordings. All numbers come from that session (target.exe processes 27488 and 36744,
loaded at 7FF7545C0000; one game run, process 22800) and lab/*.out.txt.
   Run: python build.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from kit import Scene, Shot, build, card, cells, fit_clip, tag, term, tile, txt  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parent))
import prep_clips  # noqa: E402

A = Path(__file__).resolve().parent / "assets"
LAB = Path(__file__).resolve().parent / "lab"
M = 20                              # console screenshots have a 20 px margin (prep_clips.py)
DIMC = "#6A9188"
ACC = "#E8490F"


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def hi(s):
    return f'<span class="hi">{s}</span>'


def dimc(s):
    return f'<span class="dimc">{s}</span>'


def raw(a, b, f="trainer.cpp"):
    """Lines a..b (1-based, inclusive) of the real file; runs of spaces before a // comment are trimmed to two."""
    lines = (LAB / f).read_text(encoding="utf-8").splitlines()[a - 1:b]
    return [re.sub(r"(\S)\s{3,}//", r"\1  //", ln) for ln in lines]


def src(a, b, f="trainer.cpp"):
    """raw(), with the indent all the lines share removed; nothing else changes."""
    lines = raw(a, b, f)
    cut = min(len(ln) - len(ln.lstrip(" ")) for ln in lines if ln.strip())
    return [ln[cut:] for ln in lines]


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


def con(id, name, x, y, r0, r1, cols=60, scale=1.0):
    """Rows r0..r1 of a console screenshot (row r spans y = 36r .. 36r+36), `cols` columns plus the margin, drawn at
    `scale` (1.0 = one screen pixel per console pixel: underscores survive)."""
    from PIL import Image
    cw = min(M + 16 * cols + 12, Image.open(A / f"shots/{name}.png").width)
    return shot(id, name, x, y, round(cw * scale) + 16, (0, 36 * r0, cw, 36 * (r1 - r0 + 1)))


def ring(s, id, px, py, pw, ph):
    """A highlight around source pixels (px, py, pw, ph) of a shot or clip, in the gap around console rows."""
    x, y = s.pos(px, py)
    w, h = round(pw * s.s), round(ph * s.s)
    # the 8 px border sits 2 px outside the text on each side, so it never touches a glyph of the row
    return (f'      <div id="{id}" class="{{p}}-mark" style="left: {x - 10}px; top: {y - 2}px; width: {w + 20}px; '
            f'height: {h + 8}px"></div>' + chr(10))


def cm(s, id, row, c0, n):
    """A highlight on a console screenshot: row of the source image, first column, number of columns."""
    return ring(s, id, M + 16 * c0, 36 * row, 16 * n, 36)


def cmt(s, id, row, text):
    """A highlight around a whole console row of a screenshot, given its text (leading spaces = the first column)."""
    return cm(s, id, row, len(text) - len(text.lstrip(" ")), len(text.strip()))


def wmt(s, id, row, text):
    """A highlight around a whole console row of a window clip, given its text."""
    return wm(s, id, row, len(text) - len(text.lstrip(" ")), len(text.strip()))


def wm(s, id, row, c0, n, rows=1):
    """A highlight on a window clip (title bar included): client row, first column, number of columns."""
    return ring(s, id, 1 + 16 * c0, 38 + 36 * row, 16 * n, 36 * rows)


def clip(id, name, x, y, w, start=0.0):
    """A recording in a frame: returns (Shot for marks, media function for Scene)."""
    from subprocess import run
    p = A / f"clips/{name}.mp4"
    wh = run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0",
              str(p)], capture_output=True, text=True).stdout.strip().split(",")
    s = Shot(id, p, x, y, w, size=(int(wh[0]), int(wh[1])))

    def media(dur):
        q = fit_clip(p, dur, start)
        s.path, s.src = q, f"assets/clips/{q.name}"
        return s.video(0, dur)
    return s, media


def both(*media):
    return lambda dur: "".join(m(dur) for m in media)


def target_pair(name):
    """target.exe (left) and the trainer's console (right), the same recording, both at 1:1, title bars included."""
    t, tm = clip("@p-f", f"{name}_tgt", 40, 150, 786)
    k, km = clip("@p-k", f"{name}_con", 870, 150, 978)
    return t, k, both(tm, km)


def game_trio(name, peek=True):
    """The game (left), the trainer's console (right, 1:1) and, below it, the console where peek.exe runs."""
    g, gm = clip("@p-g", f"{name}_game", 30, 130, 980)
    k, km = clip("@p-k", f"{name}_con", 1040, 130, 850)
    if not peek:
        return g, k, None, both(gm, km)
    p, pm = clip("@p-q", f"{name}_peek", 1040, 770, 850)
    return g, k, p, both(gm, km, pm)


def close_at(name):
    return prep_clips.close_at(name)


def paused(name, x, y):
    """A tag for each held frame of clip `name` (prep_clips.py), on screen while the frame is held: (body, js)."""
    body, js = "", ""
    for i, (t, secs) in enumerate(prep_clips.pauses(name)):
        body += tag(f"@p-p{i}", x, y, f"paused {secs:.1f} s", 28)
        js += f'    land("#@p-p{i}", {t}); blurOut("#@p-p{i}", {round(t + secs, 2)});\n'
    return body, js


def tline(t, row, col, n):
    """A highlight on target.exe's window clip (its rows are 36 px, its columns 16 px, like the trainer's)."""
    return wm(t, f"@p-tm{row}", row, col, n)


# ---- code cards: the real file (lines picked by number) ----
PROCESS = src(85, 95)
TW = src(98, 100) + [""] + src(209, 216) + [""] + src(388, 388)
PATCH = src(135, 144)
ONOFF = src(146, 158)
RIGHTS = src(322, 326)
ORDER = raw(316, 316) + ["    ..."] + raw(341, 342) + ["    ..."] + raw(405, 412)
NOTFOUND = src(346, 362)
STATUS = src(297, 306)
HANDLER = src(414, 423)
MAIN = raw(425, 425) + ["    ..."] + raw(434, 444)
LOG = src(61, 72)
PEEK = src(40, 40, "peek.cpp")

C_PROCESS = Code(80, 150, 1760, PROCESS, 26, 1.42)
C_TW = Code(80, 130, 1760, TW, 25, 1.38)
C_PATCH = Code(80, 150, 1760, PATCH, 27, 1.42)
C_ONOFF = Code(80, 150, 1760, ONOFF, 24, 1.38)
C_RIGHTS = Code(80, 150, 1760, RIGHTS, 30, 1.45)
C_ORDER = Code(80, 150, 1760, ORDER, 24, 1.42)
C_NOTFOUND = Code(80, 130, 1760, NOTFOUND, 24, 1.36)
C_STATUS = Code(80, 150, 1760, STATUS, 26, 1.42)
C_HANDLER = Code(80, 150, 1760, HANDLER, 26, 1.42)
C_MAIN = Code(80, 130, 1760, MAIN, 26, 1.38)
C_LOG = Code(80, 150, 1760, LOG, 25, 1.4)
C_PEEK = Code(80, 760, 1760, PEEK, 26, 1.4, id="@p-o2")
C_LOGL = Code(80, 480, 1760, [raw(62, 62)[0], "", raw(71, 71)[0].strip(), raw(72, 72)[0].strip()], 28, 1.5, id="@p-d")
C_TABLE = Code(80, 600, 1760, [raw(53, 53)[0].strip(), raw(54, 54)[0].strip()], 26, 1.5, id="@p-d")
for _c in (C_PROCESS, C_TW, C_PATCH, C_ONOFF, C_RIGHTS, C_ORDER, C_NOTFOUND, C_STATUS, C_HANDLER, C_MAIN, C_LOG,
           C_PEEK, C_LOGL, C_TABLE):
    assert _c.width() <= _c.w, (_c.lines[0], _c.width(), _c.w)
    assert _c.bottom() <= 1000, (_c.lines[0], _c.bottom())


def quote(id, y, source, lines, fs=36, h=None):
    """A quote from Microsoft's documentation in a soft card."""
    h = h or 90 + len(lines) * round(fs * 1.45)
    out = card(f"{id}0", 80, y, 1760, h, "", 30, "soft") + txt(f"{id}", 110, y + 22, source, "m", fs=30, color=DIMC)
    for i, ln in enumerate(lines):
        out += txt(f"{id}{i + 1}", 110, y + 76 + i * round(fs * 1.45), ln, "m", fs=fs)
    return out


def quote_js(id, n, t):
    return f'land("#{id}0", {t}); blurIn("#{id}", {t}+0.2); ' + " ".join(f'blurIn("#{id}{i + 1}", {t}+{0.3 + 0.25 * i:.2f});' for i in range(n))


# ---- recordings ----
cold_g, cold_k, cold_p, cold_m = game_trio("cold")
ep10_t, ep10_k, ep10_m = target_pair("tep10")
nf_t, nf_k, nf_m = target_pair("tnf")
m1_t, m1_k, m1_m = target_pair("tmain1")
m2_t, m2_k, m2_m = target_pair("tmain2")
gf_g, gf_k, _, gf_m = game_trio("gfreeze", peek=False)
gp_g, gp_k, _, gp_m = game_trio("gpatch", peek=False)
gc_g, gc_k, gc_p, gc_m = game_trio("gclose")

# ---- stills (console rows at 1:1) ----
nf_start = con("@p-k", "t2_end", 80, 500, 5, 8, cols=50)
st_line = con("@p-k", "t3_start", 80, 640, 5, 9, cols=58)
log_s = con("@p-k", "t4_log", 80, 150, 1, 18, cols=52)
ctrlc_s = con("@p-k", "t5_ctrlc", 80, 150, 1, 14, cols=52)
qfirst_s = con("@p-k", "t6_qfirst", 80, 150, 1, 14, cols=52)
gstart_s = con("@p-k", "g_start", 80, 150, 1, 8, cols=52)
build_s = con("@p-k", "p_build", 80, 200, 1, 5, cols=16)

SIG = ["FF", "C8", "48", "8B", "4C", "24", "08", "89", "41", "14"]
NOW = ["90", "90", "48", "8B", "4C", "24", "08", "89", "41", "14"]

scenes = [
    # ------------------------------------------------------------------ cold open
    Scene("cold", "AssaultCube, offline. F eight: my trainer has patched the code that takes a round. I hold the trigger: "
                  "the magazine stays at twenty. Now I close the trainer's window with the X. It is gone. A second console "
                  "reads the code: F F zero eight, the original bytes. I fire again: it counts down. Closing the window put"
                  " every byte back.",
          media=cold_m, early=False,
          body=txt("@p-t", 30, 30, "closed with the X", "h", fs=66)
          + tag("@p-a", 1040, 60, "trainer.exe ac_client.exe", 28)
          + tag("@p-b", 30, 760, "AssaultCube 1.3.0.2, offline, single player", 28)
          + txt("@p-e", 30, 840, "the HUD, bottom left: the magazine", "m", fs=30, color=DIMC)
          + tag("@p-c", 1040, 722, "peek.exe: reads the bytes, changes nothing", 24)
          + wmt(cold_k, "@p-m1", 10, "F8 NOP: ON, +C73EF reads 90 90") + wmt(cold_p, "@p-m2", 1, "ac_client.exe+C73EF: FF 08 8D 44 24 1C")
          + paused("cold", 30, 910)[0],
          js=f"""
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", 0.6); land("#@p-b", 0.8); land("#@p-c", 1.0);
    land("#@p-m1", <<eight>>, 1.1); blurIn("#@p-e", <<twenty>>);
    blurOut("#@p-m1", {close_at("cold") - 0.4}); blurOut("#@p-k, #@p-a", {close_at("cold")}, 0.15);
    land("#@p-m2", <<f#2>>, 1.1);
""" + paused("cold", 30, 910)[1]),

    Scene("hook", "By the end of this video, your trainer will be safe to leave running. Episodes ten and eleven put the "
                  "bytes back only on End: close the window, and the patch stays. Today every way out puts them back. And a"
                  " cheat that cannot find its code switches itself off.",
          body=txt("@p-t", 190, 70, "today: a trainer you can close", "h", fs=80)
          + card("@p-a", 190, 250, 760, 130, "episodes 10 and 11", 50, "soft") + txt("@p-al", 190, 400, "bytes back only on End", "m", fs=40, color=DIMC)
          + txt("@p-r", 1000, 255, "&rarr;", "h", fs=100)
          + tile("@p-b", 1160, 240, 580, 150, "every way out", 52)
          + txt("@p-bl", 1160, 410, "End, the X, Ctrl+C", "m", fs=40)
          + card("@p-c", 190, 560, 1550, 120, "closed with the X: the patch stays", 46, "on")
          + txt("@p-e", 190, 770, 'not found: <span class="@p-acc">the cheat switches itself off</span>', "h", fs=56),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<ten>>); blurIn("#@p-al", <<only>>);
    land("#@p-c", <<close>>);
    blurIn("#@p-r", <<today-0.3>>); land("#@p-b", <<every>>); blurIn("#@p-bl", <<every+0.6>>);
    wipe("#@p-e", <<cannot>>, 0.6);
"""),

    Scene("title", "This is Game Hacking from Scratch. Episode twelve: build a real trainer. Hotkeys, toggles, and a clean exit.",
          body=txt("@p-s", 192, 250, "GAME HACKING FROM SCRATCH", "m", fs=64)
          + txt("@p-a", 192, 360, "Build a Real Trainer", "h", fs=124)
          + txt("@p-b", 192, 510, '<span class="@p-acc">Hotkeys, Toggles, a Clean Exit</span>', "h", fs=96)
          + tile("@p-e", 192, 760, 460, 130, "EPISODE 12", 60),
          js="""
    blurIn("#@p-s", <<game>>);
    wipe("#@p-a", <<build-0.3>>, 0.6);
    wipe("#@p-b", <<hotkeys-0.3>>, 0.6);
    land("#@p-e", <<episode>>);
"""),

    # ------------------------------------------------------------------ the problem
    Scene("problem", "The problem: episode ten's trainer, unchanged, on its practice target. F eight: plus one zero zero D "
                     "reads nine zero nine zero. I close the trainer's window with the X. Target still reads nine zero nine "
                     "zero, and nothing will ever put those bytes back.",
          media=ep10_m, early=False,
          body=txt("@p-t", 80, 40, "episode 10's trainer, closed", "h", fs=66)
          + tag("@p-g1", 40, 820, "target.exe, episode 10's practice target", 28)
          + tag("@p-g2", 870, 830, "trainer_ep10.exe target.exe: episode 10's code", 28)
          + wmt(ep10_k, "@p-m1", 8, "F8: target.exe+100D FF C8 -> 90 90") + tline(ep10_t, 11, 30, 5)
          + paused("tep10", 40, 900)[0],
          js=f"""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g1", 0.5); land("#@p-g2", 0.7);
    land("#@p-m1", <<eight>>, 1.1); land("#@p-tm11", <<reads>>, 1.1);
    blurOut("#@p-m1", {close_at("tep10") - 0.4}); blurOut("#@p-k", {close_at("tep10")}, 0.15);
    blurOut("#@p-g2", {close_at("tep10")}, 0.15);
""" + paused("tep10", 40, 900)[1]),

    Scene("why", "Why? Closing a console window sends the program a close signal. Our trainer has no handler for it, so "
                 "the default handler runs, and Microsoft's documentation says it calls Exit Process. The process ends in "
                 "the middle of its loop: the restore code after the loop never runs.",
          body=txt("@p-t", 80, 40, "the X ends the process at once", "h", fs=66)
          + quote("@p-q", 170, "SetConsoleCtrlHandler, Microsoft Learn:",
                  ["&quot;Initially, the handler list for each process contains only",
                   "a default handler function that calls the ExitProcess function.&quot;"], fs=38)
          + card("@p-a", 80, 520, 540, 120, "the X", 50, "soft")
          + txt("@p-r1", 650, 530, "&rarr;", "h", fs=80)
          + card("@p-b", 760, 520, 560, 120, "ExitProcess", 50, "on")
          + txt("@p-r2", 1350, 530, "&rarr;", "h", fs=80)
          + card("@p-c", 1460, 520, 380, 120, "gone", 50, "soft")
          + txt("@p-e", 80, 720, "the loop, and the restore after it:", "m", fs=40)
          + txt("@p-e2", 80, 790, '<span class="@p-acc">never reached</span>', "h", fs=72),
          js=f"""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<closing>>);
    {quote_js("@p-q", 2, "<<default>>")}
    blurIn("#@p-r1", <<calls>>); land("#@p-b", <<exit>>);
    blurIn("#@p-r2", <<ends>>); land("#@p-c", <<middle>>);
    blurIn("#@p-e", <<after>>); wipe("#@p-e2", <<never>>, 0.5);
"""),

    Scene("leftover", "And the leftover patch breaks the next run. Today's trainer finds F eight's code by its bytes, like "
                      "episode eleven: ten bytes, starting F F C eight. The first two now read nine zero nine zero. Found zero "
                      "times, not one, so F eight switches itself off, and says why.",
          body=txt("@p-t", 80, 40, "the leftover patch, next run", "h", fs=66)
          + txt("@p-l1", 80, 200, "signature", "m", fs=36) + cells("@p-x", 340, 170, SIG, size=120, gap=14, on=(0, 1))
          + txt("@p-l2", 80, 360, "in Target", "m", fs=36) + cells("@p-y", 340, 330, NOW, size=120, gap=14, on=(0, 1))
          + nf_start.html() + tag("@p-g", 80, 700, "trainer.exe target.exe, on the same target.exe (process 27488)", 28)
          + cmt(nf_start, "@p-m1", 7, "F8 NOP: signature found 0 times, not 1") + cmt(nf_start, "@p-m2", 8, "  switched off: FF C8 48 8B 4C 24 08 89 41 14"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    blurIn("#@p-l1", 0.6); each(".c-@p-x", 0.7, 0.06);
    blurIn("#@p-l2", <<first>>); each(".c-@p-y", <<now>>, 0.06);
    land("#@p-k", <<found-0.3>>, 1.02, 0.4); land("#@p-g", <<found>>);
    land("#@p-m1", <<zero#3>>, 1.1); land("#@p-m2", <<switches>>, 1.1);
"""),

    Scene("nfrun", "F eight now: not found, stays off. But the other cheats still work. F six freezes health. I press H in "
                   "Target, twice: health stays at one hundred. End, and the freeze lets go. Now H again: ninety. The broken"
                   " cheat did not take the others down with it.",
          media=nf_m, early=False,
          body=txt("@p-t", 80, 40, "one cheat off, the rest on", "h", fs=66)
          + tag("@p-g1", 40, 820, "target.exe, still patched (process 27488)", 28)
          + tag("@p-g2", 870, 830, "trainer.exe target.exe", 28)
          + tag("@p-g3", 870, 900, "ended with End: the red X is only the mouse resting on it", 24)
          + wmt(nf_k, "@p-m1", 10, "F8 NOP: not found, stays off") + wmt(nf_k, "@p-m2", 11, "F6 health: ON, holding 100") + tline(nf_t, 6, 10, 3)
          + paused("tnf", 40, 900)[0],
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g1", 0.5); land("#@p-g2", 0.7);
    land("#@p-m1", <<stays>>, 1.1); land("#@p-m2", <<freezes>>, 1.1); land("#@p-tm6", <<twice>>, 1.1);
    land("#@p-g3", <<lets>>);
""" + paused("tnf", 40, 900)[1]),

    Scene("notfound", "In code: scan, and keep the result only if there is exactly one. Otherwise the toggle is marked "
                      "unusable, the trainer prints the count and the signature, and nothing is ever written for that cheat.",
          body=txt("@p-t", 80, 30, "exactly one, or off", "h", fs=64)
          + C_NOTFOUND.html()
          + C_NOTFOUND.mark("@p-m1", 3, "hits = scan(proc, base, size, sig)") + C_NOTFOUND.mark("@p-m2", 4, "hits.size() == 1")
          + C_NOTFOUND.mark("@p-m3", 9, "t.usable = false;") + C_NOTFOUND.mark("@p-m4", 10, '"%s %s: signature found %zu times, not 1"')
          + C_NOTFOUND.mark("@p-m5", 11, '"  switched off: %s"')
          + tag("@p-g", 1240, 40, "lab/trainer.cpp, lines 346 to 362", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<scan>>, 1.03); land("#@p-m2", <<exactly>>, 1.05);
    land("#@p-m3", <<unusable>>, 1.05); land("#@p-m4", <<count>>, 1.03); land("#@p-m5", <<signature>>, 1.05);
"""),

    # ------------------------------------------------------------------ the structure
    Scene("plan", "C plus plus has the tool: an object's destructor runs when the object goes out of scope. At the closing "
                  "brace, on a return, on a break. This is called R A I I. Three pieces use it: a Process that owns the "
                  "handle, a Patch that puts its bytes back in its destructor, and a handler for the X, so closing the "
                  "window ends the trainer through those destructors.",
          body=txt("@p-t", 80, 40, "leaving a scope runs the destructor", "h", fs=64)
          + term("@p-d", 80, 160, 1000, ["{", "    Patch p(...);   " + dimc("// constructor: save the bytes"),
                                         "    ...", "    if (done) return;", "}                   " + dimc("// ~Patch(): bytes back")],
                 fs=28, lh=1.5)
          + tag("@p-g", 80, 470, "a sketch, not the trainer's file", 28)
          + card("@p-a", 1160, 160, 680, 100, "the closing brace", 40, "soft")
          + card("@p-b", 1160, 280, 680, 100, "a return", 40, "soft")
          + card("@p-c", 1160, 400, 680, 100, "a break", 40, "soft")
          + txt("@p-r", 80, 545, "RAII: resource acquisition is initialization", "m", fs=38, color=DIMC)
          + card("@p-x", 80, 650, 560, 130, "Process", 56, "soft") + txt("@p-xl", 80, 800, "owns the handle", "m", fs=38)
          + card("@p-y", 680, 650, 560, 130, "Patch", 56, "soft") + txt("@p-yl", 680, 800, "puts its bytes back", "m", fs=38)
          + card("@p-z", 1280, 650, 560, 130, "a handler", 56, "on") + txt("@p-zl", 1280, 800, "for the X", "m", fs=38),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-d", <<destructor>>, 1.02, 0.4); land("#@p-g", <<destructor+0.5>>);
    land("#@p-a", <<brace>>); land("#@p-b", <<return>>); land("#@p-c", <<break>>);
    blurIn("#@p-r", <<called>>);
    land("#@p-x", <<process>>); blurIn("#@p-xl", <<owns>>);
    land("#@p-y", <<patch>>); blurIn("#@p-yl", <<patch+0.6>>);
    land("#@p-z", <<handler>>); blurIn("#@p-zl", <<x>>);
"""),

    Scene("process", "The Process class. The constructor calls Open Process, the destructor calls Close Handle. Copying is "
                     "deleted: one handle, one owner, never closed twice. And alive asks Wait For Single Object, with a "
                     "timeout of zero, whether the game has ended.",
          body=txt("@p-t", 80, 40, "class Process: owns the handle", "h", fs=64)
          + C_PROCESS.html()
          + C_PROCESS.mark("@p-m1", 2, "OpenProcess(rights, FALSE, pid)") + C_PROCESS.mark("@p-m2", 4, "CloseHandle(h);")
          + C_PROCESS.mark("@p-m3", 6, "Process(const Process&) = delete;")
          + C_PROCESS.mark("@p-m4", 10, "WaitForSingleObject(h, 0) == WAIT_TIMEOUT")
          + tag("@p-g", 80, 740, "lab/trainer.cpp, lines 85 to 95", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<open>>, 1.03); land("#@p-m2", <<close>>, 1.05);
    land("#@p-m3", <<copying>>, 1.05); land("#@p-m4", <<wait>>, 1.03);
"""),

    Scene("rights", "Five rights, each for a call. V M read to read. V M write and V M operation to write, and to change "
                    "protection. Query information for the scan. Synchronize, to ask if the game has closed. Peek, which you "
                    "will see later, only reads: V M read alone.",
          body=txt("@p-t", 80, 40, "five rights, each for a call", "h", fs=66)
          + C_RIGHTS.html()
          + C_RIGHTS.mark("@p-m1", 0, "PROCESS_VM_READ") + C_RIGHTS.mark("@p-m2", 1, "PROCESS_VM_WRITE")
          + C_RIGHTS.mark("@p-m3", 2, "PROCESS_VM_OPERATION") + C_RIGHTS.mark("@p-m4", 3, "PROCESS_QUERY_INFORMATION")
          + C_RIGHTS.mark("@p-m5", 4, "SYNCHRONIZE")
          + tag("@p-g", 80, 500, "lab/trainer.cpp, lines 322 to 326", 28)
          + tag("@p-g2", 80, 700, "lab/peek.cpp, line 40", 28)
          + C_PEEK.html() + C_PEEK.mark("@p-m6", 0, "PROCESS_VM_READ"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<read#1>>, 1.05); land("#@p-m2", <<write>>, 1.05); land("#@p-m3", <<operation>>, 1.05);
    land("#@p-m4", <<query>>, 1.05); land("#@p-m5", <<synchronize>>, 1.05);
    land("#@p-o2", <<peek-0.2>>, 1.02, 0.4); land("#@p-g2", <<peek>>); land("#@p-m6", <<alone>>, 1.05);
"""),

    Scene("walk", "Read is a template: it reads size of T bytes, for any type T. Walk passes it P t r: U int thirty-two T "
                  "for AssaultCube, U int sixty-four T for Target. Episode nine read four-byte pointers into eight bytes, "
                  "and got an address that does not exist. Here the type picks the size.",
          body=txt("@p-t", 80, 30, "read&lt;T&gt; and walk&lt;Ptr&gt;", "h", fs=64)
          + C_TW.html()
          + C_TW.mark("@p-m1", 0, "template <typename T>") + C_TW.mark("@p-m2", 1, "sizeof(T)")
          + C_TW.mark("@p-m3", 4, "template <typename Ptr>") + C_TW.mark("@p-m4", 13, "walk<uint32_t>")
          + C_TW.mark("@p-m5", 13, "walk<uint64_t>") + C_TW.mark("@p-m6", 8, "Ptr next = 0;") + C_TW.mark("@p-m7", 9, "p.read(addr, next)")
          + tag("@p-g", 80, 720, "lab/trainer.cpp, lines 98 to 100, 209 to 216 and 388 (shortened)", 28)
          + card("@p-a", 80, 820, 860, 110, "episode 9: 8 bytes read", 44, "soft")
          + card("@p-b", 980, 820, 860, 110, "walk&lt;uint32_t&gt;: 4 bytes", 44, "on"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<template>>, 1.05); land("#@p-m2", <<size>>, 1.05);
    land("#@p-m3", <<walk>>, 1.05); land("#@p-m4", <<thirty-two>>, 1.05); land("#@p-m5", <<sixty-four>>, 1.05);
    land("#@p-a", <<nine>>);
    land("#@p-m6", <<type#2>>, 1.05); land("#@p-m7", <<picks>>, 1.05); land("#@p-b", <<size#2+0.3>>);
"""),

    Scene("patch", "The Patch. Its constructor reads the bytes there now, before anything is written. Its destructor is one "
                   "line: off. And copying is deleted, so a Patch is never copied into two that both put the bytes back.",
          body=txt("@p-t", 80, 40, "class Patch: remembers, restores", "h", fs=64)
          + C_PATCH.html()
          + C_PATCH.mark("@p-m1", 5, "p.read_bytes(at, original, n);") + C_PATCH.mark("@p-m2", 7, "~Patch() { off(); }")
          + C_PATCH.mark("@p-m3", 8, "Patch(const Patch&) = delete;")
          + tag("@p-g", 80, 720, "lab/trainer.cpp, lines 135 to 144", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<reads>>, 1.05); land("#@p-m2", <<off>>, 1.05); land("#@p-m3", <<copying>>, 1.05);
"""),

    Scene("onoff", "On writes the new bytes, episode ten's way: protect, write, protect back, flush. Off writes the "
                   "originals back and reads them, so the message shows what is really there. If the game has ended, off "
                   "says so and writes nothing.",
          body=txt("@p-t", 80, 40, "on() and off()", "h", fs=72)
          + C_ONOFF.html()
          + C_ONOFF.mark("@p-m1", 1, "p.write_code(at, want, n)") + C_ONOFF.mark("@p-m2", 8, "p.write_code(at, original, n)")
          + C_ONOFF.mark("@p-m3", 10, "p.read_bytes(at, now, n);")
          + C_ONOFF.mark("@p-m4", 11, '"  +%llX: original bytes back, reads %s"')
          + C_ONOFF.mark("@p-m5", 7, "if (!p.alive())")
          + tag("@p-g", 1240, 40, "lab/trainer.cpp, lines 146 to 158", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<writes>>, 1.05); land("#@p-m2", <<original>>, 1.05); land("#@p-m3", <<reads>>, 1.05);
    land("#@p-m4", <<message>>, 1.03); land("#@p-m5", <<ended>>, 1.05);
"""),

    Scene("order", "Order matters. The toggles, with their Patches, are declared after the Process, so they are destroyed "
                   "first: every patch is undone while the handle is still open. End breaks out of the loop, and at run's "
                   "closing brace both destructors run, in that order.",
          body=txt("@p-t", 80, 40, "declared after, destroyed first", "h", fs=64)
          + C_ORDER.html()
          + C_ORDER.mark("@p-m1", 3, "std::vector<Toggle> ts;") + C_ORDER.mark("@p-m2", 2, "destroyed before it")
          + C_ORDER.mark("@p-m3", 7, "break;") + C_ORDER.mark("@p-m4", 12, "here ts is destroyed (each Patch puts its bytes back), then proc (CloseHandle)")
          + tag("@p-g", 80, 760, "lab/trainer.cpp, lines 316, 341 to 342, 405 to 412 (... = lines left out)", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<toggles>>, 1.05); land("#@p-m2", <<destroyed>>, 1.05);
    land("#@p-m3", <<breaks>>, 1.05); land("#@p-m4", <<brace>>, 1.03);
"""),

    Scene("handler", "Now the X. Set Console Control Handler puts our function in front of the default one. When the window "
                     "closes, Windows runs it on a new thread. It sets quit, so run's loop stops and its destructors put the "
                     "bytes back, waits for main to say done, and returns TRUE.",
          body=txt("@p-t", 80, 40, "a handler for the X", "h", fs=66)
          + C_HANDLER.html()
          + C_HANDLER.mark("@p-m1", 3, "BOOL WINAPI on_console_event(DWORD type)") + C_HANDLER.mark("@p-m2", 6, "g_quit = true;")
          + C_HANDLER.mark("@p-m3", 7, "WaitForSingleObject(g_done, 4000);") + C_HANDLER.mark("@p-m4", 8, "return TRUE;")
          + tag("@p-g", 80, 640, "lab/trainer.cpp, lines 414 to 423", 28)
          + txt("@p-e", 80, 740, "HandlerRoutine, Microsoft Learn: &quot;the system creates a new thread", "m", fs=32, color=DIMC)
          + txt("@p-e2", 80, 790, "in the process to execute the function.&quot;", "m", fs=32, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<front>>, 1.03); blurIn("#@p-e", <<thread>>); blurIn("#@p-e2", <<thread+0.3>>);
    land("#@p-m2", <<quit>>, 1.05); land("#@p-m3", <<waits>>, 1.05); land("#@p-m4", <<true>>, 1.05);
"""),

    Scene("wmain", "Main registers the handler and calls run. When run returns, everything is back, and main signals done. "
                   "After a close, returning TRUE lets Windows end the process. Windows allows five seconds; our handler "
                   "waits four at most.",
          body=txt("@p-t", 80, 40, "main: register, run, done", "h", fs=66)
          + C_MAIN.html()
          + C_MAIN.mark("@p-m1", 4, "SetConsoleCtrlHandler(on_console_event, TRUE);") + C_MAIN.mark("@p-m2", 6, "int r = run(*g);")
          + C_MAIN.mark("@p-m3", 8, "SetEvent(g_done);") + C_MAIN.mark("@p-m4", 9, "if (g_closing) Sleep(INFINITE);")
          + tag("@p-g", 80, 700, "lab/trainer.cpp, lines 425, 434 to 444", 28)
          + card("@p-a", 80, 760, 1000, 110, "CTRL_CLOSE_EVENT: 5000 ms", 44, "soft")
          + txt("@p-al", 1120, 775, "HandlerRoutine, Microsoft Learn,<br>Timeouts", "m", fs=30, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<registers>>, 1.03); land("#@p-m2", <<calls>>, 1.05); land("#@p-m3", <<signals>>, 1.05);
    land("#@p-m4", <<end>>, 1.05);
    land("#@p-a", <<five>>); blurIn("#@p-al", <<five+0.4>>);
"""),

    Scene("log", "Same documentation: while the window is closing, console functions may not work reliably. So from that "
                 "moment the trainer prints nothing, and every message also goes to a file, trainer dot log.",
          body=txt("@p-t", 80, 40, "after the X: trainer.log", "h", fs=66)
          + quote("@p-q", 160, "SetConsoleCtrlHandler, Microsoft Learn:",
                  ["&quot;Console functions, or any C run-time functions that call",
                   "console functions, may not work reliably during processing ...&quot;"], fs=36)
          + C_LOGL.html()
          + tag("@p-g", 80, 720, "lab/trainer.cpp, lines 62, 71 and 72", 28)
          + txt("@p-e", 80, 820, 'every message: <span class="@p-acc">the console and trainer.log</span>', "h", fs=52),
          js=f"""
    wipe("#@p-t", 0.3, 0.5);
    {quote_js("@p-q", 2, "<<console>>")}
    land("#@p-d", <<prints-0.3>>, 1.02, 0.4); land("#@p-g", <<prints>>);
    wipe("#@p-e", <<file>>, 0.6);
"""),

    Scene("status", "And the hotkeys: one status line at the bottom of the console. Each cheat's key, its name, and off, ON, "
                    "or not found, redrawn in place after every key.",
          body=txt("@p-t", 80, 40, "one status line", "h", fs=72)
          + C_STATUS.html()
          + C_STATUS.mark("@p-m1", 6, '(!t.usable ? "not found" : t.on ? "ON" : "off")')
          + C_STATUS.mark("@p-m2", 8, 'printf("\\r%-59s", s.c_str());')
          + tag("@p-g", 1240, 60, "lab/trainer.cpp, lines 297 to 306", 28)
          + st_line.html() + tag("@p-g2", 1100, 700, "trainer.exe target.exe, before any key", 28)
          + cmt(st_line, "@p-m3", 9, "F6 health: off  F7 ammo: off  F8 NOP: off  End: quit"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-k", <<status>>, 1.02, 0.4); land("#@p-g2", <<status+0.4>>); land("#@p-m3", <<bottom>>, 1.05);
    land("#@p-m1", <<found>>, 1.03); land("#@p-m2", <<redrawn>>, 1.05);
"""),

    # ------------------------------------------------------------------ proof on the target
    Scene("tmain1", "Now the proof. A fresh Target, and today's trainer: F eight is found. F seven freezes ammo at thirty. I "
                    "press F twice: ammo stays at thirty. F seven again: off. F eight: plus one zero zero D reads nine zero "
                    "nine zero.",
          media=m1_m, early=False,
          body=txt("@p-t", 80, 40, "a fresh target", "h", fs=66)
          + tag("@p-g1", 40, 820, "target.exe, a new process (36744)", 28)
          + tag("@p-g2", 870, 830, "trainer.exe target.exe", 28)
          + wmt(m1_k, "@p-m0", 7, "F8 NOP: found at +100D, saved FF C8") + wmt(m1_k, "@p-m1", 9, "F7 ammo: ON, holding 30")
          + wmt(m1_k, "@p-m2", 10, "F7 ammo: off") + wmt(m1_k, "@p-m3", 11, "F8 NOP: ON, +100D reads 90 90")
          + tline(m1_t, 7, 10, 3) + tline(m1_t, 11, 30, 5)
          + paused("tmain1", 40, 900)[0],
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g1", 0.5); land("#@p-g2", 0.7);
    land("#@p-m0", <<found>>, 1.1); land("#@p-m1", <<freezes>>, 1.1); land("#@p-tm7", <<twice>>, 1.1);
    land("#@p-m2", <<off>>, 1.1); land("#@p-m3", <<eight#2>>, 1.1); land("#@p-tm11", <<reads>>, 1.1);
""" + paused("tmain1", 40, 900)[1]),

    Scene("tmain2", "And now the X. The trainer's window closes, and Target reads F F C eight again. I press F: twenty-nine, "
                    "twenty-eight, twenty-seven. The code takes rounds again: the game is as it was.",
          media=m2_m, early=False,
          body=txt("@p-t", 80, 40, "the X, with the patch on", "h", fs=66)
          + tag("@p-g1", 40, 820, "target.exe (36744), the same run", 28)
          + tag("@p-g2", 870, 830, "trainer.exe target.exe", 28)
          + tline(m2_t, 11, 30, 5) + tline(m2_t, 7, 10, 3)
          + paused("tmain2", 40, 900)[0],
          js=f"""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g1", 0.5); land("#@p-g2", 0.7);
    blurOut("#@p-k, #@p-g2", {close_at("tmain2")}, 0.15);
    land("#@p-tm11", <<reads>>, 1.1); land("#@p-tm7", <<twenty-nine>>, 1.1);
""" + paused("tmain2", 40, 900)[1]),

    Scene("proof", "After the window was gone, trainer dot log says what happened: the window is closing, original bytes "
                   "back, reads F F C eight, handle closed. And peek, a separate program that only reads, checks from "
                   "outside: F F C eight.",
          body=txt("@p-t", 80, 40, "the log, and a second opinion", "h", fs=64)
          + log_s.html() + tag("@p-g", 1000, 160, "a new console, after the X", 28)
          + cmt(log_s, "@p-m1", 12, "the window is closing") + cmt(log_s, "@p-m2", 13, "  +100D: original bytes back, reads FF C8")
          + cmt(log_s, "@p-m3", 14, "handle closed. Bye.")
          + cmt(log_s, "@p-m4", 16, "lab> peek.exe target.exe 100D 2") + cmt(log_s, "@p-m5", 17, "target.exe+100D: FF C8"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<closing>>, 1.05); land("#@p-m2", <<original>>, 1.05); land("#@p-m3", <<handle>>, 1.05);
    land("#@p-m4", <<peek>>, 1.05); land("#@p-m5", <<outside>>, 1.05);
"""),

    Scene("ctrlc", "Control C goes to the same handler. F eight on, then Control C: original bytes back, F F C eight. The "
                   "console stays open, so it is all on screen.",
          body=txt("@p-t", 80, 40, "Ctrl+C: the same handler", "h", fs=66)
          + ctrlc_s.html() + tag("@p-g", 80, 700, "trainer.exe target.exe (36744), F8, then Ctrl+C", 28)
          + cmt(ctrlc_s, "@p-m1", 9, "F8 NOP: ON, +100D reads 90 90") + cmt(ctrlc_s, "@p-m2", 10, "Ctrl+C")
          + cmt(ctrlc_s, "@p-m3", 11, "  +100D: original bytes back, reads FF C8"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<on>>, 1.05); land("#@p-m2", <<c#2>>, 1.05); land("#@p-m3", <<original>>, 1.05);
"""),

    Scene("qfirst", "And if the game quits first, patch on? I pressed Q in Target. Alive notices, the loop stops, and off "
                    "finds nothing to put back: a code patch lives only in the game's memory.",
          body=txt("@p-t", 80, 40, "the game quits first", "h", fs=66)
          + qfirst_s.html() + tag("@p-g", 80, 700, "trainer.exe target.exe (36744), F8, then Q in Target", 28)
          + cmt(qfirst_s, "@p-m1", 9, "F8 NOP: ON, +100D reads 90 90") + cmt(qfirst_s, "@p-m2", 10, "target.exe has closed")
          + cmt(qfirst_s, "@p-m3", 11, "  +100D: the process has ended, nothing to put back"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<patch>>, 1.05); land("#@p-m2", <<notices>>, 1.05); land("#@p-m3", <<nothing>>, 1.05);
"""),

    # ------------------------------------------------------------------ the game
    Scene("gstart", "Now AssaultCube, the same trainer dot E X E. F seven freezes the magazine through episode ten's chain: "
                    "three reads of four-byte pointers. F eight: episode eight's six bytes, found once, at plus C seven three"
                    " E F.",
          body=txt("@p-t", 80, 40, "the game: the same trainer", "h", fs=66)
          + gstart_s.html() + tag("@p-g", 80, 480, "trainer.exe ac_client.exe (process 22800)", 28)
          + cmt(gstart_s, "@p-m1", 5, "F7 ammo: freeze [[[ac_client.exe+17E0A8]+364]+14]") + cmt(gstart_s, "@p-m2", 6, "F8 NOP: found at +C73EF, saved FF 08")
          + C_TABLE.html()
          + tag("@p-g2", 80, 760, "lab/trainer.cpp, lines 53 and 54: no code address, a chain and a signature", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-d", <<same>>, 1.02, 0.4); land("#@p-g2", <<same+0.4>>);
    land("#@p-m1", <<chain>>, 1.05); land("#@p-m2", <<six>>, 1.05);
"""),

    Scene("gfreeze", "F seven: holding twenty. I hold the trigger. The magazine flickers between nineteen and twenty: the game takes "
                     "a round, and the trainer writes twenty back, ten times a second. F seven again: off.",
          media=gf_m, early=False,
          body=txt("@p-t", 30, 30, "F7: the freeze", "h", fs=66)
          + tag("@p-b", 30, 760, "the HUD, bottom left: the magazine", 28)
          + tag("@p-a", 1040, 60, "trainer.exe ac_client.exe", 28)
          + wmt(gf_k, "@p-m1", 8, "F7 ammo: ON, holding 20") + wmt(gf_k, "@p-m2", 9, "F7 ammo: off")
          + paused("gfreeze", 660, 760)[0],
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", 0.6); land("#@p-b", 0.8);
    land("#@p-m1", <<holding>>, 1.1); land("#@p-m2", <<off>>, 1.1);
""" + paused("gfreeze", 660, 760)[1]),

    Scene("gpatch", "F eight: F F zero eight becomes nine zero nine zero. Now the code itself takes nothing: I hold the trigger, the gun "
                    "fires, and the magazine stays at twenty, without a flicker.",
          media=gp_m, early=False,
          body=txt("@p-t", 30, 30, "F8: the patch", "h", fs=66)
          + tag("@p-b", 30, 760, "the HUD, bottom left: the magazine", 28)
          + tag("@p-a", 1040, 60, "trainer.exe ac_client.exe", 28)
          + wmt(gp_k, "@p-m1", 10, "F8 NOP: ON, +C73EF reads 90 90")
          + paused("gpatch", 660, 760)[0],
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", 0.6); land("#@p-b", 0.8);
    land("#@p-m1", <<becomes>>, 1.1);
""" + paused("gpatch", 660, 760)[1]),

    Scene("gclose", "And the X, with the patch on. The trainer's window is gone. Peek reads six bytes at plus C seven three E"
                    " F: F F zero eight, eight D four four two four one C, the original code. I fire, and the magazine counts"
                    " down. Trainer dot log: original bytes back.",
          media=gc_m, early=False,
          body=txt("@p-t", 30, 30, "the X, in the game", "h", fs=66)
          + tag("@p-a", 1040, 60, "trainer.exe ac_client.exe", 28)
          + tag("@p-c", 1040, 722, "peek.exe ac_client.exe C73EF 6", 24)
          + tag("@p-b", 30, 760, "the HUD, bottom left: the magazine", 28)
          + wmt(gc_p, "@p-m1", 1, "ac_client.exe+C73EF: FF 08 8D 44 24 1C")
          + term("@p-d", 1040, 220, 850, [esc("the window is closing"), esc("  +C73EF: original bytes back, reads FF 08"),
                                          esc("handle closed. Bye.")], fs=26, lh=1.45)
          + tag("@p-g9", 1040, 150, "trainer.log, this game run", 28)
          + paused("gclose", 660, 760)[0],
          js=f"""
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", 0.6); land("#@p-c", 0.9); land("#@p-b", 1.0);
    blurOut("#@p-k, #@p-a", {close_at("gclose")}, 0.15);
    land("#@p-m1", <<six>>, 1.1);
    land("#@p-d", <<log>>, 1.02, 0.4); land("#@p-g9", <<log>>);
""" + paused("gclose", 660, 760)[1]),

    # ------------------------------------------------------------------ recap, practice, next
    Scene("recap", "So: a Process owns the handle. Read is a template, at the size of the game's pointers. A Patch puts its "
                   "bytes back in its destructor. A handler turns the X and Control C into a normal exit. And a signature "
                   "not found exactly once switches its cheat off.",
          body=txt("@p-t", 190, 50, "a trainer worth keeping", "h", fs=84)
          + card("@p-a", 190, 210, 360, 110, "Process", 50, "soft") + txt("@p-al", 600, 235, "owns the handle, five rights", "m", fs=44)
          + card("@p-b", 190, 340, 360, 110, "read&lt;T&gt;", 50, "soft") + txt("@p-bl", 600, 365, "walk&lt;uint32_t&gt; for the game", "m", fs=44)
          + card("@p-c", 190, 470, 360, 110, "Patch", 50, "soft") + txt("@p-cl", 600, 495, "~Patch(): the bytes go back", "m", fs=44)
          + card("@p-d", 190, 600, 360, 110, "handler", 50, "soft") + txt("@p-dl", 600, 625, "the X, Ctrl+C: a normal exit", "m", fs=44)
          + card("@p-e", 190, 730, 360, 110, "not 1", 50, "on") + txt("@p-el", 600, 755, 'the cheat <span class="@p-acc">switches itself off</span>', "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-a", <<process>>); blurIn("#@p-al", <<handle>>);
    land("#@p-b", <<template>>); blurIn("#@p-bl", <<pointers>>);
    land("#@p-c", <<patch>>); blurIn("#@p-cl", <<destructor>>);
    land("#@p-d", <<handler>>); blurIn("#@p-dl", <<normal>>);
    land("#@p-e", <<signature>>); blurIn("#@p-el", <<switches>>);
"""),

    Scene("practice", "Your practice, files in the description: run the trainer on Target, turn F eight on, and leave three "
                      "ways: End, Control C, the X. After each, peek must read F F C eight. Then change the last byte of F "
                      "eight's signature: the status line must say not found, and F six and F seven still work.",
          body=txt("@p-t", 80, 40, "practice", "h", fs=96)
          + tag("@p-g", 80, 780, "target.cpp, trainer.cpp, peek.cpp, build.bat: links in the description", 30)
          + build_s.html() + tag("@p-g2", 80, 430, "build.bat, for real", 28)
          + txt("@p-a", 480, 200, "1. target.exe, then trainer.exe target.exe", "m", fs=38)
          + txt("@p-a2", 480, 260, '2. F8 on, then leave: <span class="@p-acc">End, Ctrl+C, the X</span>', "m", fs=38)
          + txt("@p-a3", 480, 320, "3. after each: type trainer.log", "m", fs=38)
          + txt("@p-a4", 480, 380, "&nbsp;&nbsp;&nbsp;peek.exe target.exe 100D 2  &rarr;  FF C8", "m", fs=38)
          + txt("@p-b", 480, 500, "4. F8's signature: 41 14 &rarr; 41 15, build again", "m", fs=38)
          + txt("@p-b2", 480, 560, '&nbsp;&nbsp;&nbsp;status line: <span class="@p-acc">not found</span>; F6 and F7 still work', "m", fs=38)
          + txt("@p-c", 480, 660, "in target.exe the changed signature occurs 0 times", "m", fs=30, color=DIMC),
          js="""
    wipe("#@p-t", <<practice-0.2>>, 0.5);
    land("#@p-g", <<description-0.4>>);
    land("#@p-k", <<description>>, 1.02, 0.4); land("#@p-g2", <<description+0.4>>);
    blurIn("#@p-a", <<run>>); blurIn("#@p-a2", <<three>>); blurIn("#@p-a3", <<after>>); blurIn("#@p-a4", <<peek>>);
    blurIn("#@p-b", <<change>>); blurIn("#@p-c", <<change+0.6>>); blurIn("#@p-b2", <<status>>);
"""),

    Scene("next", "Next time: the same trainer in Python. Different language, the same Windows calls underneath. Which way out did "
                  "you test first, and did it put every byte back? Tell me in the comments.",
          body=txt("@p-s", 192, 110, "WHAT COMES NEXT", "m", fs=64)
          + txt("@p-a", 192, 210, "The Same Trainer", "h", fs=110) + txt("@p-b", 192, 340, '<span class="@p-acc">in Python</span>', "h", fs=96)
          + card("@p-x", 192, 500, 760, 120, "another language", 46, "soft")
          + card("@p-y", 992, 500, 760, 120, "the same Windows calls", 44, "on")
          + txt("@p-q", 192, 700, "Which way out did you test first,", "m", fs=46)
          + txt("@p-q2", 192, 770, "and did it put every byte back?", "m", fs=46)
          + txt("@p-q3", 192, 850, '<span class="@p-acc">Tell me in the comments.</span>', "m", fs=46),
          js="""
    blurIn("#@p-s", 0.3);
    wipe("#@p-a", <<same>>, 0.6); wipe("#@p-b", <<python>>, 0.5);
    land("#@p-x", <<different>>); land("#@p-y", <<calls>>);
    blurIn("#@p-q", <<which>>); blurIn("#@p-q2", <<byte>>); blurIn("#@p-q3", <<tell-0.2>>);
"""),
]

if __name__ == "__main__":
    build(__file__, scenes, "Game Hacking from Scratch 12: Build a Real Trainer: Hotkeys, Toggles and a Clean Exit")
