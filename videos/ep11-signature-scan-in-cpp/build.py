"""Game Hacking from Scratch, episode 11: Find Code by Its Bytes From Your Own Program (Arc 3, episode 3).

Long-form YouTube episode. Every screenshot and recording is real: lab/trainer.cpp (built 64-bit with lab/build.bat, also
as trainer_chunks.exe, the mistake on purpose) run in a plain console against episode 8's findme.exe (lab/findme.cpp, built
twice by build.bat: build 1 and build 2) and against AssaultCube 1.3.0.2 (open source, single player, offline). The capture
session is lab/ep11_cap.py in the repo's lab folder; prep_clips.py cuts the recordings. All numbers come from that session
(findme build 1: process 39268, build 2: process 27276; one game run, process 27136) and lab/*.out.txt.
   Run: python build.py
"""
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from kit import Scene, Shot, bar, build, card, cells, fit_clip, tag, term, tile, txt  # noqa: E402,F401

A = Path(__file__).resolve().parent / "assets"
LAB = Path(__file__).resolve().parent / "lab"
M = 20                              # console shots and clips have a 20 px margin (prep_clips.py)
CON = (788, 792)                    # a trainer console clip: 48 columns x 22 rows (16 x 36 px per character), plus the margin
FME = (832, 288)                    # findme.exe's console clip: 52 x 8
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
    to two, and the indent all the lines share is removed; nothing else changes."""
    lines = (LAB / f).read_text(encoding="utf-8").splitlines()[a - 1:b]
    lines = [re.sub(r"(\S)\s{3,}//", r"\1  //", ln) for ln in lines]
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
    cw = min(M + 16 * cols + 12, Image.open(A / f"shots/{name}.png").width)   # never past the screenshot's right edge
    return shot(id, name, x, y, round(cw * scale) + 16, (0, 36 * r0, cw, 36 * (r1 - r0 + 1)))


def cm(s, id, row, c0, n, pad=8, rows=1):
    """A highlight on console text: row (of the source image), first column, number of columns. The ring sits in the
    gap between console rows (glyphs fill offsets 7..33 of each 36-pixel row), so it never covers an underscore."""
    x, y = s.pos(M + 16 * c0, 36 * row)
    w, h = round(16 * n * s.s), round(36 * rows * s.s)
    return (f'      <div id="{id}" class="{{p}}-mark" style="left: {x - 6}px; top: {y - 2}px; width: {w + 12}px; '
            f'height: {h + 8}px"></div>' + chr(10))


def clip(id, name, x, y, w, size, start=0.0):
    """A recording in a frame: returns (Shot for marks, media function for Scene)."""
    s = Shot(id, A / f"clips/{name}.mp4", x, y, w, size=size)

    def media(dur):
        p = fit_clip(A / f"clips/{name}.mp4", dur, start)
        s.path, s.src = p, f"assets/clips/{p.name}"
        return s.video(0, dur)
    return s, media


def both(*media):
    return lambda dur: "".join(m(dur) for m in media)


def findme_pair(name, start=0.0):
    """findme.exe (left) and the trainer's console (right), the same recording; both at 1:1."""
    f, fm = clip("@p-f", f"{name}_findme", 80, 190, FME[0] + 16, FME, start)
    k, km = clip("@p-k", f"{name}_con", 1020, 150, CON[0] + 16, CON, start)
    return f, k, both(fm, km)


def game_pair(name, start=0.0):
    """The game (left) and the trainer's console (right, 1:1), the same recording."""
    g, gm = clip("@p-g", f"{name}_game", 40, 150, 1036, GAME, start)
    k, km = clip("@p-k", f"{name}_con", 1096, 150, CON[0] + 16, CON, start)
    return g, k, both(gm, km)


def kc(k, id, raw_row, c0, n, pad=8):
    """A highlight on the trainer's console inside a clip (clip row = raw row - 1)."""
    return cm(k, id, raw_row - 1, c0, n, pad)


# ---- code cards: the real file (lines picked by number) ----
CHEATS = src(33, 42)
PARSE = src(50, 67)
MATCH = src(69, 74)
MODULE = src(98, 105)
QUERY = src(158, 170)
SEARCH = src(134, 138)
RIGHTS = src(248, 253)
ONE = src(283, 291)

C_CHEATS = Code(80, 150, 1760, CHEATS, 24, 1.42)
C_PARSE = Code(80, 130, 1760, PARSE, 27, 1.34)
C_MATCH = Code(80, 150, 1760, MATCH, 28, 1.42)
C_MODULE = Code(80, 150, 1100, MODULE, 30, 1.42)
C_QUERY = Code(80, 130, 1760, QUERY, 25, 1.38)
C_SEARCH = Code(80, 150, 1760, SEARCH, 25, 1.5)
C_RIGHTS = Code(80, 150, 1760, RIGHTS, 30, 1.42)
C_ONE = Code(80, 150, 1500, ONE, 26, 1.42)
for _c in (C_CHEATS, C_PARSE, C_MATCH, C_MODULE, C_QUERY, C_SEARCH, C_RIGHTS, C_ONE):
    assert _c.width() <= _c.w, (_c.lines[0], _c.width(), _c.w)

SIG23 = "F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 ?? ?? ?? ??"


def sig(id, x, y, text, fs=40, w=None):
    """A signature as one dark strip; ?? is highlighted."""
    return term(id, x, y, w or 1760, [text.replace("??", hi("??"))], fs=fs, lh=1.3)


# ---- recordings ----
cold_g, cold_k, cold_m = game_pair("cold")
gpa_g, gpa_k, gpa_m = game_pair("gpatch")
gend_g, gend_k, gend_m = game_pair("gend")
b1_f, b1_k, b1_m = findme_pair("fb1")
b1e_f, b1e_k, b1e_m = findme_pair("fb1e")
b2_f, b2_k, b2_m = findme_pair("fb2")
b2e_f, b2e_k, b2e_m = findme_pair("fb2e")

# ---- stills (console rows at 1:1) ----
answer = con("@p-k", "f_answer", 1000, 170, 1, 9, cols=40)
short = con("@p-k", "f_short", 80, 150, 1, 16, cols=52)
chunks = con("@p-k", "f_chunks_end", 80, 150, 1, 16, cols=60)
b1_scan = con("@p-k", "f_b1_start", 80, 150, 8, 16, cols=44)
b1_mod = con("@p-k2", "f_b1_start", 80, 640, 5, 5, cols=42)
g_two = con("@p-k", "g_two", 80, 150, 5, 23, cols=52)
g_scan = con("@p-k", "g_start", 80, 150, 5, 15, cols=44)
build_s = con("@p-k", "p_build", 80, 180, 1, 5, cols=16)
answer_p = con("@p-s", "f_answer", 480, 680, 1, 4, cols=38)


