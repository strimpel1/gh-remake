"""Game Hacking from Scratch, episode 10: write it back (code-along, Arc 3, episode 2).

One continuous code-along. Every capture is real and comes from one session on this PC (lab/ep10_vs.py drives Visual
Studio Community 2026 in its own settings hive, lab/ep10_session.py runs Target, the game and the consoles,
lab/ep10_docs_hl.py renders the live Microsoft Learn pages in Chrome): the code is typed into Visual Studio as
vs_steps.txt says, take by take, and every take's file equals the stage lab/ep10_vs.py dumps from vs_steps.txt; the
last take equals lab/trainer.cpp. prep_clips.py crops the raw recordings; this file cuts them to the narration.
Narration: narration.py.   Run: python prep_clips.py && python build.py
"""
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from kit import Scene, Shot, bar, build, card, tag, term, tile, txt  # noqa: E402
from narration import N  # noqa: E402

HERE = Path(__file__).resolve().parent
A = HERE / "assets"
CL, SH, DOCS = A / "clips", A / "shots", A / "shots" / "docs"
LAB = HERE / "lab"
SAY = dict(N)
DIMC = "#6A9188"
STATIC = __import__("os").environ.get("GH_STATIC") == "1"   # layout check of docs and cards before the captures exist
REC0 = 1.5          # a raw recording starts about 1.5 s before the first logged step (ep06_cap.Rec)

CSS = """
    .{p}-note { position: absolute; background: #fff; color: #0B2A30; border: 6px solid #0B2A30; box-shadow: 8px 8px 0 #0B2A30;
      font-family: 'IBM Plex Mono', monospace; font-weight: 700; padding: 14px 22px; line-height: 1.3; }
    .{p}-note .k { color: #E8490F; }
    .{p}-note .d { color: #6A9188; font-weight: 500; }
"""


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def hi(s):
    return f'<span class="hi">{s}</span>'


def note(id, x, y, w, html, fs=32):
    return f'      <div id="{id}" class="{{p}}-note" style="left: {x}px; top: {y}px; width: {w}px; font-size: {fs}px">{html}</div>\n'


def k(s):
    return f'<span class="k">{esc(s)}</span>'


def d(s):
    return f'<span class="d">{s}</span>'


def S(sid, body, js, media=None, early=True, exit=True):
    return Scene(sid, SAY[sid], body=body, js=js, media=media, early=early, css=CSS, exit=exit)


# ------------------------------------------------------------------ clips: cut to the narration
def vsize(p):
    if STATIC and not Path(p).exists():
        return 1920, 1080
    out = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height", "-of", "csv=p=0",
                          str(p)], capture_output=True, text=True).stdout.strip()
    w, h = out.split(",")
    return int(w), int(h)


def log(name):
    """The steps log of a raw take: [(raw seconds, text)]. Times are moved by REC0 to raw video time."""
    out = []
    if STATIC and not (CL / f"{name}.steps.txt").exists():
        return [(0.0, "")]
    for ln in (CL / f"{name}.steps.txt").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\s*(\d+\.\d+)\s+(.*)", ln)
        if m:
            out.append((float(m.group(1)) + REC0, m.group(2)))
    return out


def at(name, needle, k=0, done=False):
    """Raw time of the k-th log line containing needle (done=True: the time that step finished)."""
    sp = " ".join(needle.split())                      # indentation in the typed lines does not matter
    hits = [(t, s) for t, s in log(name) if sp in " ".join(s.split())]
    if STATIC and log(name) == [(0.0, "")]:
        return 0.0
    if len(hits) <= k:
        sys.exit(f"{name}: no log line {needle!r} ({k})")
    t, s = hits[k]
    if done:
        m = re.search(r"\(done (\d+\.\d+)\)", s)
        return float(m.group(1)) + REC0
    return t


def cut(name, a, b, dur, maxspeed=1.0, holds=(), speed=None):
    """Raw clip assets/clips/<name>.mp4 from a to b, made exactly dur long: typing may run up to maxspeed times faster
    (never a game or a program's output: those are only paused, holds = [(raw time, seconds)]), and the last frame is
    held if it is shorter. speed: an exact typing speed instead (for a take with holds: (b - a) / speed + holds = dur).
    Cached by its parameters."""
    a, b = round(a, 2), round(b, 2)
    if speed is None:
        speed = min(maxspeed, max(1.0, (b - a + sum(h for _, h in holds)) / dur)) if maxspeed > 1 else 1.0
    tag_ = f"{a}_{b}_{dur}_{speed:.2f}" + "".join(f"_h{t}-{h}" for t, h in holds)
    out = CL / "cut" / f"{name}__{tag_}.mp4"
    if not out.exists():
        out.parent.mkdir(exist_ok=True)
        src = CL / f"{name}.mp4"
        pieces, t0 = [], a
        for t, h in sorted(holds):
            pieces.append((t0, t, h))
            t0 = t
        pieces.append((t0, b, 0))
        chains, labels = [], []
        for i, (p, q, h) in enumerate(pieces):
            c = f"[0:v]trim={p}:{q},setpts=(PTS-STARTPTS)/{speed:.4f},fps=30"
            if h:
                c += f",tpad=stop_mode=clone:stop_duration={h}"
            chains.append(c + f"[p{i}]")
            labels.append(f"[p{i}]")
        fc = ";".join(chains) + f";{''.join(labels)}concat=n={len(labels)}:v=1,tpad=stop_mode=clone:stop_duration={dur}[o]"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-filter_complex", fc, "-map", "[o]", "-t", str(dur),
                        "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "30", "-an", str(out)], check=True)
    return out


def cut_ranges(name, ranges, dur, maxspeed=1.0, speed=None):
    """Like cut(), from several raw ranges joined end to end: for Visual Studio dialogs, to drop the seconds the
    automation waits on an open list (nothing changes on screen there). Never used on a game or a program's output."""
    total = sum(b - a for a, b in ranges)
    if speed is None:
        speed = min(maxspeed, max(1.0, total / dur)) if maxspeed > 1 else 1.0
    tag_ = "_".join(f"{a}-{b}" for a, b in ranges) + f"_{dur}_{speed:.2f}"
    out = CL / "cut" / f"{name}__r{tag_}.mp4"
    if not out.exists():
        out.parent.mkdir(exist_ok=True)
        chains = [f"[0:v]trim={a}:{b},setpts=(PTS-STARTPTS)/{speed:.4f},fps=30[p{i}]" for i, (a, b) in enumerate(ranges)]
        fc = ";".join(chains) + ";" + "".join(f"[p{i}]" for i in range(len(ranges))) + \
            f"concat=n={len(ranges)}:v=1,tpad=stop_mode=clone:stop_duration={dur}[o]"
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(CL / f"{name}.mp4"), "-filter_complex", fc, "-map", "[o]",
                        "-t", str(dur), "-c:v", "libx264", "-crf", "16", "-pix_fmt", "yuv420p", "-g", "30", "-an", str(out)], check=True)
    return out, speed


class Clip:
    """A prepared recording in a frame. media(a, b, ...) cuts it to the scene; marks use the clip's own pixels."""

    def __init__(self, id, name, x, y, w, crop=None):
        self.id, self.name = id, name
        self.size = vsize(CL / f"{name}.mp4")
        self.shot = Shot(id, CL / f"{name}.mp4", x, y, w, crop=crop, size=self.size)

    def media(self, a, b, maxspeed=1.0, holds=(), speed=None):
        def m(dur):
            if STATIC and not (CL / f"{self.name}.mp4").exists():
                return ""
            p = cut(self.name, a, b, dur, maxspeed, holds, speed)
            self.shot.path, self.shot.src = p, "assets/clips/cut/" + p.name
            return self.shot.video(0, dur)
        return m

    def media_ranges(self, ranges, maxspeed=1.0, speed=None):
        def m(dur):
            if STATIC and not (CL / f"{self.name}.mp4").exists():
                return ""
            p, _ = cut_ranges(self.name, ranges, dur, maxspeed, speed)
            self.shot.path, self.shot.src = p, "assets/clips/cut/" + p.name
            return self.shot.video(0, dur)
        return m

    def mark(self, id, x, y, w, h, pad=6):
        return self.shot.mark(id, x, y, w, h, pad=pad)

    @property
    def h(self):
        return self.shot.h