def region_bands(x, y, w, h):
    """findme.exe's five regions as VirtualQueryEx reported them (f_b1_start), as one bar, widths to scale."""
    regs = [(0x0, 0x1000, "read only", "soft"), (0x1000, 0x18000, "execute read", "on"), (0x19000, 0xC000, "read only", "soft"),
            (0x25000, 0x2000, "rw", "soft"), (0x27000, 0x4000, "ro", "soft")]
    total, out, cx = 0x2B000, "", x
    for i, (off, size, label, kind) in enumerate(regs):
        bw = max(round(w * size / total), 40)
        out += card(f"@p-r{i}", cx, y, bw, h, label if bw > 200 else "", 30, kind)
        out += txt(f"@p-o{i}", cx, y + h + 18, f"+{off:X}", "m", fs=28, color=DIMC) if bw > 100 or i == 0 else ""
        cx += bw
    return out


scenes = [
    # ------------------------------------------------------------------ cold open
    Scene("cold", "This is AssaultCube, offline, and I am holding the trigger. The magazine stays at twenty. My trainer was never "
                  "told where the code that takes a round is. It was given six bytes, searched the game for them, and found exactly "
                  "one place.",
          media=cold_m, early=False,
          body=txt("@p-t", 80, 40, "no address: six bytes", "h", fs=66)
          + tag("@p-b", 40, 770, "AssaultCube 1.3.0.2, offline, single player", 28)
          + tag("@p-a", 1096, 30, "trainer.exe ac_client.exe", 28)
          + txt("@p-e", 40, 850, "the HUD, bottom left: magazine 20", "m", fs=30, color=DIMC)
          + txt("@p-e2", 40, 900, "the view climbs: recoil, trigger held", "m", fs=30, color=DIMC)
          + kc(cold_k, "@p-m1", 7, 3, 17) + kc(cold_k, "@p-m2", 14, 3, 30),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-b", 0.5); land("#@p-a", 0.8);
    blurIn("#@p-e", <<stays>>); blurIn("#@p-e2", <<stays+0.6>>);
    land("#@p-m1", <<six>>, 1.1); land("#@p-m2", <<exactly>>, 1.1);
"""),

    Scene("hook", "By the end of this video, your trainer will find its own code. Last time, it patched plus C seven three E F because "
                  "we typed that address in, and an update can move it. Today it searches for the bytes, like Cheat Engine in episode "
                  "eight, from our own program.",
          body=txt("@p-t", 190, 70, "today: find it by its bytes", "h", fs=84)
          + card("@p-a", 190, 250, 700, 130, "0xC73EF", 70, "soft") + txt("@p-al", 190, 400, "episode 10: typed in by us", "m", fs=40, color=DIMC)
          + txt("@p-r", 940, 255, "&rarr;", "h", fs=100)
          + tile("@p-b", 1100, 240, 640, 150, "FF 08 8D 44 24 1C", 52)
          + txt("@p-bl", 1100, 410, "searched for, from C++", "m", fs=40)
          + card("@p-c", 190, 560, 760, 120, "an update moves code", 42, "soft")
          + card("@p-d", 1000, 560, 740, 120, "episode 8: Cheat Engine", 42, "soft")
          + txt("@p-e", 190, 770, 'today: <span class="@p-acc">our own scanner</span>', "h", fs=64),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<plus>>); blurIn("#@p-al", <<typed>>);
    land("#@p-c", <<update>>);
    blurIn("#@p-r", <<searches-0.3>>); land("#@p-b", <<bytes>>); blurIn("#@p-bl", <<bytes+0.4>>);
    land("#@p-d", <<cheat>>); wipe("#@p-e", <<own>>, 0.6);
"""),

    Scene("title", "This is Game Hacking from Scratch. Episode eleven: find code by its bytes, from your own program.",
          body=txt("@p-s", 192, 250, "GAME HACKING FROM SCRATCH", "m", fs=64)
          + txt("@p-a", 192, 360, "Find Code by Its Bytes", "h", fs=124) + txt("@p-b", 192, 510, '<span class="@p-acc">From Your Own Program</span>', "h", fs=112)
          + tile("@p-e", 192, 760, 460, 130, "EPISODE 11", 60),
          js="""
    blurIn("#@p-s", <<game>>);
    wipe("#@p-a", <<find-0.3>>, 0.6);
    wipe("#@p-b", <<own-0.4>>, 0.6);
    land("#@p-e", <<episode>>);
"""),

    # ------------------------------------------------------------------ why bytes (episode 8)
    Scene("moved", "Episode eight showed why an address is not enough. Find Me, build one: the sub S S that takes a hit sits at plus one "
                   "zero two A. Build two added one new function, and the same instruction moved to plus one zero eight A.",
          body=txt("@p-t", 80, 40, "episode 8: the code moved", "h", fs=72)
          + card("@p-a", 80, 220, 820, 130, "build 1: findme.exe+102A", 46, "soft")
          + card("@p-b", 80, 420, 820, 130, "build 2: findme.exe+108A", 46, "on")
          + txt("@p-bl", 80, 580, "one new function: rest()", "m", fs=40)
          + answer.html() + tag("@p-g", 1000, 520, "findme.exe answer: where its subss really is", 28)
          + cm(answer, "@p-m1", 3, 23, 15) + cm(answer, "@p-m2", 8, 23, 15)
          + txt("@p-e", 80, 760, "a fixed address belongs to one build", "h", fs=56),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.5, 1.02, 0.4); land("#@p-g", 1.0);
    land("#@p-a", <<one#1>>); land("#@p-m1", <<plus>>, 1.1);
    land("#@p-b", <<two#1>>); blurIn("#@p-bl", <<function>>); land("#@p-m2", <<moved>>, 1.1);
    wipe("#@p-e", <<moved+0.6>>, 0.6);
"""),

    Scene("samebytes", "The address moved. The bytes did not: F three, zero F, five C, C eight, in both builds. So episode eight searched for "
                       "the bytes: the instruction and the lines after it, twenty-three bytes, with four wildcards where the code holds the "
                       "distance to a global counter.",
          body=txt("@p-t", 80, 40, "the bytes did not move", "h", fs=72)
          + cells("@p-x", 80, 190, ["F3", "0F", "5C", "C8"], size=170, gap=24)
          + txt("@p-xl", 880, 230, "subss xmm1,xmm0<br>in build 1 and in build 2", "m", fs=40)
          + sig("@p-s", 80, 480, SIG23, fs=40)
          + txt("@p-sl", 80, 600, "episode 8's signature: 23 bytes", "m", fs=40)
          + card("@p-a", 80, 700, 1000, 120, "?? ?? ?? ?? = any byte", 50, "on")
          + txt("@p-al", 1120, 715, "the distance to a global:<br>it changed when the code moved", "m", fs=34, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    each(".c-@p-x", <<f>>, 0.3); blurIn("#@p-xl", <<both>>);
    land("#@p-s", <<instruction>>, 1.02, 0.4); blurIn("#@p-sl", <<twenty-three>>);
    land("#@p-a", <<wildcards>>); blurIn("#@p-al", <<wildcards+0.5>>);
"""),

    Scene("jobs", "Cheat Engine did four jobs for that search. Turn the text into bytes. Find the module in memory. Read it, region by "
                  "region. And search it, keeping only an answer of exactly one. Today, each job is a few lines of our trainer.",
          body=txt("@p-t", 80, 40, "four jobs", "h", fs=80)
          + card("@p-a", 80, 200, 840, 140, "1. parse the text", 50, "soft") + txt("@p-al", 80, 360, '"F3 0F ?? C8" &rarr; bytes', "m", fs=36, color=DIMC)
          + card("@p-b", 1000, 200, 840, 140, "2. find the module", 50, "soft") + txt("@p-bl", 1000, 360, "base and size", "m", fs=36, color=DIMC)
          + card("@p-c", 80, 470, 840, 140, "3. read, region by region", 44, "soft") + txt("@p-cl", 80, 630, "VirtualQueryEx", "m", fs=36, color=DIMC)
          + card("@p-d", 1000, 470, 840, 140, "4. search: exactly one", 46, "on") + txt("@p-dl", 1000, 630, "or touch nothing", "m", fs=36, color=DIMC)
          + txt("@p-e", 80, 780, 'each job: <span class="@p-acc">a few lines of trainer.cpp</span>', "h", fs=56),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<turn>>); blurIn("#@p-al", <<bytes>>);
    land("#@p-b", <<module>>); blurIn("#@p-bl", <<memory>>);
    land("#@p-c", <<read>>); blurIn("#@p-cl", <<region#2>>);
    land("#@p-d", <<search#2>>); blurIn("#@p-dl", <<exactly>>);
    wipe("#@p-e", <<today>>, 0.6);
"""),

    # ------------------------------------------------------------------ job 1: parse
    Scene("parse", "Job one: parse. Take a short pattern: F three, zero F, five C, C eight, and two wildcards. Each pair of hex digits "
                   "becomes a byte. Each pair of question marks becomes a placeholder, and a second list, known, remembers which bytes "
                   "must match.",
          body=txt("@p-t", 80, 40, "job 1: text into bytes", "h", fs=72)
          + sig("@p-s", 80, 170, '"F3 0F 5C C8 ?? ??"', fs=56, w=1000)
          + txt("@p-l1", 80, 360, "bytes", "m", fs=44)
          + cells("@p-x", 330, 330, ["F3", "0F", "5C", "C8", "00", "00"], size=150, gap=22, on=(4, 5))
          + txt("@p-l2", 80, 560, "known", "m", fs=44)
          + cells("@p-y", 330, 530, ["1", "1", "1", "1", "0", "0"], size=150, gap=22, on=(4, 5))
          + txt("@p-e", 80, 740, '0 = <span class="@p-acc">any byte matches here</span>', "h", fs=60)
          + txt("@p-f", 80, 850, "the 00 is only a placeholder: it is never compared", "m", fs=36, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-s", <<pattern>>, 1.02, 0.4);
    blurIn("#@p-l1", <<pair>>); each(".c-@p-x", <<byte>>, 0.15);
    blurIn("#@p-f", <<placeholder>>);
    blurIn("#@p-l2", <<second>>); each(".c-@p-y", <<known>>, 0.15);
    wipe("#@p-e", <<must>>, 0.6);
"""),

    Scene("parsecode", "In code: read the text word by word. Two question marks: push a zero, and false into known. Two hex digits: S T R "
                       "to U L, base sixteen, and true. Anything else is not a byte: parse says so, and stops.",
          body=txt("@p-t", 80, 30, "parse()", "h", fs=72)
          + C_PARSE.html()
          + C_PARSE.mark("@p-m1", 4, "words >> w") + C_PARSE.mark("@p-m2", 5, 'w == "??"')
          + C_PARSE.mark("@p-m3", 7, "sig.known.push_back(false)") + C_PARSE.mark("@p-m4", 9, "strtoul(w.c_str(), nullptr, 16)")
          + C_PARSE.mark("@p-m5", 10, "sig.known.push_back(true)") + C_PARSE.mark("@p-m6", 12, 'printf("not a byte: %s\\n", w.c_str());')
          + tag("@p-g", 1100, 40, "lab/trainer.cpp, lines 50 to 67", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<word>>, 1.05); land("#@p-m2", <<question>>, 1.05); land("#@p-m3", <<false>>, 1.05);
    land("#@p-m4", <<s>>, 1.03); land("#@p-m5", <<true>>, 1.05); land("#@p-m6", <<anything>>, 1.03);
"""),

    Scene("match", "Matching at one place is a short loop over the signature. A known byte must be equal. A wildcard is skipped: it "
                   "matches anything. One difference, and this place is out.",
          body=txt("@p-t", 80, 40, "match_at(): one place", "h", fs=72)
          + C_MATCH.html()
          + C_MATCH.mark("@p-m1", 2, "for (size_t k = 0; k < sig.bytes.size(); k++)")
          + C_MATCH.mark("@p-m2", 3, "p[k] != sig.bytes[k]") + C_MATCH.mark("@p-m3", 3, "sig.known[k] &&") + C_MATCH.mark("@p-m4", 3, "return false;")
          + txt("@p-l1", 80, 560, "memory", "m", fs=36) + cells("@p-x", 300, 530, ["F3", "0F", "5C", "C8", "0F", "28"], size=110, gap=16)
          + txt("@p-l2", 80, 700, "pattern", "m", fs=36) + cells("@p-y", 300, 670, ["F3", "0F", "5C", "C8", "??", "??"], size=110, gap=16, on=(4, 5))
          + txt("@p-e", 1100, 560, "findme.exe+102A,<br>build 1", "m", fs=36, color=DIMC)
          + txt("@p-f", 1100, 700, 'a match: <span class="@p-acc">the ?? never look</span>', "m", fs=36)
          + txt("@p-g", 80, 840, "lab/trainer.cpp, lines 69 to 74", "m", fs=32, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); blurIn("#@p-g", 1.0);
    land("#@p-m1", <<loop>>, 1.03);
    blurIn("#@p-l1", <<known>>); each(".c-@p-x", <<known>>, 0.08); blurIn("#@p-e", <<known+0.5>>);
    land("#@p-m2", <<equal>>, 1.05);
    blurIn("#@p-l2", <<wildcard>>); each(".c-@p-y", <<wildcard>>, 0.08); land("#@p-m3", <<skipped>>, 1.05); blurIn("#@p-f", <<anything>>);
    land("#@p-m4", <<difference>>, 1.05);
"""),

    # ------------------------------------------------------------------ job 2: the module
    Scene("module", "Job two: where to search. Episode nine's module snapshot gave us the base. The same entry holds mod Base Size: how "
                    "many bytes the module spans in memory. For Find Me: two B thousand.",
          body=txt("@p-t", 80, 40, "job 2: the module's base and size", "h", fs=66)
          + C_MODULE.html()
          + C_MODULE.mark("@p-m1", 3, "me.modBaseAddr") + C_MODULE.mark("@p-m2", 4, "me.modBaseSize")
          + tag("@p-g", 1240, 160, "lab/trainer.cpp, lines 98 to 105", 28)
          + txt("@p-e", 1240, 260, "episode 9:<br>Module32FirstW,<br>Module32NextW", "m", fs=36, color=DIMC)
          + b1_mod.html() + tag("@p-g2", 80, 560, "the trainer, findme.exe build 1", 28)
          + cm(b1_mod, "@p-m3", 5, 29, 11)
          + tile("@p-a", 1000, 720, 700, 140, "0x2B000 bytes", 60),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    blurIn("#@p-e", <<nine>>); land("#@p-m1", <<base#2>>, 1.05);
    land("#@p-m2", <<size>>, 1.05);
    land("#@p-g2", <<find-0.3>>); land("#@p-k2", <<find>>, 1.03, 0.4); land("#@p-m3", <<thousand-0.4>>, 1.1); land("#@p-a", <<thousand>>);
"""),

    Scene("regions", "But those bytes are not one block. Episode two showed memory as regions, each with its own permissions, and episode "
                     "four matched them to the sections of the E X E: the code is execute and read, constants read only, globals read and "
                     "write.",
          body=txt("@p-t", 80, 40, "a module is several regions", "h", fs=72)
          + txt("@p-l", 80, 180, "findme.exe in memory: 2B000 bytes, five regions", "m", fs=40)
          + region_bands(80, 260, 1760, 140)
          + card("@p-a", 80, 520, 540, 120, "execute read", 46, "on") + txt("@p-al", 80, 660, "the code", "m", fs=40)
          + card("@p-b", 690, 520, 540, 120, "read only", 46, "soft") + txt("@p-bl", 690, 660, "constants", "m", fs=40)
          + card("@p-c", 1300, 520, 540, 120, "read write", 46, "soft") + txt("@p-cl", 1300, 660, "globals", "m", fs=40)
          + txt("@p-e", 80, 790, "episode 2: the memory map. episode 4: the section table", "m", fs=38, color=DIMC)
          + txt("@p-f", 80, 870, "sizes as VirtualQueryEx reported them, build 1", "m", fs=30, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5); blurIn("#@p-l", 0.5);
    each("#@p-r0, #@p-r1, #@p-r2, #@p-r3, #@p-r4", <<block>>, 0.12); each("#@p-o0, #@p-o1, #@p-o2, #@p-o4", <<block+0.2>>, 0.12); blurIn("#@p-f", <<block+0.6>>);
    blurIn("#@p-e", <<two>>);
    land("#@p-a", <<code>>); blurIn("#@p-al", <<code+0.2>>);
    land("#@p-b", <<constants>>); blurIn("#@p-bl", <<constants+0.2>>);
    land("#@p-c", <<globals>>); blurIn("#@p-cl", <<globals+0.2>>);
"""),

    Scene("chunks", "So why not read it in big pieces? This build, trainer chunks, reads sixty-four K at a time, without asking. The third "
                    "piece runs past the end of Find Me's two B thousand bytes. Read Process Memory fails: error two nine nine.",
          body=txt("@p-t", 80, 40, "trainer_chunks.exe: 64 KB at a time", "h", fs=64)
          + chunks.html()
          + cm(chunks, "@p-m1", 5, 15, 25) + cm(chunks, "@p-m2", 12, 3, 6) + cm(chunks, "@p-m3", 12, 13, 36)
          + tag("@p-g", 1100, 140, "build.bat: /DREAD_IN_CHUNKS", 28)
          + card("@p-a", 1100, 230, 740, 110, "+0 .. +10000", 40, "soft")
          + card("@p-b", 1100, 360, 740, 110, "+10000 .. +20000", 40, "soft")
          + card("@p-c", 1100, 490, 740, 110, "+20000 .. +30000", 40, "on")
          + txt("@p-cl", 1100, 620, "but the module ends<br>at +2B000", "m", fs=38),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-a", <<sixty-four>>); land("#@p-b", <<time>>);
    land("#@p-c", <<third>>); blurIn("#@p-cl", <<third+0.6>>); land("#@p-m1", <<thousand>>, 1.1);
    land("#@p-m2", <<fails-0.4>>, 1.1); land("#@p-m3", <<error>>, 1.05);
"""),

    Scene("inaccessible", "Microsoft's documentation says it plainly: the read fails if it crosses into an area of the process that is "
                          "inaccessible. Here our signature sat in the first piece, so it was found. In the last forty-four K, nothing would "
                          "ever be.",
          body=txt("@p-t", 80, 40, "one bad page fails the call", "h", fs=66)
          + card("@p-q0", 80, 180, 1760, 200, "", 30, "soft")
          + txt("@p-q", 110, 205, "ReadProcessMemory, Microsoft Learn:", "m", fs=34, color=DIMC)
          + txt("@p-q2", 110, 265, "&quot;The function fails if the requested read operation crosses", "m", fs=38)
          + txt("@p-q3", 110, 320, "into an area of the process that is inaccessible.&quot;", "m", fs=38)
          + card("@p-a", 80, 470, 840, 130, "+0: read, 1 found", 50, "soft")
          + card("@p-b", 1000, 470, 840, 130, "+20000: failed", 50, "on")
          + txt("@p-bl", 1000, 630, "2B000 - 20000 = B000 bytes:<br>44 KB never searched", "m", fs=40)
          + txt("@p-e", 80, 800, 'ask first: <span class="@p-acc">where does each region end?</span>', "h", fs=56),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-q0", <<documentation-0.3>>, 1.02); blurIn("#@p-q", <<documentation>>); blurIn("#@p-q2", <<fails>>); blurIn("#@p-q3", <<inaccessible-0.5>>);
    land("#@p-a", <<first>>); land("#@p-b", <<last>>); blurIn("#@p-bl", <<forty-four>>);
    wipe("#@p-e", <<last+0.4>>, 0.6);
"""),

    # ------------------------------------------------------------------ job 3: region by region
    Scene("query", "Virtual Query Ex asks Windows about one address, and fills in a memory basic information: where its region starts, how "
                   "big it is, whether it is committed, and its protection. We read it only if it is committed and readable, in one "
                   "read, then jump to its end and ask again.",
          body=txt("@p-t", 80, 30, "job 3: VirtualQueryEx, region by region", "h", fs=60)
          + C_QUERY.html()
          + C_QUERY.mark("@p-m1", 2, "VirtualQueryEx(h, (LPCVOID)addr, &mbi, sizeof(mbi))")
          + C_QUERY.mark("@p-m2", 6, "mbi.BaseAddress") + C_QUERY.mark("@p-m3", 6, "mbi.RegionSize")
          + C_QUERY.mark("@p-m4", 8, "mbi.State == MEM_COMMIT")
          + C_QUERY.mark("@p-m5", 8, "!(mbi.Protect & (PAGE_NOACCESS | PAGE_EXECUTE | PAGE_GUARD))")
          + C_QUERY.mark("@p-m6", 12, "std::vector<BYTE> buf(stop - addr);")
          + tag("@p-g", 80, 820, "lab/trainer.cpp, lines 158 to 170 (the loop ends with addr = stop, line 181)", 28)
          + txt("@p-e", 80, 900, "PAGE_EXECUTE alone: run, but not read", "m", fs=32, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 1.0);
    land("#@p-m1", <<asks>>, 1.03);
    land("#@p-m2", <<starts>>, 1.05); land("#@p-m3", <<big>>, 1.05);
    land("#@p-m4", <<committed#1>>, 1.05); land("#@p-m5", <<protection>>, 1.03); blurIn("#@p-e", <<readable>>);
    land("#@p-m6", <<one#2>>, 1.05);
"""),

    Scene("rights", "Virtual Query Ex needs one more right on the handle: process query information, says Microsoft's documentation. That "
                    "makes five rights, and the comments still say which call needs which.",
          body=txt("@p-t", 80, 40, "OpenProcess: one more right", "h", fs=72)
          + C_RIGHTS.html()
          + C_RIGHTS.mark("@p-m1", 3, "PROCESS_QUERY_INFORMATION") + C_RIGHTS.mark("@p-m2", 3, "// VirtualQueryEx")
          + tag("@p-g", 80, 600, "Microsoft Learn, VirtualQueryEx: the handle must have been opened with PROCESS_QUERY_INFORMATION", 28)
          + txt("@p-e", 80, 720, 'five rights, <span class="@p-acc">each for a call we make</span>', "h", fs=56)
          + txt("@p-f", 80, 820, "episode 10: the other four", "m", fs=38, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); blurIn("#@p-f", 1.0);
    land("#@p-m1", <<process>>, 1.05); land("#@p-g", <<documentation>>);
    wipe("#@p-e", <<five>>, 0.6); land("#@p-m2", <<comments>>, 1.05);
"""),

    Scene("scanfm", "Here is the scan of Find Me, build one. Five regions, and Windows describes each one. Only one is execute read: the "
                    "code. That is where the signature turns up, once. The read only and read write regions are searched too: nothing.",
          body=txt("@p-t", 80, 40, "the scan of findme.exe, build 1", "h", fs=66)
          + b1_scan.html()
          + cm(b1_scan, "@p-m1", 10, 3, 39, rows=5) + cm(b1_scan, "@p-m2", 11, 3, 39) + cm(b1_scan, "@p-m3", 15, 3, 26)
          + tile("@p-a", 1000, 260, 700, 140, "1 found", 70)
          + txt("@p-al", 1000, 430, "in the code region", "m", fs=40)
          + txt("@p-e", 1000, 560, "and 0 in the other four", "m", fs=40, color=DIMC)
          + tag("@p-g", 80, 560, "trainer.exe findme.exe (the full signature)", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<five>>, 1.05);
    blurOut("#@p-m1", <<execute-0.2>>); land("#@p-m2", <<execute>>, 1.05);
    land("#@p-a", <<once>>); blurIn("#@p-al", <<once+0.3>>); land("#@p-m3", <<once+0.6>>, 1.05);
    blurIn("#@p-e", <<searched>>);
"""),

    # ------------------------------------------------------------------ job 4: search, exactly one
    Scene("search", "Job four: search. At every position in the region, try a match. Every hit goes into a list, as an address in the "
                    "other program: the region's start, plus the position.",
          body=txt("@p-t", 80, 40, "job 4: every position", "h", fs=72)
          + C_SEARCH.html()
          + C_SEARCH.mark("@p-m1", 2, "for (size_t i = 0; i + sig.bytes.size() <= buf.size(); i++)")
          + C_SEARCH.mark("@p-m2", 3, "match_at(&buf[i], sig)") + C_SEARCH.mark("@p-m3", 3, "hits.push_back(at + i)")
          + tag("@p-g", 80, 420, "lab/trainer.cpp, lines 134 to 138", 28)
          + cells("@p-x", 80, 560, ["F3", "0F", "5C", "C8", "0F", "28", "C1", "48"], size=120, gap=14)
          + txt("@p-l", 80, 720, "slide the pattern one byte at a time", "m", fs=40)
          + txt("@p-e", 80, 800, 'a hit: <span class="@p-acc">at + i</span>, an address in findme.exe', "m", fs=40),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<every>>, 1.03); each(".c-@p-x", <<every+0.3>>, 0.08); blurIn("#@p-l", <<position#1>>);
    land("#@p-m2", <<match>>, 1.05); land("#@p-m3", <<list>>, 1.05); blurIn("#@p-e", <<start>>);
"""),

    Scene("one", "Then episode eight's rule: exactly one result. Zero means the code has changed. Two or more means the signature is not "
                 "unique, and the trainer cannot know which is the right one. Anything but one, and it touches nothing.",
          body=txt("@p-t", 80, 40, "exactly one, or nothing", "h", fs=72)
          + C_ONE.html()
          + C_ONE.mark("@p-m1", 0, "hits.size() != 1") + C_ONE.mark("@p-m2", 1, 'printf("6. %zu results, not exactly one: nothing is patched\\n", hits.size());')
          + tag("@p-g", 80, 610, "lab/trainer.cpp, lines 283 to 291", 28)
          + card("@p-a", 1620, 150, 260, 110, "0", 60, "soft")
          + card("@p-b", 1620, 290, 260, 110, "2+", 60, "soft")
          + card("@p-c", 1620, 430, 260, 110, "1", 60, "on")
          + txt("@p-e", 80, 720, 'anything but one: <span class="@p-acc">touch nothing</span>', "h", fs=60)
          + txt("@p-f", 80, 830, "episode 8: add bytes until exactly one result is left", "m", fs=36, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9); blurIn("#@p-f", <<eight>>);
    land("#@p-m1", <<exactly>>, 1.05); land("#@p-c", <<one#1>>);
    land("#@p-a", <<zero>>); land("#@p-b", <<two>>);
    land("#@p-m2", <<anything>>, 1.03); wipe("#@p-e", <<touches>>, 0.6);
"""),

    Scene("short", "Here is that rule at work: the short pattern, on Find Me. Two results. Plus one zero two A, and plus one zero seven A: the "
                   "sub S S of sprint, which subtracts the same way. Nothing is patched.",
          body=txt("@p-t", 80, 40, '"F3 0F 5C C8 ?? ??": two results', "h", fs=64)
          + short.html()
          + cm(short, "@p-m0", 1, 5, 42) + cm(short, "@p-m1", 14, 3, 25) + cm(short, "@p-m2", 15, 3, 25) + cm(short, "@p-m3", 16, 0, 50)
          + tag("@p-g", 1000, 170, "findme.exe build 1", 28)
          + card("@p-a", 1000, 640, 840, 110, "+102A: hit()", 46, "soft") + card("@p-b", 1000, 780, 840, 110, "+107A: sprint()", 46, "soft")
          + txt("@p-e", 1000, 260, "episode 8: the four bytes<br>alone found two as well", "m", fs=36, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4); land("#@p-g", 0.9); land("#@p-m0", <<short>>, 1.05); blurIn("#@p-e", <<pattern>>);
    land("#@p-m1", <<plus>>, 1.05); land("#@p-a", <<plus+0.3>>);
    land("#@p-m2", <<plus#2>>, 1.05); land("#@p-b", <<sprint>>);
    land("#@p-m3", <<nothing>>, 1.05);
"""),

    # ------------------------------------------------------------------ proof: findme build 1 and build 2
    Scene("b1", "Now episode eight's full signature, built into the trainer. Build one: exactly one, at plus one zero two A. F eight "
                "writes four NOPs over the sub S S. I press H, twice: hits taken goes up, and the health stays at one hundred.",
          media=b1_m, early=False,
          body=txt("@p-t", 80, 40, "build 1: found, patched", "h", fs=66)
          + tag("@p-g1", 80, 120, "findme.exe, build 1", 30) + tag("@p-g2", 1020, 60, "trainer.exe findme.exe", 28)
          + kc(b1_k, "@p-m1", 16, 3, 28) + kc(b1_k, "@p-m2", 18, 0, 46)
          + b1_f.mark("@p-m3", 140, 72, 140, 36, pad=6) + b1_f.mark("@p-m4", 340, 72, 220, 36, pad=6)
          + txt("@p-e", 80, 600, "the hotkeys and H were pressed<br>with findme.exe in front", "m", fs=30, color=DIMC)
          + tag("@p-p0", 700, 120, "paused 7.9 s", 28)
          + tag("@p-p1", 700, 120, "paused", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g1", 0.3); land("#@p-g2", 0.4); blurIn("#@p-e", 0.8);
    land("#@p-m1", <<exactly>>, 1.1); land("#@p-m2", <<writes>>, 1.05);
    land("#@p-m4", <<taken>>, 1.1); land("#@p-m3", <<health>>, 1.1);
    land("#@p-p0", 1.5); blurOut("#@p-p0", 9.4);
    land("#@p-p1", 12.5); blurOut("#@p-p1", 13.4);
"""),

    Scene("b1end", "End puts F three, zero F, five C, C eight back, and reads them back. One more H: seventy-five. Find Me is as it was.",
          media=b1e_m, early=False,
          body=txt("@p-t", 80, 40, "End: the bytes back", "h", fs=72)
          + tag("@p-g1", 80, 120, "findme.exe, build 1 (same run)", 30) + tag("@p-g2", 1020, 60, "trainer.exe findme.exe", 28)
          + kc(b1e_k, "@p-m1", 21, 2, 37) + b1e_f.mark("@p-m3", 140, 72, 140, 36, pad=6)
          + tag("@p-p0", 700, 120, "paused 4.2 s", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g1", 0.3); land("#@p-g2", 0.4);
    land("#@p-m1", <<reads>>, 1.1); land("#@p-m3", <<seventy-five>>, 1.1);
    land("#@p-p0", 3.1); blurOut("#@p-p0", 7.3);
"""),

    Scene("b2", "Now the update: build two. The same trainer dot E X E, not rebuilt, not one line changed. Exactly one again, this time "
                "at plus one zero eight A. F eight: four NOPs again, now at the new place. H, and H again: hits taken goes up, and the "
                "health stays at one hundred.",
          media=b2_m, early=False,
          body=txt("@p-t", 80, 40, "build 2: same trainer", "h", fs=66)
          + tag("@p-g1", 80, 120, "findme.exe, build 2", 30) + tag("@p-g2", 1020, 60, "trainer.exe findme.exe", 28)
          + kc(b2_k, "@p-m1", 16, 3, 28) + kc(b2_k, "@p-m2", 18, 0, 46)
          + b2_f.mark("@p-m4", 296, 0, 160, 36, pad=6)
          + b2_f.mark("@p-m3", 140, 72, 140, 36, pad=6) + b2_f.mark("@p-m5", 340, 72, 220, 36, pad=6)
          + card("@p-a", 80, 620, 860, 110, "build 1: +102A", 44, "soft") + card("@p-b", 80, 760, 860, 110, "build 2: +108A", 44, "on")
          + tag("@p-p0", 700, 120, "paused 11.2 s", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g1", 0.3); land("#@p-g2", 0.4); land("#@p-m4", <<two>>, 1.1);
    land("#@p-a", <<changed>>); land("#@p-m1", <<plus>>, 1.1); land("#@p-b", <<plus+0.4>>);
    land("#@p-m2", <<nops>>, 1.05); land("#@p-m5", <<taken>>, 1.1); land("#@p-m3", <<health>>, 1.1);
    land("#@p-p0", 1.6); blurOut("#@p-p0", 12.8);
"""),

    Scene("b2end", "End: the original bytes are back at plus one zero eight A, and the next hit costs twenty-five again.",
          media=b2e_m, early=False,
          body=txt("@p-t", 80, 40, "build 2: End", "h", fs=72)
          + tag("@p-g1", 80, 120, "findme.exe, build 2 (same run)", 30) + tag("@p-g2", 1020, 60, "trainer.exe findme.exe", 28)
          + kc(b2e_k, "@p-m1", 21, 2, 37) + b2e_f.mark("@p-m3", 140, 72, 140, 36, pad=6)
          + txt("@p-e", 80, 640, 'one signature,<br>both builds,<br><span class="@p-acc">no address</span>', "h", fs=56)
          + tag("@p-p0", 700, 120, "paused 2.0 s", 28),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-g1", 0.3); land("#@p-g2", 0.4);
    land("#@p-m1", <<back>>, 1.1); land("#@p-m3", <<twenty-five>>, 1.1);
    wipe("#@p-e", <<next>>, 0.6);
    land("#@p-p0", 3.1); blurOut("#@p-p0", 5.1);
"""),

    # ------------------------------------------------------------------ the game
    Scene("gsig", "Now the game. Episode eight's six bytes: F F zero eight, the dec at the address in E A X, then eight D, four four, two four, one C, the "
                  "L E A after it. In Cheat Engine, they found exactly one place.",
          body=txt("@p-t", 80, 40, "AssaultCube: episode 8's six bytes", "h", fs=64)
          + term("@p-d", 80, 170, 1300, ["ac_client.exe+C73EC   8B 46 14      mov eax,[esi+14]",
                                          "ac_client.exe+C73EF   " + hi("FF 08") + "         " + hi("dec [eax]"),
                                          "ac_client.exe+C73F1   " + hi("8D 44 24 1C") + "   " + hi("lea eax,[esp+1C]")], fs=32, lh=1.6)
          + tag("@p-g", 80, 410, "bytes read from this game run (process 27136) before the scan", 28)
          + cells("@p-x", 80, 520, ["FF", "08"], size=150, gap=18)
          + cells("@p-y", 450, 520, ["8D", "44", "24", "1C"], size=150, gap=18, on=(0, 1, 2, 3))
          + txt("@p-xl", 80, 700, "dec [eax]", "m", fs=40) + txt("@p-yl", 450, 700, "lea eax,[esp+1C]", "m", fs=40)
          + card("@p-a", 1260, 520, 580, 150, "Found: 1", 64, "soft") + txt("@p-al", 1260, 700, "episode 8, Cheat Engine", "m", fs=34, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-d", 0.3, 1.02, 0.4); land("#@p-g", 1.0);
    each(".c-@p-x", <<f>>, 0.2); blurIn("#@p-xl", <<dec>>);
    each(".c-@p-y", <<d>>, 0.2); blurIn("#@p-yl", <<l>>);
    land("#@p-a", <<exactly>>); blurIn("#@p-al", <<cheat>>);
"""),

    Scene("gtwo", "First, only F F zero eight. In A C client's own module: fifty-four results, forty-four of them in the code. "
                  "Cheat Engine found fifty-three in episode eight: the same forty-four in the code, and nine read only. The fifty-fourth "
                  "is in read write memory, and it is not in the file: it was written there while the game ran. "
                  "Two bytes are not a signature, and the trainer refuses.",
          body=txt("@p-t", 80, 40, '"FF 08" alone: 54 results', "h", fs=68)
          + g_two.html()
          + cm(g_two, "@p-m1", 6, 0, 36) + cm(g_two, "@p-m2", 10, 3, 40) + cm(g_two, "@p-m3", 23, 0, 51) + cm(g_two, "@p-m5", 13, 3, 40) + cm(g_two, "@p-m4", 12, 3, 40)
          + tag("@p-g", 1000, 170, 'trainer.exe ac_client.exe "FF 08"', 28)
          + tile("@p-a", 1000, 300, 700, 140, "54", 90) + txt("@p-al", 1000, 470, "44 in the code region", "m", fs=40)
          + txt("@p-c", 1000, 545, "episode 8, Cheat Engine: 53<br>= 44 code + 9 read only", "m", fs=34, color=DIMC)
          + txt("@p-c2", 1000, 645, "#54, read write: not in the file,<br>written at run time", "m", fs=34, color=DIMC)
          + txt("@p-e", 1000, 780, "the trainer refuses:<br>nothing is patched", "m", fs=40, color=ACC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m3", <<results>>, 1.05); land("#@p-a", <<fifty-four>>);
    land("#@p-m2", <<forty-four>>, 1.05); blurIn("#@p-al", <<code>>);
    blurIn("#@p-c", <<fifty-three>>); land("#@p-m5", <<nine>>, 1.05);
    blurIn("#@p-c2", <<fifty-fourth>>); land("#@p-m4", <<fifty-fourth>>, 1.05);
    blurIn("#@p-e", <<signature>>);
"""),

    Scene("gscan", "Now all six bytes. One B nine thousand bytes, in five regions: the header, then the sections from episode four's "
                   "table. Two neighbours with the same protection share one region. The code is at plus one thousand. One result: plus "
                   "C seven three E F, the address we typed in last time.",
          body=txt("@p-t", 80, 40, "six bytes: exactly one", "h", fs=72)
          + g_scan.html()
          + cm(g_scan, "@p-m1", 5, 26, 12) + cm(g_scan, "@p-m2", 10, 3, 39) + cm(g_scan, "@p-m3", 15, 3, 32)
          + tag("@p-g", 80, 580, "trainer.exe ac_client.exe, the same game run", 28)
          + card("@p-a", 1000, 180, 840, 110, "episode 4: .text at 401000", 38, "soft")
          + txt("@p-al", 1000, 306, "+0: the header, not a section", "m", fs=30, color=DIMC)
          + txt("@p-al2", 1000, 350, "+1A5000: _RDATA and .rsrc, one region", "m", fs=30, color=DIMC)
          + tile("@p-b", 1000, 420, 840, 150, "+C73EF", 90)
          + txt("@p-bl", 1000, 600, "episode 10: typed in.<br>today: found by its bytes", "m", fs=40)
          + txt("@p-e", 80, 800, "a 32-bit game, a 64-bit trainer: the scan only compares bytes", "m", fs=34, color=DIMC),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-k", 0.3, 1.02, 0.4); land("#@p-g", 0.9); blurIn("#@p-e", 1.3);
    land("#@p-m1", <<nine>>, 1.05);
    blurIn("#@p-al", <<header>>); land("#@p-a", <<table>>); blurIn("#@p-al2", <<share>>);
    land("#@p-m2", <<code>>, 1.05);
    land("#@p-m3", <<result>>, 1.05); land("#@p-b", <<plus#2>>); blurIn("#@p-bl", <<plus#2+0.6>>);
"""),

    Scene("gpatch", "F eight: F F zero eight becomes nine zero nine zero. I hold the trigger: the gun fires, and the magazine stays at "
                    "twenty. The scan found the place; two NOPs did the rest.",
          media=gpa_m, early=False,
          body=txt("@p-t", 80, 40, "the patch, in the game", "h", fs=72)
          + tag("@p-a", 40, 770, "the same recording as the cold open", 28)
          + tag("@p-p", 1100, 60, "paused 3.6 s", 28)
          + txt("@p-e", 40, 850, "the HUD, bottom left: magazine 20", "m", fs=30, color=DIMC)
          + txt("@p-e2", 40, 900, "the view climbs: recoil, trigger held", "m", fs=30, color=DIMC)
          + kc(gpa_k, "@p-m1", 17, 0, 38) + kc(gpa_k, "@p-m2", 18, 2, 35),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", 0.5);
    land("#@p-p", 2.0); blurOut("#@p-p", 5.5);
    land("#@p-m1", <<becomes>>, 1.1); land("#@p-m2", <<nine#2>>, 1.1);
    blurIn("#@p-e", <<stays-0.3>>); blurIn("#@p-e2", <<trigger>>);
"""),

    Scene("gend", "End: F F zero eight is back, read back from the game. Now I fire again, and this time the magazine counts down, "
                  "to ten. The trainer said bye, and the game is as it was.",
          media=gend_m, early=False,
          body=txt("@p-t", 80, 40, "End, in the game", "h", fs=72)
          + tag("@p-a", 40, 770, "the same game run, right after the patch", 28)
          + tag("@p-p", 1100, 60, "paused 3.6 s", 28)
          + kc(gend_k, "@p-m1", 20, 2, 35) + kc(gend_k, "@p-m2", 21, 0, 8),
          js="""
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", 0.5);
    land("#@p-p", 1.9); blurOut("#@p-p", 5.4);
    land("#@p-m1", <<back>>, 1.1); land("#@p-m2", <<bye>>, 1.1);
"""),

    Scene("noaddress", "Look at the trainer's table now. There is no address in it: only what the code looks like, and what to write there. "
                       "If the game is rebuilt and the code moves, the scan finds it in its new place. If the bytes themselves change, it "
                       "finds zero, and patches nothing.",
          body=txt("@p-t", 80, 40, "no address anywhere", "h", fs=72)
          + C_CHEATS.html()
          + C_CHEATS.mark("@p-m1", 3, '"F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 ?? ?? ?? ??"')
          + C_CHEATS.mark("@p-m2", 7, '"FF 08 8D 44 24 1C"')
          + C_CHEATS.mark("@p-m3", 4, "{0x90, 0x90, 0x90, 0x90}") + C_CHEATS.mark("@p-m4", 8, "{0x90, 0x90}")
          + tag("@p-g", 80, 590, "lab/trainer.cpp, lines 33 to 42", 28)
          + card("@p-a", 80, 700, 860, 120, "code moved: found again", 42, "soft")
          + card("@p-b", 980, 700, 860, 120, "bytes changed: 0, no patch", 42, "on"),
          js="""
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g", 0.9);
    land("#@p-m1", <<looks>>, 1.03); land("#@p-m2", <<looks+0.4>>, 1.05);
    land("#@p-m3", <<write>>, 1.05); land("#@p-m4", <<write+0.3>>, 1.05);
    land("#@p-a", <<moves>>); land("#@p-b", <<zero>>);
"""),

    # ------------------------------------------------------------------ recap, practice, next
    Scene("recap", "So: parse the text into bytes and a known list. Take the module's base and size. Ask Virtual Query Ex region by "
                   "region, and read only what is readable. Try every position. Patch only on exactly one result, and put the bytes "
                   "back on End.",
          body=txt("@p-t", 190, 50, "a signature scan, in C++", "h", fs=84)
          + card("@p-a", 190, 210, 300, 110, "parse", 50, "soft") + txt("@p-al", 540, 235, "bytes + known (?? = any)", "m", fs=44)
          + card("@p-b", 190, 340, 300, 110, "module", 50, "soft") + txt("@p-bl", 540, 365, "modBaseAddr, modBaseSize", "m", fs=44)
          + card("@p-c", 190, 470, 300, 110, "regions", 50, "soft") + txt("@p-cl", 540, 495, "VirtualQueryEx: committed, readable", "m", fs=40)
          + card("@p-d", 190, 600, 300, 110, "search", 50, "soft") + txt("@p-dl", 540, 625, "every position", "m", fs=44)
          + card("@p-e", 190, 730, 300, 110, "one", 50, "on") + txt("@p-el", 540, 755, 'exactly one, <span class="@p-acc">or touch nothing</span>', "m", fs=44),
          js="""
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-a", <<parse-0.3>>); blurIn("#@p-al", <<known>>);
    land("#@p-b", <<module-0.3>>); blurIn("#@p-bl", <<size>>);
    land("#@p-c", <<ask-0.3>>); blurIn("#@p-cl", <<readable>>);
    land("#@p-d", <<try-0.3>>); blurIn("#@p-dl", <<position>>);
    land("#@p-e", <<patch-0.3>>); blurIn("#@p-el", <<exactly>>);
"""),

    Scene("practice", "Your practice: the files are in the description. Build with build dot bat, start Find Me build one, and run the "
                      "trainer with your own signature in quotes: it lists what it finds, and patches nothing. Find one for the sub S S "
                      "of sprint: exactly one result, in both builds. Find Me answer tells you where it really is.",
          body=txt("@p-t", 80, 40, "practice", "h", fs=96)
          + tag("@p-g", 620, 70, "findme.cpp, trainer.cpp, build.bat: links in the description", 30)
          + build_s.html() + tag("@p-g2", 80, 400, "build.bat, for real", 28)
          + txt("@p-a", 480, 200, '1. build1\\findme.exe, then', "m", fs=40)
          + txt("@p-a2", 480, 255, 'trainer.exe findme.exe "<span class="@p-acc">your bytes</span>"', "m", fs=40)
          + txt("@p-a3", 480, 310, "scan only: it lists the results, patches nothing", "m", fs=34, color=DIMC)
          + txt("@p-b", 480, 420, "2. the subss of sprint(): exactly 1 result,", "m", fs=40)
          + txt("@p-b2", 480, 475, "in build 1 and in build 2", "m", fs=40)
          + txt("@p-c", 480, 580, "3. check it: findme.exe answer", "m", fs=40)
          + answer_p.html() + tag("@p-g3", 1140, 690, "where it really is", 28),
          js="""
    wipe("#@p-t", <<practice-0.2>>, 0.5);
    land("#@p-g", <<description-0.4>>);
    land("#@p-k", <<build-0.2>>, 1.02, 0.4); land("#@p-g2", <<build>>);
    blurIn("#@p-a", <<start>>); blurIn("#@p-a2", <<own>>); blurIn("#@p-a3", <<lists>>);
    blurIn("#@p-b", <<sprint-0.4>>); blurIn("#@p-b2", <<both>>);
    blurIn("#@p-c", <<answer-0.4>>); land("#@p-s", <<answer>>, 1.03, 0.4); land("#@p-g3", <<really>>);
"""),

    Scene("next", "Next time: this trainer puts the bytes back only on End. Close its window, and the patch stays. Episode twelve: "
                  "a trainer worth keeping. Which byte of a signature would you turn into a wildcard first, and why? Tell me in the "
                  "comments.",
          body=txt("@p-s", 192, 110, "WHAT COMES NEXT", "m", fs=64)
          + txt("@p-a", 192, 210, "A Trainer Worth Keeping", "h", fs=100) + txt("@p-b", 192, 330, '<span class="@p-acc">Hotkeys, Toggles, a Clean Exit</span>', "h", fs=76)
          + card("@p-x", 192, 480, 760, 120, "restores only on End", 46, "soft")
          + card("@p-y", 992, 480, 760, 120, "closed: the patch stays", 44, "on")
          + txt("@p-q", 192, 700, "Which byte of a signature would you", "m", fs=46)
          + txt("@p-q2", 192, 770, "turn into a wildcard first, and why?", "m", fs=46)
          + txt("@p-q3", 192, 850, '<span class="@p-acc">Tell me in the comments.</span>', "m", fs=46),
          js="""
    blurIn("#@p-s", 0.3);
    land("#@p-x", <<only>>); land("#@p-y", <<stays>>);
    wipe("#@p-a", <<twelve>>, 0.6); wipe("#@p-b", <<keeping>>, 0.5);
    blurIn("#@p-q", <<byte-0.2>>); blurIn("#@p-q2", <<wildcard>>); blurIn("#@p-q3", <<tell-0.2>>);
"""),
]

if __name__ == "__main__":
    build(__file__, scenes, "Game Hacking from Scratch 11: Find Code by Its Bytes From Your Own Program")