def both(*ms):
    return lambda dur: "".join(m(dur) for m in ms)


# ------------------------------------------------------------------ Visual Studio
VX, VY, VW = 32, 26, 1856          # the VS window (cropped above its status bar) fills the frame


def vs(take, a=None, b=None, maxspeed=1.8, holds=(), speed=None):
    """Visual Studio while a take is typed: from step/line `a` to `b` (needles in its log, or raw seconds)."""
    c = Clip("@p-v", f"vs_{take}", VX, VY, VW)
    ta = a if isinstance(a, (int, float)) else (at(f"vs_{take}", a) - 0.4 if a else 0.0)
    tb = b if isinstance(b, (int, float)) else (at(f"vs_{take}", b) + 0.2 if b else log(f"vs_{take}")[-1][0] + 1.0)
    return c, c.media(ta, tb, maxspeed, holds, speed)


def png(name):
    p = SH / f"{name}.png"
    return p if p.exists() or not STATIC else DOCS / "wpm.png"


def vstill(id, name, crop=None, x=VX, y=VY, w=VW):
    return Shot(id, png(name), x, y, w, crop=crop if png(name).name != "wpm.png" else (0, 0, 1920, 1000))


# ------------------------------------------------------------------ docs: the live pages
def _boxes(name):
    return json.loads((DOCS / f"{name}.boxes.json").read_text())["boxes"]


def lines_of(name, phrase):
    """The phrase's on-screen boxes, one per text line (page pixels): [(x, y, w, h)]."""
    bs = _boxes(name)
    key = phrase if phrase in bs else next(k_ for k_ in bs if k_.startswith(phrase))
    rows = []
    for x, y, w, h in sorted(bs[key], key=lambda r: (r[1], r[0])):
        for r in rows:
            if abs(r[1] - y) < 8:
                x0, x1 = min(r[0], x), max(r[0] + r[2], x + w)
                r[0], r[2], r[3] = x0, x1 - x0, max(r[3], h)
                break
        else:
            rows.append([x, y, w, h])
    return [tuple(r) for r in rows]


def dbox(name, phrase):
    """The box of a phrase (page pixels). "y:<top>-<bottom>" is a span of page rows instead: a whole paragraph, measured
    on the page image (its text rows), so a crop starts at its first line and never shows a sliver of the line above."""
    if phrase.startswith("y:"):
        a, b = map(int, phrase[2:].split("-"))
        return 0, a, 0, b - a
    ls = lines_of(name, phrase)
    x0, y0 = min(r[0] for r in ls), min(r[1] for r in ls)
    return x0, y0, max(r[0] + r[2] for r in ls) - x0, max(r[1] + r[3] for r in ls) - y0


def dmark(s, id, name, phrase, pad=6):
    """Marks on a phrase, one per line it covers. Returns (html, selector). Every mark must lie inside the crop."""
    html, sel = "", []
    for i, (x, y, w, h) in enumerate(lines_of(name, phrase)):
        assert s.cy <= y - 2 and y + h + 2 <= s.cy + s.ch and s.cx <= x - 4 and x + w + 4 <= s.cx + s.cw, (name, phrase, s.cx, s.cy, s.cw, s.ch)
        mid = id if i == 0 else f"{id}-{i}"
        html += s.mark(mid, x - 4, y - 2, w + 8, h + 4, pad=pad)
        sel.append("#" + mid)
    return html, ", ".join(sel)


def doc(name, top, h=500, x=80, y=150, w=1760, cx=430, cw=1080, id="@p-d"):
    """A piece of a docs page: page pixels cx..cx+cw wide, from `top` (a phrase, or page y) down h pixels."""
    y0 = dbox(name, top)[1] - 40 if isinstance(top, str) else top
    return Shot(id, DOCS / f"{name}.png", x, y, w, crop=(cx, y0, cw, h))


def docpieces(name, pieces, y=140, bottom=990, cx=430, cw=1080, x=80, maxw=1760, pad=12, gap=34, maxs=2.4, single=False):
    """Pieces of one page stacked top to bottom. pieces: [[(phrase, word or None), ...], ...]; each piece is cropped to
    its phrases (+pad); a word puts a mark on its phrase at that word. single: within a piece, a mark goes when the next
    one lands (rows of a syntax block are closer than a mark is tall). Returns (body, js)."""
    spans = []
    for pc in pieces:
        bx = [dbox(name, ph) for ph, _ in pc]
        spans.append((min(b[1] for b in bx) - pad, max(b[1] + b[3] for b in bx) + pad))
    total = sum(b - a for a, b in spans)
    s_ = min((maxw - 16) / cw, (bottom - y - gap * (len(pieces) - 1) - 16 * len(pieces)) / total, maxs)
    w = round(cw * s_ + 16)
    body, js, yy = "", "", y
    for i, (pc, (a, b)) in enumerate(zip(pieces, spans)):
        sh = Shot(f"@p-d{i}", DOCS / f"{name}.png", x, yy, w, crop=(cx, a, cw, b - a))
        body += sh.html()
        js += f'    land("#@p-d{i}", {0.3 if i == 0 else 0.3 + i * 0.0}, 1.02, 0.4);\n' if i == 0 else ""
        prev = None
        for j, (ph, word) in enumerate(pc):
            if word:
                h, sel = dmark(sh, f"@p-m{i}{j}", name, ph)
                body += h
                js += f'    land("{sel}", <<{word}>>, 1.05);\n'
                if single and prev:
                    js += f'    tl.to("{prev}", {{ opacity: 0, duration: 0.15 }}, <<{word}>>);\n'
                prev = sel
        yy += sh.h + gap
    return body, js, yy


def docscene(sid, name, head, pieces, extra="", extra_js="", later=(), **kw):
    """A docs beat: a heading naming the page, its pieces, a mark on each phrase at its word.
    later: indexes of pieces that appear at a word instead of at the start: {index: word}."""
    body, js, _ = docpieces(name, pieces, **kw)
    later = dict(later)
    for i in range(1, len(pieces)):
        js += f'    land("#@p-d{i}", {"<<" + later[i] + ">>" if i in later else 0.3}, 1.02, 0.4);\n'
    body = txt("@p-t", 80, 36, head, "h", fs=56) + body + extra
    return S(sid, body, '    wipe("#@p-t", 0.3, 0.4);\n' + js + extra_js)


def reqscene(sid, head, items, appear=None, marks=()):
    """The Header and Library rows of each page's Requirements table (real page pixels, "req:<row>" boxes), one crop per
    function with its name beside it. appear: {index: word} (default: all at the start); marks: [(index, row, word)]."""
    crops = []
    for name, page in items:
        hb, lb = _boxes(page)["req:Header"][0], _boxes(page)["req:Library"][0]
        crops.append((name, page, hb[0] - 2, hb[1] - 4, hb[2] + 4, lb[1] + lb[3] + 4 - (hb[1] - 4)))
    gap, top, bottom, x, maxw = 22, 160, 985, 640, 1200
    total = sum(c[5] for c in crops)
    sc = min((maxw - 16) / crops[0][4], (bottom - top - gap * (len(crops) - 1) - 16 * len(crops)) / total, 1.35)
    w = round(crops[0][4] * sc + 16)
    body, js, yy = txt("@p-t", 80, 40, head, "h", fs=56), '    wipe("#@p-t", 0.3, 0.4);\n', top
    appear = appear or {}
    for i, (name, page, cx, cy, cw, ch) in enumerate(crops):
        sh = Shot(f"@p-d{i}", DOCS / f"{page}.png", x, yy, w, crop=(cx, cy, cw, ch))
        body += sh.html() + txt(f"@p-n{i}", 80, yy + sh.h // 2 - 22, name, "m", fs=34)
        when = f"<<{appear[i]}>>" if i in appear else f"{0.4 + 0.12 * i:.2f}"
        js += f'    land("#@p-d{i}", {when}, 1.02, 0.4); blurIn("#@p-n{i}", {when});\n'
        for j, (mi, row, word) in enumerate(marks):
            if mi == i:
                bx, by, bw, bh = _boxes(page)["req:" + row][0]
                body += sh.mark(f"@p-m{i}{j}", bx, by + 2, bw, bh - 4, pad=5)
                js += f'    land("#@p-m{i}{j}", <<{word}>>, 1.05);\n'
        yy += sh.h + gap
    return S(sid, body, js)


# ------------------------------------------------------------------ consoles and the game, from the run recordings
GAMEW = 1000


def run_t(name, a, b, holds=(), tg=True, wt=True, wtx=None):
    """A Target run: Target's console (left) and the trainer's terminal (right), one recording."""
    ms, cs = [], {}
    if tg:
        c = Clip("@p-tg", f"{name}_tg", 60, 170, 760)
        ms.append(c.media(a, b, holds=holds))
        cs["tg"] = c
    if wt:
        c = Clip("@p-wt", f"{name}_wt", wtx or (860 if tg else 400), 140, 1000)
        ms.append(c.media(a, b, holds=holds))
        cs["wt"] = c
    return cs, both(*ms)


def run_g(name, a, b, holds=()):
    """A game run: the game (left) and the trainer's console (right), one recording."""
    g = Clip("@p-g", f"{name}_game", 40, 150, 1080)
    c = Clip("@p-k", f"{name}_con", 1150, 150, 730)
    return g, c, both(g.media(a, b, holds=holds), c.media(a, b, holds=holds))


# ------------------------------------------------------------------ the scenes
def scenes():
    out = []
    add = out.append

    # ---------------------------------------------------------------- open
    g, c, m = run_g("g_patch", at("g_patch", "fire", 0) - 1.0, at("g_patch", "hot:END") + 3.0)
    add(S("cold", tag("@p-a", 1150, 90, "trainer.exe: our program", 30) + tag("@p-b", 40, 90, "AssaultCube 1.3.0.2, offline", 30)
          + txt("@p-e", 40, 920, "the HUD: the number after the gun is the magazine", "m", fs=30, color=DIMC),
          """
    land("#@p-b", 0.4); land("#@p-a", 1.0); blurIn("#@p-e", <<magazine>>);
""", media=m, early=False))

    hb, hj, _ = docpieces("wpm", [[("Minimum supported client", None), ("memoryapi.h (include Windows.h)", "header"),
                                    ("onecore.lib", "library"), ("Kernel32.dll", None)]], y=200, bottom=640, cx=440, cw=1060, x=80)
    add(S("hook", txt("@p-t", 80, 50, "you write every line", "h", fs=84) + hb
          + tag("@p-g", 80, 150, "learn.microsoft.com: WriteProcessMemory, Requirements", 28)
          + card("@p-c0", 80, 760, 400, 110, "what to pass", 36, "soft") + card("@p-c1", 520, 760, 420, 110, "what comes back", 36, "soft")
          + card("@p-c2", 980, 760, 400, 110, "which header", 36, "on") + card("@p-c3", 1420, 760, 420, 110, "which library", 36, "on"),
          """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-g", <<microsoft's>>); land("#@p-d0", <<microsoft's>>, 1.02, 0.4);
    land("#@p-c0", <<pass>>); land("#@p-c1", <<back>>); land("#@p-c2", <<header>>); land("#@p-c3", <<library>>);
""" + hj.replace("<<header>>", "<<header+0.2>>").replace("<<library>>", "<<library+0.2>>")))

    add(S("title", txt("@p-s", 192, 250, "GAME HACKING FROM SCRATCH", "m", fs=64)
          + txt("@p-a", 192, 360, "Write It Back", "h", fs=150) + txt("@p-b", 192, 540, '<span class="@p-acc">from your own C++ program</span>', "h", fs=84)
          + tile("@p-e", 192, 760, 460, 130, "EPISODE 10", 60),
          """
    blurIn("#@p-s", 0.3); land("#@p-e", <<episode-0.2>>); wipe("#@p-a", <<episode+0.1>>, 0.6); wipe("#@p-b", <<ten>>, 0.5);
"""))

    jobs = [("find_pid", "find it by name"), ("OpenProcess", "PROCESS_VM_READ"), ("module_base", "where the .exe is"), ("read", "the magazine")]
    body = txt("@p-t", 80, 50, "last time: four jobs", "h", fs=80)
    for i, (f, w) in enumerate(jobs):
        body += card(f"@p-c{i}", 80 + i * 450, 260, 420, 120, f, 40, "soft") + txt(f"@p-l{i}", 80 + i * 450, 400, w, "m", fs=32)
    body += card("@p-x", 80, 620, 860, 130, "it could only read", 52, "on")
    add(S("lasttime", body, """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-c0", <<found>>); blurIn("#@p-l0", <<name>>);
    land("#@p-c1", <<opened>>); blurIn("#@p-l1", <<read#1>>);
    land("#@p-c2", <<sits>>); blurIn("#@p-l2", <<memory>>);
    land("#@p-c3", <<magazine>>); blurIn("#@p-l3", <<chain>>);
    land("#@p-x", <<only>>);
"""))

    add(S("twoways", txt("@p-t", 80, 50, "two ways to keep the ammo", "h", fs=80)
          + card("@p-a", 80, 220, 860, 130, "1. freeze the value", 50, "soft") + txt("@p-al", 80, 380, "episode 5: write the old number<br>back, again and again", "m", fs=40)
          + card("@p-b", 980, 220, 860, 130, "2. change the code", 50, "on") + txt("@p-bl", 980, 380, "episode 7: dec [eax]<br>FF 08 &rarr; 90 90, two NOPs", "m", fs=40)
          + txt("@p-e", 80, 700, 'today: both, <span class="@p-acc">from C++</span>', "h", fs=64),
          """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<froze-0.4>>); blurIn("#@p-al", <<again>>);
    land("#@p-b", <<changed-0.4>>); blurIn("#@p-bl", <<nops-0.4>>);
    wipe("#@p-e", <<today>>, 0.6);
"""))

    t1 = Shot("@p-s", png("t_start"), 80, 300, 800)
    g1 = Shot("@p-g", png("g_start"), 980, 300, 860)
    add(S("targets", txt("@p-t", 80, 50, "two targets", "h", fs=80)
          + tag("@p-g1", 80, 210, "1. Target: our practice program", 34) + t1.html()
          + tag("@p-g2", 980, 210, "2. AssaultCube, offline", 34) + g1.html(),
          """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-g1", <<first-0.2>>); land("#@p-s", <<first>>, 1.03, 0.4);
    land("#@p-g2", <<game-0.4>>); land("#@p-g", <<game>>, 1.03, 0.4);
"""))

    fire_src = [l for l in (LAB / "target.cpp").read_text().splitlines()]
    i0 = next(i for i, l in enumerate(fire_src) if l.startswith("__declspec(noinline) void fire"))
    dis = [ln.split(": ", 1)[1] for ln in (LAB / "fire.disasm.txt").read_text().splitlines() if ln.startswith("  0000")][:7]
    t2 = Shot("@p-s", png("t_start"), 1080, 200, 780)
    add(S("targetprog", txt("@p-t", 80, 40, "Target: two changes", "h", fs=72)
          + note("@p-a", 80, 170, 900, f"1. it redraws itself<br>{d('ten times a second')}", fs=36)
          + term("@p-o", 80, 330, 900, [esc(l) for l in fire_src[i0:i0 + 4]], fs=30, lh=1.4)
          + term("@p-k", 80, 590, 900, [esc(l[:13]) + (hi(esc(l[13:])) if "dec" in l else esc(l[13:])) for l in dis], fs=22, lh=1.35)
          + tag("@p-g", 80, 900, "dumpbin /disasm target.exe (lab/fire.disasm.txt)", 24)
          + t2.html() + tag("@p-g2", 1080, 130, "Target's own screen", 28),
          """
    wipe("#@p-t", 0.3, 0.5); land("#@p-s", 0.3, 1.02, 0.4); land("#@p-g2", 0.6);
    land("#@p-a", <<redraws>>);
    land("#@p-o", <<function>>, 1.02, 0.4);
    land("#@p-k", <<middle>>, 1.02, 0.4); land("#@p-g", <<middle+0.3>>);
"""))
    return out + scenes2()


def scenes2():
    out = []
    add = out.append

    # ---------------------------------------------------------------- the project, the struct, the targets
    v = vstill("@p-v", "vs_project")
    add(S("project", v.html() + note("@p-a", 1240, 640, 600, f"Console App, C++<br>{k('x64')}, {k('Debug')}<br>{d('as in episode 9')}", fs=36),
          """
    land("#@p-a", <<console>>);
"""))

    c, m = vs("keep")
    add(S("keep", note("@p-a", 1240, 560, 600, f"kept: find_pid<br>print_error<br>module_base<br>read", fs=36), """
    land("#@p-a", <<keep>>);
""", media=m, early=False))

    add(reqscene("keptreq1", "the calls we keep: Requirements", [("CreateToolhelp32Snapshot", "ctsnap"), ("Process32FirstW", "p32first"),
                 ("Process32NextW", "p32next"), ("Module32FirstW", "m32first"), ("Module32NextW", "m32next")],
                 marks=[(i, "Header", "header") for i in range(5)] + [(i, "Library", "library") for i in range(5)]))
    add(reqscene("keptreq2", "the calls we keep: Requirements", [("CloseHandle", "closehandle"), ("GetLastError", "gle"), ("FormatMessageW", "fmw")],
                 marks=[(i, "Header", "headers") for i in range(3)] + [(i, "Library", "kernel") for i in range(3)]))
    add(reqscene("keptreq3", "the calls we keep: Requirements", [("OpenProcess", "openprocess"), ("Sleep", "sleep"), ("ReadProcessMemory", "rpm")],
                 appear={1: "sleep", 2: "read"},
                 marks=[(0, "Library", "same"), (1, "Library", "loop"), (2, "Library", "core")]))

    c, m = vs("struct", None, "> uintptr_t pointer;")
    add(S("struct1", note("@p-a", 1240, 600, 600, f"{k('struct')}: named values,<br>one new type", fs=36), """
    land("#@p-a", <<struct#1>>);
""", media=m, early=False))
    c, m = vs("struct", "> uintptr_t pointer;", "> SIZE_T ptr_size;")
    add(S("struct2", note("@p-a", 1240, 600, 600, f"{k('offsets[3]')}: an array,<br>three numbers in a row", fs=36), """
    land("#@p-a", <<array>>);
""", media=m, early=False))
    c, m = vs("struct", "> SIZE_T ptr_size;")
    add(S("struct3", note("@p-a", 1240, 600, 600, f"{k('BYTE')} = unsigned char<br>one byte, 0 to 255<br>{k('};')} {d('a struct ends with ;')}", fs=36), """
    land("#@p-a", <<byte>>);
""", media=m, early=False))

    c, m = vs("consts", None, "> const Target TARGET")
    add(S("consts", note("@p-a", 1240, 640, 600, f"{k('const')}: never changes,<br>the compiler refuses", fs=36), """
    land("#@p-a", <<const#1>>);
""", media=m, early=False))
    c, m = vs("consts", "> const Target TARGET", "> const Target GAME")
    t3 = Shot("@p-s", png("t_start"), 1240, 560, 620)
    add(S("tvals", t3.html() + tag("@p-g", 1240, 490, "Target's own screen", 28)
          + note("@p-a", 1240, 330, 600, f"{k('{ 0x14 }')}: the other<br>two offsets are 0", fs=32), """
    land("#@p-a", <<room>>);
    land("#@p-s", <<screen-0.8>>, 1.02, 0.4); land("#@p-g", <<screen-0.6>>);
""", media=m, early=False))
    c, m = vs("consts", "> const Target GAME")
    add(S("gvals", note("@p-a", 1240, 640, 600, f"[[[{k('ac_client.exe+17E0A8')}]<br>+364]+14]+0<br>{d('episode 6')}", fs=34), """
    land("#@p-a", <<chain>>);
""", media=m, early=False))

    # ---------------------------------------------------------------- walk
    c, m = vs("walk", None, "> {")
    add(S("walk1", note("@p-a", 1240, 640, 600, f"{k('uintptr_t')}: an unsigned<br>number as big as<br>an address", fs=34), """
    land("#@p-a", <<number>>);
""", media=m, early=False))
    c, m = vs("walk", "> {", "> uintptr_t p = 0;")
    add(S("walk2", note("@p-a", 1240, 600, 600, f"{k('t.pointer')}: one field of t<br>{k('for')} (start; while; after)<br>{k('i++')}: one more", fs=34), """
    land("#@p-a", <<dot>>);
""", media=m, early=False))
    c, m = vs("walk", "> uintptr_t p = 0;", "> address = p + t.offsets[i];")
    add(S("walk3", note("@p-a", 1240, 640, 600, f"p: 8 bytes, {d('for example')}<br>{k('C8 58 93 00')} 00 00 00 00<br>{d('read 4: the low half')}", fs=34), """
    land("#@p-a", <<four>>);
""", media=m, early=False))
    c, m = vs("walk", "> address = p + t.offsets[i];")
    add(S("walk4", note("@p-a", 1240, 640, 600, f"{k('t.offsets[i]')}<br>element i, from 0", fs=34), """
    land("#@p-a", <<bracket>>);
""", media=m, early=False))

    c, m = vs("pick")
    add(S("main1", note("@p-a", 1240, 640, 600, f"t = GAME;<br>{d('copies every field')}", fs=36), """
    land("#@p-a", <<copied>>);
""", media=m, early=False))
    # the whole take, to Sleep and the closing brace: typing at 1.8x from raw 1.0 (the first second is idle), paused for
    # 8.9 s once the && line is typed (raw 19.1, before the next line), so that line is on screen while && and its
    # short-circuit are explained, and the print, last_at/last_ammo and Sleep lines are typed when they are named.
    # (41.1 s raw / 1.8 + 8.9 s = 31.7 s; the finished block then holds to the end of the 34.2 s scene.)
    c, m = vs("loop", 1.0, None, holds=((19.1, 8.9),), speed=1.8)
    add(S("loop1", note("@p-a", 1240, 760, 600, f"{k('for (;;)')}: forever", fs=36)
          + note("@p-b", 1240, 440, 600, f"{k('&&')}: both must be true<br>at is 0: {d('the read is')}<br>{d('never even tried')}", fs=34), """
    land("#@p-a", <<every>>);
    land("#@p-b", <<both>>);
""", media=m, early=False))

    c, m = vs("args")
    add(S("args", "", "", media=m, early=False))
    cs, m = run_t("t_first", at("t_first", "f5") + 1.0, at("t_first", "f5") + 12.0)
    add(S("runt", "", "", media=m, early=False))
    g, c, m = run_g("g_fresh", at("g_fresh", "type:") - 0.5, at("g_fresh", "gk:1", done=True) + 3.0)
    add(S("rung", "", "", media=m, early=False))

    # ---------------------------------------------------------------- WriteProcessMemory
    c = Clip("@p-v", "search", 80, 120, 1760)
    add(S("wpm_find", tag("@p-g", 80, 50, "learn.microsoft.com", 30), """
    land("#@p-g", 0.3);
""", media=c.media(0.0, 10.2, maxspeed=1.3), early=False))
    W = "WriteProcessMemory (memoryapi.h)"
    add(docscene("wpm_syntax", "wpm", W, [[("BOOL WriteProcessMemory(", "bool"), ("[in]  HANDLE  hProcess,", "in#2"), ("[in]  LPVOID  lpBaseAddress,", None), ("[in]  LPCVOID lpBuffer,", None), ("[in]  SIZE_T  nSize,", None), ("[out] SIZE_T  *lpNumberOfBytesWritten", "out#2")]], cx=440, cw=720, y=170, single=True))
    add(docscene("wpm_params", "wpm", W, [[("BOOL WriteProcessMemory(", None), ("[in]  HANDLE  hProcess,", "handle"), ("[in]  LPVOID  lpBaseAddress,", "base"), ("[in]  LPCVOID lpBuffer,", "buffer"), ("[in]  SIZE_T  nSize,", "size"), ("[out] SIZE_T  *lpNumberOfBytesWritten", "written")],
                 [("If lpNumberOfBytesWritten is NULL, the parameter is ignored.", "ignored")]], cx=440, cw=1000, y=150, later={1: "null"},
                 single=True))
    r = doc("rpm", "BOOL ReadProcessMemory(", 230, x=80, y=230, w=860, cx=440, cw=520, id="@p-r")
    w2 = doc("wpm", "BOOL WriteProcessMemory(", 230, x=980, y=230, w=860, cx=440, cw=520, id="@p-w")
    m1, s1 = dmark(r, "@p-m1", "rpm", "[in]  LPCVOID lpBaseAddress,")
    m2, s2 = dmark(w2, "@p-m2", "wpm", "[in]  LPVOID  lpBaseAddress,")
    m3, s3 = dmark(w2, "@p-m3", "wpm", "[in]  LPCVOID lpBuffer,")
    add(S("wpm_types", txt("@p-t", 80, 40, "read and write: which side is const", "h", fs=56)
          + tag("@p-g1", 80, 150, "ReadProcessMemory", 30) + r.html() + tag("@p-g2", 980, 150, "WriteProcessMemory", 30) + w2.html()
          + m1 + m2 + m3
          + note("@p-a", 80, 870, 1760, f"LP = pointer &nbsp; {k('C')} = const: only read &nbsp; VOID = any type", fs=38),
          """
    wipe("#@p-t", 0.3, 0.4); land("#@p-r", 0.3, 1.02, 0.4); land("#@p-g1", 0.5);
    land("#@p-m1", <<there>>, 1.05); land("#@p-a", <<const#1>>);
    land("#@p-w", <<here#1>>, 1.02, 0.4); land("#@p-g2", <<here#1>>); land("#@p-m2", <<here#1+0.8>>, 1.05); land("#@p-m3", <<buffer>>, 1.05);
"""))
    add(docscene("wpm_handle", "wpm", W, [[("A handle to the process memory to be modified.", None),
                 ("The handle must have PROCESS_VM_WRITE and PROCESS_VM_OPERATION access to the process.", "must")]]))
    add(docscene("wpm_ret", "wpm", W, [[("If the function succeeds, the return value is nonzero.", "nonzero"),
                 ("If the function fails, the return value is 0 (zero). To get extended error information, call GetLastError.", "zero#1"),
                 ("The function fails if the requested write operation crosses into an area of the process that is inaccessible.", None)]]))
    add(docscene("wpm_req", "wpm", W, [[("Minimum supported client", None), ("memoryapi.h (include Windows.h)", "header"),
                 ("onecore.lib", "library"), ("Kernel32.dll", "kernel")]]))

    c, m = vs("trywrite")
    add(S("trywrite", note("@p-a", 1240, 700, 600, f"a test: {k('99')}", fs=36), """
    land("#@p-a", <<ninety-nine>>);
""", media=m, early=False))
    v = vstill("@p-v", "vs_trywrite_end")
    add(S("cast", v.html() + note("@p-a", 1120, 150, 720, f"{k('(LPVOID)test')}: a cast,<br>the number used as a pointer<br>{k('&full')}: where full is", fs=34), """
    land("#@p-a", <<cast>>);
"""))
    cs, m = run_t("t_denied", at("t_denied", "f5") + 1.0, at("t_denied", "f5") + 11.0, tg=False)
    add(S("denied", "", "", media=m, early=False))
    add(docscene("rights", "rights", "Process Security and Access Rights", [[
        ("PROCESS_VM_OPERATION (0x0008)", "operation#1"),
        ("Required to perform an operation on the address space of a process (see VirtualProtectEx and WriteProcessMemory).", "required#2"),
        ("PROCESS_VM_WRITE (0x0020)", "write#1"), ("Required to write to memory in a process using WriteProcessMemory.", "required#1")]]))
    c, m1 = vs("onlywrite")
    cs, m2 = run_t("t_onlywrite", at("t_onlywrite", "f5") + 1.0, at("t_onlywrite", "f5") + 7.0, tg=False, wtx=900)
    add(S("onlywrite", "", "", media=m1, early=False))
    c, m = vs("bothrights")
    add(S("bitor", note("@p-a", 1300, 400, 540, f"VM_READ &nbsp; &nbsp; 0x{k('1')}0<br>VM_WRITE &nbsp; &nbsp;0x{k('2')}0<br>VM_OPERATION 0x0{k('8')}<br>"
                                                   f"| &rarr; &nbsp; &nbsp; &nbsp; &nbsp;0x38<br>{k('%lX')}: {d('a DWORD, in hex')}", fs=34), """
    land("#@p-a", <<bit#1>>);
""", media=m, early=False))
    cs, m = run_t("t_both", at("t_both", "f5") + 1.0, at("t_both", "f5") + 12.0)
    add(S("bothrights", "", "", media=m, early=False))

    # ---------------------------------------------------------------- the hotkey
    c, m = vs("pressed", 1.2, "> // true once per press", holds=((2.45, 1.0), (2.77, 1.2)))
    add(S("freezeidea", "", "", media=m, early=False))
    add(S("focus", txt("@p-t", 80, 50, "the game has the focus", "h", fs=80)
          + card("@p-a", 80, 260, 820, 130, "keys go to the game", 46, "soft") + card("@p-b", 980, 260, 820, 130, "our console sees nothing", 40, "soft")
          + card("@p-c", 80, 520, 1720, 150, "GetAsyncKeyState: is this key down now?", 52, "on"),
          """
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", <<focus#1>>); land("#@p-b", <<never>>); land("#@p-c", <<get>>);
"""))
    G = "GetAsyncKeyState (winuser.h)"
    add(docscene("gaks_syntax", "gaks", G, [[("SHORT GetAsyncKeyState(", "short"), ("[in] int vKey", "int")],
                 [("Virtual Key Codes", "links")]], cx=440, cw=760, y=160, single=True))
    vb, vj, _ = docpieces("vk", [[("VK_F7", "seven"), ("0x76", "seventy-six"), ("VK_F8", "eight"), ("0x77", "seventy-seven")],
                                 [("VK_END", "End"), ("0x23", "twenty-three")]], cx=440, cw=760, y=160)
    add(S("vk", txt("@p-t", 80, 36, "Virtual-Key Codes (winuser.h)", "h", fs=56) + vb, """
    wipe("#@p-t", 0.3, 0.4); land("#@p-d1", <<End-0.2>>, 1.02, 0.4);
""" + vj))
    add(docscene("gaks_ret", "gaks", G, [[("The most significant bit of the return value is set if the specified key is currently down.", "most")]],
                 bottom=700, cx=439, cw=921,         # the sentence only (449 + 907 on the page), not the next one
                 extra=note("@p-a", 80, 760, 1760, f"16 bits: {k('1')}000 0000 0000 0000 = 0x{k('8')}000", fs=44),
                 extra_js='    land("#@p-a", <<top>>);\n'))
    add(docscene("gaks_lsb", "gaks", G, [[("For backward compatibility,", None), ("but the value is unreliable", "unreliable")],
                 [("y:2575-2821", None), ("should not be relied upon", "relied")]], later={1: "remarks"}))   # the whole LSB remark
    add(docscene("gaks_req", "gaks", G, [[("Minimum supported client", None), ("winuser.h (include Windows.h)", "header"), ("User32.lib", "library"),
                 ("User32.dll", None)]]))

    c, m = vs("pressed", "> // true once per press", "> static bool was_down[256] = {};")
    add(S("pressed1", note("@p-a", 1240, 640, 600, f"{k('bool')}: true or false<br>{d('C++ itself')}<br>BOOL: {d('Windows, an int')}", fs=34), """
    land("#@p-a", <<bool>>);
""", media=m, early=False))
    c, m = vs("pressed", "> static bool was_down[256] = {};", "> bool down =")
    add(S("pressed2", note("@p-a", 1240, 640, 600, f"{k('static')}: made once,<br>kept between calls", fs=34), """
    land("#@p-a", <<static>>);
""", media=m, early=False))
    c, m = vs("pressed", "> bool down =", "> bool hit =")
    add(S("pressed3", note("@p-a", 1240, 640, 600, f"x {k('&')} 0x8000<br>keeps only the top bit<br>{d('&x: address of x')}", fs=34), """
    land("#@p-a", <<single>>);
""", media=m, early=False))
    c, m = vs("pressed", "> bool hit =")
    add(S("pressed4", note("@p-a", 1240, 640, 600, f"{k('&&')}: both true<br>{d('as in the loop')}<br>{k('!')}: not", fs=36), """
    land("#@p-a", <<double>>);
""", media=m, early=False))
    c, m = vs("freezecode")
    add(S("freezecode", "", "", media=m, early=False))

    # ---------------------------------------------------------------- the library
    c, m = vs("build")
    add(S("built", "", "", media=m, early=False))
    # the Property Pages and the Additional Dependencies dialog, zoomed (raw pixels of vs_props: 1920 x 986).
    # Raw 12.5-27.2 s is the automation waiting on the open <Edit...> list: nothing moves there, so it is cut out.
    r0 = at("vs_props", "props_edit_deps") + 1.8                 # the list is open
    r1 = at("vs_props", "props_edit_deps", done=True) + 1.0      # the Additional Dependencies dialog is up
    r2 = at("vs_props", 'props_button("Macros', done=True)       # Macros>> pressed
    pa = Clip("@p-v", "vs_props", 328, 120, 1263, crop=(450, 160, 1080, 770))
    add(S("props", pa.mark("@p-m1", 1025, 272, 380, 20) + pa.mark("@p-m2", 1055, 739, 190, 20), """
    land("#@p-m1", <<Additional>>); land("#@p-m2", <<Inherited>>);
""", media=pa.media_ranges([(at("vs_props", "props_open") - 0.3, r0), (r1, r2 - 0.3)], speed=1.5), early=False))
    pb = Clip("@p-v", "vs_props", 78, 150, 1764, crop=(790, 445, 980, 485))
    p2a = r2 - 0.3
    p2f = round((at("vs_props", "deps_search", done=True) + 0.45 - p2a) / 1.8 + 0.1, 2)   # the list is filtered (checked on frames)
    add(S("props2", pb.mark("@p-m1", 812, 778, 190, 20) + pb.mark("@p-m2", 1470, 562, 285, 20), f"""
    land("#@p-m1", 0.3); land("#@p-m2", Math.max(<<kernel>>, {p2f}));
""", media=pb.media_ranges([(p2a, at("vs_props", 'props_button("Cancel", "Additional', done=False) - 0.2)], speed=1.8),
          early=False))
    LIBS = (LAB / "corelibs.out.txt").read_text().strip().split(";")      # msbuild -getProperty: real output
    add(S("corelibs", txt("@p-t", 80, 40, "what a new project links", "h", fs=64)
          + tag("@p-g", 80, 150, "msbuild trainer.vcxproj -getProperty:CoreLibraryDependencies   (lab/corelibs.out.txt)", 28)
          + term("@p-o", 80, 220, 760, [hi(esc(l)) if l in ("kernel32.lib", "user32.lib") else esc(l) for l in LIBS[:6]], fs=40, lh=1.5)
          + term("@p-p", 900, 220, 760, [esc(l) for l in LIBS[6:]], fs=40, lh=1.5)
          + card("@p-c", 80, 820, 900, 110, f"{len(LIBS)} libraries, by default", 50, "on"),
          """
    wipe("#@p-t", 0.3, 0.4); land("#@p-g", 0.5); land("#@p-o", 0.6, 1.02, 0.4); land("#@p-p", 0.8, 1.02, 0.4);
    land("#@p-c", <<twelve>>);
"""))
    k1 = Clip("@p-k", "dev_lnk_dev", 80, 140, 1760)
    add(S("clbuild", "", "", media=k1.media(0.0, at("dev_lnk", "type:", done=True) + 2.0), early=False))
    v = vstill("@p-v", "dev_lnk_end", x=80, y=140, w=1760)
    add(S("lnk", v.html(), ""))
    k3 = Clip("@p-k", "dev_lib_dev", 80, 140, 1760)
    add(S("cllib", "", "", media=k3.media(0.0, 999.0), early=False))
    c, m = vs("pragma")
    add(S("pragma", "", "", media=m, early=False))
    k2 = Clip("@p-k", "dev_ok_dev", 80, 140, 1760)
    add(S("clok", "", "", media=k2.media(0.0, 999.0), early=False))

    # ---------------------------------------------------------------- freeze
    cs, m = run_t("t_freeze", at("t_freeze", "tk:r") - 1.0, at("t_freeze", "hot:F7") + 10.0)
    add(S("tfreeze", "", "", media=m, early=False))
    g, c, m = run_g("g_freeze", at("g_freeze", "hot:F7") - 1.0, at("g_freeze", "hot:F7", 1) + 4.0)
    add(S("gfreeze", "", "", media=m, early=False))
    add(S("weakness", txt("@p-t", 80, 50, "the weakness of a freeze", "h", fs=80)
          + card("@p-a", 80, 260, 540, 130, "game: 20 &rarr; 19", 46, "soft") + card("@p-b", 680, 260, 540, 130, "&le; 0.1 s: wrong", 46, "on")
          + card("@p-c", 1280, 260, 540, 130, "trainer: 20", 46, "soft")
          + txt("@p-e", 80, 600, 'better: stop the game <span class="@p-acc">taking it</span>', "h", fs=64),
          """
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", <<takes>>); land("#@p-c", <<back>>); land("#@p-b", <<between>>); wipe("#@p-e", <<better>>, 0.6);
"""))
    add(S("thecode", txt("@p-t", 80, 50, "the instruction that takes a round", "h", fs=70)
          + term("@p-o", 80, 220, 1760, ["ac_client.exe+C73EC   8B 46 14    mov eax,[esi+14]",
                                         hi("ac_client.exe+C73EF   FF 08       dec [eax]")], fs=44, lh=1.6)
          + tag("@p-g1", 80, 470, "episode 3", 30)
          + card("@p-a", 80, 600, 820, 130, "FF 08", 70, "soft") + txt("@p-r", 940, 610, "&rarr;", "h", fs=96)
          + card("@p-b", 1100, 600, 740, 130, "90 90", 70, "on") + tag("@p-g2", 1100, 760, "episode 7: two NOPs", 30),
          """
    wipe("#@p-t", 0.3, 0.5); land("#@p-o", 0.3, 1.02, 0.4); land("#@p-g1", <<three>>);
    land("#@p-a", <<bytes>>); blurIn("#@p-r", <<seven>>); land("#@p-b", <<nops>>); land("#@p-g2", <<nops+0.3>>);
"""))
    c, m = vs("nops", None, "> uintptr_t code = base + t.code;")
    add(S("nops", note("@p-a", 1240, 640, 600, f"{k('const BYTE NOPS[2]')}<br>two bytes, never changed", fs=32), """
    land("#@p-a", <<array>>);
""", media=m, early=False))
    c, m = vs("nops", "> uintptr_t code = base + t.code;")
    add(S("check", note("@p-a", 1240, 600, 600, f"{k('now')}: no &amp;<br>{d('the array is its address')}<br>{k('%02X')}: two hex digits", fs=32), """
    land("#@p-a", <<ampersand>>);
""", media=m, early=False))
    c, m = vs("tryplain")
    add(S("tryplain", "", "", media=m, early=False))
    cs, m = run_t("t_plain", at("t_plain", "hot:F8") - 2.0, at("t_plain", "hot:F8") + 5.0)
    add(S("plainrun", "", "", media=m, early=False))
    hb, hj, _ = docpieces("wpm", [[("Before data transfer occurs, the system verifies", "checks")]], y=420, bottom=760)
    add(S("honest", txt("@p-t", 80, 40, "it should have failed", "h", fs=72)
          + card("@p-a", 80, 200, 860, 120, ".text: execute, read", 44, "soft") + tag("@p-g", 80, 340, "episode 4", 28)
          + hb + card("@p-b", 80, 830, 1760, 120, "the page does not say why it worked", 44, "on"),
          """
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", <<four>>); land("#@p-g", <<four+0.3>>);
    land("#@p-d0", <<page#1>>, 1.02, 0.4); land("#@p-b", <<why>>);
""" + hj))

    # ---------------------------------------------------------------- VirtualProtectEx, FlushInstructionCache
    V = "VirtualProtectEx (memoryapi.h)"
    add(docscene("vpe_find", "vpe", V, [[("VirtualProtectEx function (memoryapi.h)", None),
                 ("Changes the protection on a region of committed pages in the virtual address space of a specified process.", "changes")]]))
    add(docscene("vpe_syntax", "vpe", V, [[("BOOL VirtualProtectEx(", "bool"), ("[in]  HANDLE hProcess,", "handle"), ("[in]  LPVOID lpAddress,", "address"),
                 ("[in]  SIZE_T dwSize,", "size"), ("[in]  DWORD  flNewProtect,", None), ("[out] PDWORD lpflOldProtect", None)],
                 [("The handle must have the PROCESS_VM_OPERATION access right.", "operation"),
                  ("For more information, see Process Security and Access Rights.", None)],
                 [("y:1829-1989", None),        # the whole dwSize paragraph
                  ("a 2-byte range straddling a page boundary causes the protection attributes of both pages to be changed", "boundary")]],
                 later={1: "must", 2: "changes"}, single=True))
    add(docscene("vpe_new", "vpe", V, [[("[in]  DWORD  flNewProtect,", "new"), ("[out] PDWORD lpflOldProtect", "old")],
                 [("memory protection constants", "constants")],
                 [("y:2327-2439", None),        # the whole lpflOldProtect paragraph, from "A pointer to a variable"
                  ("If this parameter is NULL or does not point to a valid variable, the function fails.", "null")]], later={2: "receives"}, pad=4,   # pad 4: the dwSize row above ends 6 px over flNewProtect
                 single=True))
    add(docscene("memprot", "memprot", "Memory Protection Constants (WinNT.h)", [[("PAGE_EXECUTE_READ", "read#1"), ("0x20", "twenty"),
                 ("An attempt to write to the committed region results in an access violation.##2", "violation"),
                 ("PAGE_EXECUTE_READWRITE", "write#2"), ("0x40", "forty#1"),
                 ("Enables execute, read-only, or read/write access to the committed region of pages.", "three")]]))
    add(docscene("vpe_remark", "vpe", V, [[("If the function succeeds, the return value is nonzero.", "nonzero"),
                 ("If the function fails, the return value is zero. To get extended error information, call GetLastError.", "zero")],
                 [("y:3255-3409", None), ("FlushInstructionCache once the code has been set in place", "flush")],   # the whole paragraph
                 [("Minimum supported client", None), ("memoryapi.h (include Windows.h, Memoryapi.h)", "same"), ("onecore.lib", None)]],
                 later={1: "remarks", 2: "requirements"}))
    add(docscene("fic", "fic", "FlushInstructionCache (processthreadsapi.h)", [[("BOOL FlushInstructionCache(", None), ("[in] HANDLE  hProcess,", "handle"),
                 ("[in] LPCVOID lpBaseAddress,", "address"), ("[in] SIZE_T  dwSize", "size")],
                 [("If the function succeeds, the return value is nonzero.", "nonzero")],
                 [("Applications should call", None), ("The CPU cannot detect the change, and may execute the old code it cached.", "cpu")],
                 [("processthreadsapi.h (include Windows.h)", "header"), ("Kernel32.lib", "library")]], later={1: "nonzero", 2: "remarks", 3: "header"},
                 single=True))

    c, m = vs("writecode", None, "> DWORD old = 0;")
    add(S("wc1", note("@p-a", 1240, 640, 600, f"an array argument<br>arrives as a pointer:<br>{k('const BYTE*')}", fs=34), """
    land("#@p-a", <<array>>);
""", media=m, early=False))
    c, m = vs("writecode", "> DWORD old = 0;", "> bool ok =")
    add(S("wc2", note("@p-a", 1240, 640, 600, f"{k('&old')}: Windows<br>writes into old<br>{d('an out parameter')}", fs=34), """
    land("#@p-a", <<out>>);
""", media=m, early=False))
    c, m = vs("writecode", "> bool ok =", "> BYTE now[2] = {};")
    add(S("wc3", "", "", media=m, early=False))
    c, m = vs("writecode", "> BYTE now[2] = {};")
    add(S("wc4", "", "", media=m, early=False))
    c, m = vs("f8")
    add(S("f8", note("@p-a", 1240, 640, 600, f"{k('patched = !write_code(...)')}<br>{d('worked: false again')}", fs=28), """
    land("#@p-a", <<exclamation>>);
""", media=m, early=False))
    cs, m = run_t("t_patch", at("t_patch", "hot:F8") - 1.5, at("t_patch", "hot:F8") + 10.0)
    add(S("tpatch", "", "", media=m, early=False))
    g, c, m = run_g("g_patch", at("g_patch", "hot:F8") - 1.0, at("g_patch", "hot:F8") + 11.0)
    add(S("gpatch", "", "", media=m, early=False))
    add(S("compare", txt("@p-t", 80, 50, "freeze or patch?", "h", fs=80)
          + note("@p-a", 80, 200, 840, f"{k('freeze')}<br>+ the code is untouched<br>&minus; wrong for moments<br>&minus; a loop, all game long", fs=38)
          + note("@p-b", 980, 200, 840, f"{k('patch')}<br>+ written once<br>&minus; code is shared:<br>{d('the bots fire through it too')}", fs=38)
          + tag("@p-g", 980, 560, "episode 7: one bot fired 4 rounds,<br>its magazine stayed at 20", 30),
          """
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", <<freeze#2>>); land("#@p-b", <<patch#2>>); land("#@p-g", <<bot>>);
"""))
    c, m = vs("endkey")
    add(S("endkey", "", "", media=m, early=False))
    g, c, m = run_g("g_patch", at("g_patch", "hot:END") - 1.0, at("g_patch", "hot:END") + 8.0,
                    holds=((round(at("g_patch", "fire", 1) - 0.15, 2), 2.8),))
    add(S("gend", "", "", media=m, early=False))

    # ---------------------------------------------------------------- the game closes first
    add(S("closeq", txt("@p-t", 80, 50, "the game closes first", "h", fs=80)
          + card("@p-a", 80, 260, 1760, 130, "read fails &rarr; try again, ten times a second", 44, "soft")
          + card("@p-b", 80, 480, 1760, 150, "has the process ended? GetExitCodeProcess", 50, "on"),
          """
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", <<fails>>); land("#@p-b", <<ask>>);
"""))
    E = "GetExitCodeProcess (processthreadsapi.h)"
    add(docscene("gecp_page", "gecp", E, [[("BOOL GetExitCodeProcess(", None), ("[in]  HANDLE  hProcess,", "handle"), ("[out] LPDWORD lpExitCode", "out")],
                 [("If the function succeeds, the return value is nonzero.", "nonzero")],
                 [("PROCESS_QUERY_INFORMATION or PROCESS_QUERY_LIMITED_INFORMATION", "must")],
                 [("This function returns immediately.", None), ("the status returned is STILL_ACTIVE", "still")]],
                 later={1: "nonzero", 2: "must", 3: "remarks"}, single=True))
    add(docscene("gecp_imp", "gecp", E, [[("y:2306-2667", None),     # the Important box: its heading and its whole paragraph
                  ("should not use STILL_ACTIVE (259) as an error code", "important")],
                 [("Minimum supported client", None), ("processthreadsapi.h (include Windows.h on", "threads"), ("Kernel32.lib", "kernel")]],
                 later={1: "requirements"}))
    c, m = vs("gecp")
    add(S("gecp_code", "", "", media=m, early=False))
    cs, m1 = run_t("t_closed", at("t_closed", "tk:q") - 3.0, at("t_closed", "tk:q") + 3.0, tg=False)
    add(S("gecp_note", "", "", media=m1, early=False))
    add(docscene("rights2", "rights", "Process Security and Access Rights", [[
        ("PROCESS_QUERY_LIMITED_INFORMATION (0x1000)", "limited"),
        ("Required to retrieve certain information about a process (see GetExitCodeProcess, GetPriorityClass, IsProcessInJob, QueryFullProcessImageName).", "required")]], pad=6))
    c, m2 = vs("gecpright")
    add(S("gecp_right", "", "", media=m2, early=False))
    ga, gb = at("g_closed", "hot:F8") - 1.0, at("g_closed", "gcmd") + 6.0
    gq = at("g_closed", "gcmd", done=True) - 0.55          # the last frame with the game window (it closes at +0.1 s)
    g, c, _ = run_g("g_closed", ga, gb)
    add(S("gclosed", "", f"""
    tl.to("#@p-g", {{ opacity: 0, duration: 0.4, ease: "power2.in" }}, {round(gq - ga, 2)});
""", media=both(g.media(ga, gq), c.media(ga, gb)), early=False))

    # ---------------------------------------------------------------- recap, practice, next
    steps = [("search", "its page on learn.microsoft.com"), ("parameters", "every one, [in] and [out]"), ("return value", "what failure looks like"),
             ("access rights", "the ones the page names"), ("Requirements", "the header and the library"), ("GetLastError", "when a call fails")]
    body = txt("@p-t", 80, 40, "any Windows function, yourself", "h", fs=70)
    js = '    wipe("#@p-t", 0.3, 0.5);\n'
    words = ["search", "parameter", "return", "rights", "header", "fails"]
    for i, ((a_, b_), w) in enumerate(zip(steps, words)):
        body += card(f"@p-c{i}", 80, 170 + i * 135, 520, 110, a_, 40, "on" if i == 4 else "soft") + txt(f"@p-l{i}", 650, 195 + i * 135, b_, "m", fs=40)
        js += f'    land("#@p-c{i}", <<{w}>>); blurIn("#@p-l{i}", <<{w}+0.3>>);\n'
    add(S("recap", body, js))
    add(S("practice1", txt("@p-t", 80, 50, "practice", "h", fs=96)
          + card("@p-a", 80, 230, 860, 130, "1. empty project + the docs", 44, "on")
          + txt("@p-b", 80, 400, "write the trainer again,<br>without my file", "m", fs=44)
          + txt("@p-c", 80, 560, "check on Target: F7, F8, End", "m", fs=44, color=DIMC),
          """
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", <<one>>); blurIn("#@p-b", <<write>>); blurIn("#@p-c", <<check>>);
"""))
    add(S("practice2", txt("@p-t", 80, 50, "practice", "h", fs=96)
          + card("@p-a", 80, 230, 860, 130, "2. F7 makes a sound: Beep", 44, "on")
          + txt("@p-b", 80, 400, "high tone: on &nbsp; low tone: off", "m", fs=44)
          + txt("@p-c", 80, 520, "find its page yourself:<br>header, library, DLL", "m", fs=44)
          + tag("@p-g", 80, 720, "answer: lab/solutions/trainer_beep.cpp", 30),
          """
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", <<two>>); blurIn("#@p-b", <<high>>); blurIn("#@p-c", <<never>>); land("#@p-g", <<answer>>);
"""))
    add(S("practice3", txt("@p-t", 80, 50, "practice", "h", fs=96)
          + card("@p-a", 80, 230, 860, 130, "3. F6: the reserve", 44, "on")
          + txt("@p-b", 80, 400, "freeze player+11C", "m", fs=44) + txt("@p-c", 80, 500, "reload: the reserve must stay", "m", fs=44, color=DIMC)
          + tag("@p-g", 80, 640, "answer: lab/solutions/trainer_reserve.cpp", 30),
          """
    wipe("#@p-t", 0.3, 0.5); land("#@p-a", <<three>>); blurIn("#@p-b", <<reserve>>); blurIn("#@p-c", <<reload>>); land("#@p-g", <<three+1.5>>);
"""))
    add(S("next", txt("@p-s", 192, 130, "WHAT COMES NEXT", "m", fs=64)
          + txt("@p-a", 192, 230, "Find Code by Its Bytes", "h", fs=104) + txt("@p-b", 192, 350, '<span class="@p-acc">From Your Own Program</span>', "h", fs=96)
          + card("@p-x", 192, 520, 760, 120, "+C73EF can move", 50, "soft") + card("@p-y", 992, 520, 760, 120, "FF 08 ... by its bytes", 42, "on")
          + txt("@p-q", 192, 740, "Freeze or patch: which would you use", "m", fs=46)
          + txt("@p-q2", 192, 810, "for the health, and why?", "m", fs=46)
          + txt("@p-q3", 192, 880, '<span class="@p-acc">Tell me in the comments.</span>', "m", fs=46),
          """
    blurIn("#@p-s", 0.3); land("#@p-x", <<knows>>);
    wipe("#@p-a", <<finds-0.3>>, 0.6); wipe("#@p-b", <<own-0.3>>, 0.5); land("#@p-y", <<bytes>>);
    blurIn("#@p-q", <<freeze-0.2>>); blurIn("#@p-q2", <<health>>); blurIn("#@p-q3", <<tell-0.2>>);
"""))
    return out


if __name__ == "__main__":
    build(__file__, scenes(), "Game Hacking from Scratch 10: Write It Back")
