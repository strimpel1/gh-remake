"""Game Hacking from Scratch, episode 9 (code-along remake, 2026-12-14): read a game's memory from your own C++ program.

Everything on screen is real and comes from one capture session on this PC (lab/ep09_vs.py in the repo's lab folder):
Visual Studio Community 2026 in its own settings hive (devenv /RootSuffix GhRec), Target and the reader typed line by
line into C:\\gh\\target and C:\\gh\\reader, built x64/Debug and run with Ctrl+F5; AssaultCube 1.3.0.2 offline; the
learn.microsoft.com pages in a clean browser window (docs stills, with the box of every highlighted phrase measured in
the page itself). The raw recordings are in lab/shots/ep09v2. prep() cuts them, masks the account picture and the
settings-hive badge at the top right of Visual Studio, and fits each one to its narration (narration.py): typing is
sped up when it runs longer than the voice, and a run is held (never slowed) so each output lands on its word.
The first version of this episode is git tag arc3-v1.   Run: python build.py
"""
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "tools"))
import azure_tts  # noqa: E402
from kit import LAST_TAIL, LEAD, TAIL, Scene, Shot, build, card, tag, term, tile, txt  # noqa: E402
from narration import N  # noqa: E402

A = HERE / "assets"
RAW = HERE.parents[1] / "lab" / "shots" / "ep09v2"
V2 = A / "v2"
CLIPS, DOCS = V2 / "clips", V2 / "docs"
CLIPS.mkdir(parents=True, exist_ok=True)
DOCS.mkdir(parents=True, exist_ok=True)
LEADF = 1.45          # step times in name.steps.txt start 1.45 s into the raw file (measured on trun: the H key)
ACC = "#E8490F"

SAY = dict(N)
_VO = azure_tts.voice_lines(HERE, [s for _, s in N])
DUR = {sid: round(LEAD + v["duration"] + (LAST_TAIL if i == len(N) - 1 else TAIL), 1) for i, ((sid, _), v) in enumerate(zip(N, _VO))}
WORDS = {sid: [(re.sub(r"[^a-z0-9'-]", "", w.lower()), t) for w, t in v["words"]] for (sid, _), v in zip(N, _VO)}


def at(sid, spec):
    """The scene time of a word (same rules as kit's <<word>> tokens): 'word', 'word#2', 'word+0.3'."""
    m = re.match(r"^(.+?)(?:#(\d+))?([+-]\d+(?:\.\d+)?)?$", spec)
    word, k, off = m.group(1), int(m.group(2) or 1) - 1, float(m.group(3) or 0)
    w = re.sub(r"[^a-z0-9'-]", "", word.lower())
    hits = [t for x, t in WORDS[sid] if x == w] or [t for x, t in WORDS[sid] if x.startswith(w)]
    if len(hits) <= k:
        sys.exit(f'scene "{sid}": word "{word}" #{k + 1} not in narration: {" ".join(x for x, _ in WORDS[sid])}')
    return round(LEAD + hits[k] + off, 2)


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


# ------------------------------------------------------------------ recordings
def steps(raw):
    return {w.strip(): float(t) for t, w in (ln.split(None, 1) for ln in (RAW / f"{raw}.steps.txt").read_text().splitlines())}


# job 3 was recorded after the dumpbin run of job 4: its terminal pane still shows that output, so it is blanked there
NOTERM = "drawbox=x=4:y=775:w=1530:h=112:color=0x272727:t=fill"
MASK = ("drawbox=x=1622:y=2:w=46:h=38:color=0x1B1B1B:t=fill,"      # the account picture
        "drawbox=x=1760:y=40:w=76:h=38:color=0x1B1B1B:t=fill")       # the GHREC settings-hive badge


def prep(name, pieces, sid, anchors=(), mask=True):
    """pieces: [(raw, a, b)] in step time (b=None: to the end mark), joined. anchors: [(content time, scene time)]:
    between anchors the recording is held on a frame (never slowed) or sped up, so each event lands on its word; after
    the last anchor it is sped up only if it would run past the scene. The clip is exactly as long as the scene."""
    dur = DUR[sid]
    key = json.dumps([pieces, anchors, mask, dur, 4])
    out = CLIPS / f"{name}.mp4"
    kf = out.with_suffix(".key")
    if out.exists() and kf.exists() and kf.read_text() == key:
        return out
    tmp = CLIPS / f"_c_{name}.mp4"
    ins, parts, total = [], [], 0.0
    for i, (raw, a, b, *flt) in enumerate(pieces):
        b = steps(raw)["end"] if b is None else b
        ins += ["-ss", f"{a + LEADF:.3f}", "-t", f"{b - a:.3f}", "-i", str(RAW / f"{raw}.mp4")]
        parts.append(f"[{i}:v]fps=30,setpts=PTS-STARTPTS{''.join(',' + x for x in flt)}[p{i}]")
        total += b - a
    f = ";".join(parts) + ";" + "".join(f"[p{i}]" for i in range(len(pieces))) + f"concat=n={len(pieces)}:v=1"
    f += ("," + MASK if mask else "") + "[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *ins, "-filter_complex", f, "-map", "[o]", "-c:v", "libx264",
                    "-crf", "14", "-pix_fmt", "yuv420p", "-an", str(tmp)], check=True)
    pts = [(0.0, 0.0)] + sorted(anchors)
    c_l, o_l = pts[-1]
    pts.append((total, o_l + min(total - c_l, dur - 0.6 - o_l)))
    segs, fs = [], []
    for i in range(len(pts) - 1):
        (c0, o0), (c1, o1) = pts[i], pts[i + 1]
        r, o = max(c1 - c0, 0.04), o1 - o0
        if o <= 0.04:
            sys.exit(f"{name}: anchors out of order at {pts[i + 1]}")
        k, hold = (1.0, o - r) if o >= r else (r / o, 0.0)
        segs.append((round(k, 2), round(hold, 2)))
        fs.append(f"[s{i}]trim=start={c0:.3f}:end={c0 + r:.3f},setpts=(PTS-STARTPTS)/{k:.4f},"
                  f"tpad=stop_mode=clone:stop_duration={hold:.3f}[w{i}]")
    n = len(fs)
    f = f"[0:v]split={n}" + "".join(f"[s{i}]" for i in range(n)) + ";" + ";".join(fs) + ";" + "".join(f"[w{i}]" for i in range(n))
    f += f"concat=n={n}:v=1,fps=30,tpad=stop_mode=clone:stop_duration={dur:.2f}[o]"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(tmp), "-filter_complex", f, "-map", "[o]", "-t", f"{dur:.2f}",
                    "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-g", "30", "-an", str(out)], check=True)
    tmp.unlink()
    kf.write_text(key)
    print(f"  clip {name}: content {total:.1f}s, scene {dur}s, (speed, hold) {segs}")
    return out


def c_of(raw, step, shift=0.0):
    """Content time of a raw step mark (+0.1 s for the screen to show it), shifted by the pieces before it."""
    return round(shift + steps(raw)[step] + 0.1, 2)


# where a recording sits on the 1920x1080 frame (crop in source pixels)
P = {
    "ed": dict(crop=(0, 0, 1560, 960), x=24, y=24, w=1540, size=(1840, 960)),       # editor + bottom panel, notes on the right
    "full": dict(crop=(0, 0, 1840, 960), x=40, y=16, w=1840, size=(1840, 960)),     # all of Visual Studio (consoles, dialogs)
    "term": dict(crop=(0, 420, 1240, 400), x=40, y=330, w=1840, size=(1840, 960)),  # VS's terminal pane, enlarged
    "game": dict(crop=(0, 0, 1840, 722), x=40, y=230, w=1840, size=(1840, 960)),    # the game and the reader's console
    "dlg": dict(crop=None, x=40, y=60, w=1400, size=(1112, 718)),                   # the New Project dialog
    "web": dict(crop=None, x=40, y=16, w=1840, size=(1820, 950)),                   # the browser
}


def vshot(name, preset, id="@p-v"):
    p = P[preset]
    return Shot(id, CLIPS / f"{name}.mp4", p["x"], p["y"], p["w"], crop=p["crop"], size=p["size"])


def side(sid, tg, head, lines, x=1596, w=300):
    """Notes beside an editor recording: a tag, a heading, then short lines, each shown on its spoken word."""
    body = tag("@p-sg", x, 40, tg, 30) + txt("@p-sh", x, 118, head, "h", fs=42, w=w)
    js = '    blurIn("#@p-sg", 0.3);\n    blurIn("#@p-sh", 0.6);\n'
    y = 360
    for i, (ln, word) in enumerate(lines):
        body += txt(f"@p-s{i}", x, y, esc(ln), "m", fs=28, w=w)
        js += f'    blurIn("#@p-s{i}", {at(sid, word) if word else 1.0 + 0.4 * i});\n'
        y += 34 * (1 + len(ln) // 17) + 40
    return body, js


def clip_scene(sid, name, pieces, preset="ed", anchors=(), mask=True, notes=None, body="", js=""):
    prep(name, pieces, sid, anchors, mask)
    s = vshot(name, preset)
    b, j = side(sid, *notes) if notes else ("", "")
    return Scene(sid, SAY[sid], b + body, j + js, media=lambda dur, s=s: s.video(0, dur), early=False,
                 css=".@p-m { overflow-wrap: anywhere; }")


def C(sid, name, *a, flt=(), **k):
    return clip_scene(sid, name, [(name, 0.0, None, *flt)], *a, **k)


# ------------------------------------------------------------------ docs pages: stills + measured phrase boxes
RECTS = {}
for j in sorted((RAW / "docs").glob("*.json")):
    if j.stem.startswith("_"):
        continue
    RECTS[j.stem] = json.loads(j.read_text(encoding="utf-8"))["rects"]
    src, dst = RAW / "docs" / f"{j.stem}.png", DOCS / f"{j.stem}.png"
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        shutil.copy2(src, dst)


# measured by hand on the still (dark pixels of the line): pe_syntax's crop ends above szExeFile, pe_dwsize starts with it
RECTS["pe_dwsize"]["WCHAR     szExeFile[MAX_PATH];"] = [460, 95, 324, 27]
RECTS["first_alias"]["ANSI"] = [1288, 257, 50, 30]
RECTS["first_alias"]["or Unicode version"] = [444, 296, 188, 30]


def docs(sid, pages):
    """pages: [(page, word it appears on (None: from the start), [(phrase, word its box appears on)])]."""
    body, js = "", ""
    for i, (name, word, marks) in enumerate(pages):
        s = Shot(f"@p-d{i}", DOCS / f"{name}.png", 40, 16, 1840)
        body += s.html()
        if word:
            js += f'    blurIn("#@p-d{i}", {at(sid, word)}, 0.3);\n'
        for k, (ph, w) in enumerate(marks):
            r = RECTS[name][ph]
            if not r:
                sys.exit(f"{sid}: no box for {ph!r} on {name}")
            body += s.mark(f"@p-m{i}{k}", *r, pad=6)
            js += f'    blurIn("#@p-m{i}{k}", {at(sid, w)});\n'
    # a slow push-in on the whole page (boxes included, so they stay on their text) while it is read
    js += f'    tl.fromTo("#@p-stage", {{scale: 1}}, {{scale: 1.03, duration: {DUR[sid]}, ease: "none"}}, 0);\n'
    return Scene(sid, SAY[sid], body, js)


def doc_crop(name, phrase, id, x, y, w, above=60, below=60, left=200, right=1600):
    """A strip of a docs page around one measured phrase; returns the Shot and the phrase's box."""
    r = RECTS[name][phrase]
    return Shot(id, DOCS / f"{name}.png", x, y, w, crop=(left, r[1] - above, right - left, r[3] + above + below)), r


class Code:
    """A code card from plain lines: comments dimmed; mark() boxes a word."""

    def __init__(self, x, y, w, lines, fs=34, lh=1.45, id="@p-o"):
        self.x, self.y, self.w, self.lines, self.fs, self.lh, self.id = x, y, w, lines, fs, lh, id

    def html(self):
        out = []
        for ln in self.lines:
            code, sep, cmt = ln.partition("//")
            out.append(esc(code) + (f'<span class="dimc">{esc(sep + cmt)}</span>' if sep else ""))
        return term(self.id, self.x, self.y, self.w, out, fs=self.fs, lh=self.lh)

    def mark(self, id, i, word, pad=6, hpad=12):
        """hpad: the box's 8 px border is drawn inside its width, so 12 px each side keeps the border off the glyphs."""
        c0 = self.lines[i].index(word)
        cw, rh = self.fs * 0.6, round(self.fs * self.lh)
        left, top = self.x + 8 + 34 + c0 * cw, self.y + 8 + 26 + i * rh
        return (f'      <div id="{id}" class="{{p}}-mark" style="left: {left - hpad:.0f}px; top: {top - pad + 2}px; '
                f'width: {len(word) * cw + 2 * hpad:.0f}px; height: {rh + 2 * pad - 4}px"></div>\n')


# ------------------------------------------------------------------ scenes
S = []
add = S.append

# ---- cold open: the finished reader next to the game (the same run as the game scenes near the end)
# game footage is never sped up (EPISODES.md): the pieces are cut so they fit the scene
prep("cold", [("gfixed", 3.9, None), ("glive", 0.8, None)], "cold", mask=False)
_v = vshot("cold", "game")
add(Scene("cold", SAY["cold"],
          txt("@p-t", 40, 70, 'AssaultCube, and <span class="@p-acc">our own C++ program</span> reading it', "h", fs=64),
          '    blurIn("#@p-t", 0.3);\n', media=lambda dur, s=_v: s.video(0, dur), early=False))

add(Scene("hook", SAY["hook"],
          txt("@p-t", 192, 130, "Not a file to copy.", "h", fs=96)
          + card("@p-a", 192, 360, 1300, 140, "TYPE every line", 64)
          + card("@p-b", 192, 560, 1300, 140, "READ every docs page", 64, "soft")
          + card("@p-c", 192, 760, 1300, 140, "FIX the real errors", 64, "on"),
          """
    blurIn("#@p-t", <<point#2>>);
    land("#@p-a", <<type>>);
    land("#@p-b", <<look>>);
    land("#@p-c", <<fix>>);
"""))

add(Scene("title", SAY["title"],
          txt("@p-s", 192, 250, "GAME HACKING FROM SCRATCH", "m", fs=64)
          + txt("@p-a", 192, 360, "Read a Game's Memory", "h", fs=130)
          + txt("@p-b", 192, 510, '<span class="@p-acc">From Your Own C++ Program</span>', "h", fs=110)
          + tile("@p-e", 192, 760, 420, 130, "EPISODE 9", 60),
          """
    blurIn("#@p-s", <<game>>);
    wipe("#@p-a", <<read-0.3>>, 0.6);
    wipe("#@p-b", <<own-0.4>>, 0.6);
    land("#@p-e", <<episode>>);
"""))

add(Scene("jobs", SAY["jobs"],
          txt("@p-t", 120, 110, "What Cheat Engine did for us: four jobs", "h", fs=76)
          + tile("@p-a", 120, 380, 400, 340, "1<br>FIND the process", 52)
          + tile("@p-b", 560, 380, 400, 340, "2<br>OPEN it", 52)
          + tile("@p-c", 1000, 380, 400, 340, "3<br>FIND the .exe's base", 52)
          + tile("@p-d", 1440, 380, 400, 340, "4<br>READ", 52)
          + txt("@p-x", 120, 820, "Today each job becomes a few lines of our own code.", "m", fs=48),
          """
    blurIn("#@p-t", 0.3);
    land("#@p-a", <<find>>);
    land("#@p-b", <<open>>);
    land("#@p-c", <<find#2>>);
    land("#@p-d", <<read>>);
    blurIn("#@p-x", <<today>>);
""", css=".@p-tile { line-height: 1.2 !important; padding: 50px 16px 0; font-size: 46px !important; }"))

add(Scene("twoprogs", SAY["twoprogs"],
          txt("@p-t", 120, 110, "Two programs, then the game", "h", fs=84)
          + card("@p-a", 120, 360, 760, 150, "target.exe", 64)
          + txt("@p-a2", 120, 540, "prints its own addresses:<br>every number can be checked", "m", fs=40)
          + card("@p-b", 1040, 360, 760, 150, "reader.exe", 64, "on")
          + txt("@p-b2", 1040, 540, "finds them from outside", "m", fs=40)
          + card("@p-c", 1040, 740, 760, 150, "ac_client.exe", 64, "soft")
          + txt("@p-c2", 120, 790, "at the end: the game", "m", fs=40),
          """
    blurIn("#@p-t", 0.3);
    land("#@p-a", <<target>>);
    blurIn("#@p-a2", <<prints>>);
    land("#@p-b", <<reader>>);
    blurIn("#@p-b2", <<reader+0.4>>);
    land("#@p-c", <<game>>);
    blurIn("#@p-c2", <<game>>);
"""))

# ---- setup in Visual Studio
add(C("vsnew", "vsnew", "dlg", mask=False, notes=("SETUP", "New project", [
    ("C# Console App: not ours", "sharp"), ("Language: C++", "filter"), ("Console App with the C++ tag", "pick")])))
add(C("vsconf", "vsconf", "dlg", mask=False, notes=("SETUP", "Configure", [
    ("Name: target", "name"), ("Location: C:\\gh", "folder"), ("same directory: ticked", "tick")])))
_v = vshot("vsbar", "ed")
add(C("vsbar", "vsbar", notes=("SETUP", "Two boxes", [("x64: a 64-bit program", "x64"), ("Debug: no optimizations", "debug")]),
      body=_v.mark("@p-k1", 500, 44, 98, 30) + _v.mark("@p-k2", 393, 44, 98, 30),
      js=f"    blurIn('#@p-k1', {at('vsbar', 'x64')});\n    blurIn('#@p-k2', {at('vsbar', 'debug')});\n"))
add(C("vschar", "vschar", notes=("SETUP", "Character set", [("Project > Properties", "project"), ("Advanced", "advanced"),
                                                           ("Character Set: Unicode", "unicode")])))
add(C("vsclear", "vsclear", notes=("SETUP", "An empty file", [("Ctrl+A, Delete", "select"), ("editor zoom 150 %", "now")])))

# ---- Target, typed
add(C("tinc", "tinc", notes=("TARGET", "Headers", [("<cstdio>: printf", "print"), ("<cstdint>: uintptr_t, uint32_t", "fixed-size"),
                                                   ("<conio.h>: _getch", "con"), ("<Windows.h>: Windows", "windows")])))
add(C("tstruct", "tstruct", notes=("TARGET", "struct Player", [("char name[16]", "sixteen"), ("int: 4 bytes", "four-byte"),
                                                              ("// +10: the offset, in hex", "comments")])))
_b, _j, _x = txt("@p-t", 120, 110, "One player, fields at fixed offsets", "h", fs=80), "    blurIn('#@p-t', 0.3);\n", 120
for _i, (_n, _o, _w, _wd) in enumerate([("char name[16]", "+0", 720, "sixteen"), ("health", "+10", 330, "health"),
                                        ("ammo", "+14", 330, "one#2"), ("coins", "+18", 330, "eight")]):
    _b += card(f"@p-c{_i}", _x, 420, _w - 20, 170, _n, 50, "on" if _i == 1 else "") + txt(f"@p-o{_i}", _x + 10, 620, _o, "m", fs=60)
    _j += f"    land('#@p-c{_i}', {at('toffsets', _wd)});\n    blurIn('#@p-o{_i}', {at('toffsets', _wd)});\n"
    _x += _w
add(Scene("toffsets", SAY["toffsets"], _b + txt("@p-x", 120, 800, "16 bytes of name: health starts at byte 16 = 0x10", "m", fs=44),
          _j + f"    blurIn('#@p-x', {at('toffsets', 'like')});\n"))
add(C("tglobal", "tglobal", notes=("TARGET", "A global", [("outside every function", "outside"), ("nullptr: points to nothing", "null"),
                                                         ("lives inside target.exe", "inside"), ("same offset every run: a static pointer", "static")])))
add(C("tmain", "tmain", notes=("TARGET", "main", [("new: on the heap", "heap"), ("{ }: fills the fields in order", "braces"),
                                                 ("g_player: its address", "remembers")])))
add(docs("dgcpid", [("gcpid_syntax", None, [("Syntax", "syntax"), ("DWORD GetCurrentProcessId();", "returns")])]))
add(docs("dgcpid2", [("gcpid_req", None, [("The return value is the process identifier of the calling process.", "identifier"),
                                          ("processthreadsapi.h", "header"), ("Kernel32.lib", "library")])]))
add(docs("dtypes", [("types_dword", None, [("A 32-bit unsigned integer. The range is 0 through 4294967295 decimal.", "thirty-two"),
                                           ("typedef unsigned long DWORD;", "long")])]))
add(docs("dgmh", [("gmh_param", None, [("HMODULE GetModuleHandleW(", "handle"),
                                       ("If this parameter is NULL, GetModuleHandle returns a handle to the file used to create the calling process (.exe file).", "null")]),
                  ("types_hmodule", "data", [("A handle to a module. This is the base address of the module in memory.", "base")])]))
add(C("tvars", "tvars", notes=("TARGET", "Three numbers", [("base, &g_player, g_player", "three"), ("&: the address of", "ampersand"), ("uintptr_t: as wide as a pointer", "unsigned"),
                                                          ("(uintptr_t)x: a cast", "cast")])))
add(C("tprints", "tprints", notes=("TARGET", "printf", [("%lu: a DWORD", "percent"), ("%llX: 8 bytes, in hex", "hex"), ("\\n: end of line", "ends")])))
add(C("tloop", "tloop", notes=("TARGET", "The loop", [("while (key != 'q')", "while"), ("%d: an int", "percent"),
                                                     ("p->field: through a pointer", "arrow")])))
add(C("tloop2", "tloop2", notes=("TARGET", "Keys", [("_getch(): one key", "wait"), ("h: health -= 10", "ten"), ("f: ammo -= 1", "fires"),
                                                    ("delete g_player", "delete")])))
add(docs("dgetch", [("getch_req", None, [("Required header", "required"), ("<conio.h>#1", "con")])]))
add(C("tbuild", "tbuild", notes=("TARGET", "Build", [("Ctrl+Shift+B", "control"), ("C:\\gh\\target\\x64\\Debug\\target.exe", "lands")])))
add(C("trun", "trun", "full", anchors=[(c_of("trun", "h"), at("trun", "ninety") - 0.4), (c_of("trun", "f"), at("trun", "twenty-nine") - 0.4)]))

# ---- the reader: project, argument, wmain
add(C("rnew", "rnew", notes=("READER", "A second project", [("same steps, name: reader", "named"), ("C:\\gh\\reader", "gh"),
                                                           ("Target keeps running", "keeps")])))
add(C("rargs", "rargs", notes=("READER", "An argument", [("Properties > Debugging", "debugging"), ("Command Arguments: target.exe", "arguments"),
                                                        ("Ctrl+F5 passes it on", "passes")])))
add(C("rinc", "rinc", notes=("READER", "Headers", [("<wchar.h>: a string function", "string")])))
add(C("rwmain", "rwmain", notes=("READER", "wmain", [("wchar_t: 16 bits per character", "sixteen"), ("argc: how many", "counts"),
                                                    ("none: print usage, stop", "without")])))
_c = Code(120, 330, 1680, ["int wmain(int argc, wchar_t* argv[])",
                           "",
                           "argv[0]    // the program itself",
                           "argv[1]    // our argument: target.exe",
                           "",
                           'L"target.exe"              // a wide string literal',
                           'printf("%ls", argv[1]);    // %ls: print a wide string'], fs=40)
add(Scene("cwide", SAY["cwide"], txt("@p-t", 120, 110, "Wide strings", "h", fs=84) + _c.html()
          + _c.mark("@p-k0", 2, "argv[0]") + _c.mark("@p-k1", 3, "argv[1]") + _c.mark("@p-k2", 5, 'L"') + _c.mark("@p-k3", 6, "%ls"),
          f"""
    blurIn("#@p-t", 0.3);
    blurIn("#@p-o", 0.6);
    blurIn("#@p-k0", {at('cwide', 'zero')});
    blurIn("#@p-k1", {at('cwide', 'one')});
    blurIn("#@p-k2", {at('cwide', 'capital')});
    blurIn("#@p-k3", {at('cwide', 'percent')});
"""))

# ---- job 1: find the process
add(C("dsearch", "dsearch", "web", mask=False, anchors=[(c_of("dsearch", "open") - 0.4, at("dsearch", "taking") - 0.4)]))
add(docs("dexample", [("example", None, [("CreateToolhelp32Snapshot( TH32CS_SNAPPROCESS, 0 )", "create"),
                                         ("Process32First( hProcessSnap, &pe32 )", "walks")])]))
add(docs("dsnap", [("snap_syntax", None, [("HANDLE CreateToolhelp32Snapshot(", "handle"), ("[in] DWORD dwFlags,", "two"),
                                          ("[in] DWORD th32ProcessID", "brackets")])]))
add(docs("dsnapflags", [("snap_flags", None, [("Includes all processes in the system in the snapshot.", "all"),
                                              ("Otherwise, it is ignored and all processes are included in the snapshot.", "ignored")])]))
add(docs("dsnapret", [("snap_ret", None, [("If the function succeeds, it returns an open handle to the specified snapshot.", "handle"),
                                          ("INVALID_HANDLE_VALUE#1", "invalid")]),
                      ("snap_close", "remarks", [("To destroy the snapshot, use the CloseHandle function.", "destroy")])]))
_d, _r = doc_crop("types_handle", "typedef PVOID HANDLE;", "@p-d", 120, 300, 940, above=140, below=50, left=300, right=1100)
add(Scene("chandle", SAY["chandle"], txt("@p-t", 120, 110, "What is a HANDLE?", "h", fs=84) + _d.html() + _d.mark("@p-m", *_r)
          + card("@p-a", 1120, 300, 700, 130, "a snapshot, a process, a file", 34)
          + txt("@p-a2", 1120, 460, "Windows keeps it; you only pass the handle back", "m", fs=34, w=700)
          + card("@p-b", 1120, 640, 700, 110, "INVALID_HANDLE_VALUE = -1", 38, "on")
          + card("@p-c", 1120, 800, 700, 110, "NULL = 0", 38, "soft"),
          f"""
    blurIn("#@p-t", 0.3);
    blurIn("#@p-d", 0.6);
    blurIn("#@p-a", {at('chandle', 'snapshot')});
    blurIn("#@p-m", {at('chandle', 'void')});
    blurIn("#@p-a2", {at('chandle', 'pass')});
    land("#@p-b", {at('chandle', 'invalid')});
    land("#@p-c", {at('chandle', 'null')});
"""))
add(C("rfind1", "rfind1", notes=("JOB 1 · FIND", "find_pid", [("const wchar_t*: a wide string it only reads", "const"),
                                                              ("returns a DWORD", "returns"), ("failed: return 0", "zero")])))
add(docs("dpe", [("pe_dwsize", None, [("WCHAR     szExeFile[MAX_PATH];", "file")]),
                 ("pe_syntax", "process#2", [("DWORD     th32ProcessID;", "process#2"), ("DWORD     dwSize;", "size")]),
                 ("pe_dwsize", "initialize", [("If you do not initialize dwSize, Process32First fails.", "first")])]))
add(C("rfind2", "rfind2", notes=("JOB 1 · FIND", "The entry", [("= {}: every member zero", "braces"), ("sizeof(pe): its size in bytes", "size"),
                                                               ("DWORD pid = 0", "answer")])))
_s = docs("dfirst", [("first_syntax", None, [("[in, out] LPPROCESSENTRY32W lppe", "pointer")])])
_s.body += term("@p-q", 380, 700, 1440, ["Return value (further down the same page):",
                                         "Returns TRUE if the first entry of the process list has been",
                                         "copied to the buffer or FALSE otherwise."], fs=34)
_s.js += f'    blurIn("#@p-q", {at("dfirst", "true")});\n'
add(_s)
add(docs("daw", [("first_alias", None, [("The tlhelp32.h header defines Process32First as an alias", "alias"), ("ANSI", "ansi"),
                                        ("or Unicode version", "unicode")])]))
add(C("rfind3", "rfind3", notes=("JOB 1 · FIND", "do ... while", [("the body runs once, then checks", "once"), ("names match: keep the ID", "match"),
                                                                  ("break: leave the loop", "break")])))
add(docs("dwcsicmp", [("wcsicmp_req", None, [("<string.h> or <wchar.h>", "string")])]))
add(C("rfind4", "rfind4", notes=("JOB 1 · FIND", "Clean up", [("CloseHandle(snap)", "close"), ("return pid", "return")])))
add(C("rmain1", "rmain1", notes=("JOB 1 · FIND", "In wmain", [("find_pid(argv[1])", "call"), ("0: not running", "zero"),
                                                              ("%ls name, %lu DWORD", "percent")])))
_s = docs("dclose", [("close_page", None, [("[in] HANDLE hObject", "parameter")]),
                    ("close_req", "header", [("handleapi.h (include Windows.h)", "header"), ("Kernel32.lib", "kernel")])])
_s.body = _s.body.replace('<div id="@p-d1"', term("@p-q", 380, 700, 1200, ["Return value (further down the same page):",
                                                                         "If the function succeeds, the return value is nonzero."], fs=34)
                          .rstrip("\n").replace("      ", "", 1) + '\n      <div id="@p-d1"', 1)
_s.js += f'    blurIn("#@p-q", {at("dclose", "nonzero")});\n'
add(_s)
_v = vshot("rerr", "ed")
add(C("rerr", "rerr", notes=("JOB 1 · FIND", "It fails", [("one include left out, on purpose", "purpose"),
                                                           ("undeclared identifier", "undeclared"), ("identifier not found", "found")]),
      body=_v.mark("@p-k1", 104, 594, 390, 24) + _v.mark("@p-k2", 104, 619, 400, 24),
      js=f"    blurIn('#@p-k1', {at('rerr', 'undeclared')});\n    blurIn('#@p-k2', {at('rerr', 'found')});\n"))
add(docs("dreq", [("snap_req", None, [("tlhelp32.h", "header"), ("Kernel32.lib", "library")])]))
add(C("rfix", "rfix", notes=("JOB 1 · FIND", "The fix", [("#include <tlhelp32.h>", "include"), ("after <Windows.h>", "after"),
                                                         ("Build: succeeded", "succeeded")])))
add(C("rlinker", "rlinker", "full"))
add(C("rrun1", "rrun1", "full"))

# ---- job 2: open it
add(docs("dopen", [("open_syntax", None, [("[in] DWORD dwDesiredAccess,", "access"), ("[in] BOOL  bInheritHandle,", "inherit"),
                                          ("[in] DWORD dwProcessId", "process#3")]),
                   ("open_req", "bottom", [("processthreadsapi.h (include Windows.h on Windows Server 2003, Windows Vista, Windows 7, Windows Server 2008 Windows Server 2008 R2)", "threads"), ("Kernel32.lib", "kernel")])]))
add(docs("daccess", [("access_vmread", None, [("Required to read memory in a process using ReadProcessMemory.", "required")])]))
add(docs("dopenret", [("types_bool", None, [("A Boolean variable (should be TRUE or FALSE).", "own"), ("typedef int BOOL;", "int")]),
                      ("open_ret", "failure", [("If the function fails, the return value is NULL. To get extended error information, call GetLastError.", "null")])]))
add(C("ropen", "ropen", notes=("JOB 2 · OPEN", "OpenProcess", [("PROCESS_VM_READ, FALSE, pid", "read"), ("nullptr: C++'s null pointer", "null"),
                                                               ("print_error: not written yet", "underlines")])))
add(docs("dgle", [("gle_page", None, [("The return value is the calling thread's last-error code.", "returns"),
                                      ("You should call the GetLastError function immediately", "away")])]))
add(docs("dfmt", [("fmt_syntax", None, [("[in] DWORD dwFlags,", "system"), ("[in] DWORD dwLanguageId,", "language"),
                                        ("[out] LPWSTR lpBuffer,", "buffer"), ("[in] DWORD nSize,", "characters")])]))
add(C("rerrfn", "rerrfn", notes=("JOB 2 · OPEN", "print_error", [("const char*: a plain string", "name"), ("GetLastError() first", "first"),
                                                                 ("wchar_t text[256] = {}", "buffer")])))
add(C("rerrfn2", "rerrfn2", notes=("JOB 2 · OPEN", "Format<wbr>MessageW", [("FLAG | FLAG: both flags", "bar"), ("%s %lu %ls", "percent"), ("no \\n: the message ends with one", "line")])))
add(C("rrun2", "rrun2", "full"))
# the whole sentence, down to "opening them", above the terminal (y 330); labelled with the page it comes from
_d, _r = doc_crop("open_system", "this function fails and the last error code is ERROR_ACCESS_DENIED", "@p-d", 120, 60, 1300,
                  above=50, below=50, left=400, right=1360)
_r1 = RECTS["open_system"]["If the specified process is the System process"]
prep("rsystem", [("rsystem", 0.0, None)], "rsystem", anchors=[(c_of("rsystem", "run"), at("rsystem", "system") - 0.3)])
_v = vshot("rsystem", "term")
add(Scene("rsystem", SAY["rsystem"], txt("@p-t", 120, 120, "A failure, on purpose: reader.exe System", "h", fs=64)
          + _d.html() + _d.mark("@p-m1", *_r1) + _d.mark("@p-m2", *_r) + tag("@p-g", 1460, 90, "OpenProcess page", 30),
          f"""
    blurIn("#@p-t", 0.3);
    blurOut("#@p-t", {at('rsystem', 'page') - 0.3});
    blurIn("#@p-d", {at('rsystem', 'page')}, 0.3);
    blurIn("#@p-g", {at('rsystem', 'page')}, 0.3);
    blurIn("#@p-m1", {at('rsystem', 'system#2')});
    blurIn("#@p-m2", {at('rsystem', 'opened')});
""", media=lambda dur, s=_v: s.video(0, dur), early=False))

# ---- job 3: the module's base
add(docs("dme", [("me_syntax", None, [("WCHAR   szModule[MAX_MODULE_NAME32 + 1];", "name"), ("BYTE    *modBaseAddr;", "base"),
                                      ("DWORD   dwSize;", "size")])]))
add(docs("dsnap32", [("snap_mod32", None, [("TH32CS_SNAPMODULE32#2", "adds")])]))
add(C("rmod1", "rmod1", flt=(NOTERM,), notes=("JOB 3 · BASE", "module_base", [("returns a uintptr_t", "returns"), ("SNAPMODULE | SNAPMODULE32", "flags"),
                                                               ("|: bitwise or", "bitwise"), ("2nd argument: the pid", "second")])))
add(C("rmod1b", "rmod1b", flt=(NOTERM,), notes=("JOB 3 · BASE", "The entry", [("MODULEENTRY32W me = {}", "zero"), ("me.dwSize = sizeof(me)", "size")])))
add(docs("dmfirst", [("mfirst_syntax", None, [("BOOL Module32FirstW(", "module"), ("[in, out] LPMODULEENTRY32W lpme", "out")]),
                     ("mfirst_ret", "return", [("Returns TRUE if the first entry of the module list has been copied to the buffer or FALSE otherwise.", "true")]),
                     ("mfirst_req", "requirements", [("tlhelp32.h", "help"), ("Kernel32.lib", "kernel")])]))
add(C("rmod2", "rmod2", flt=(NOTERM,), notes=("JOB 3 · BASE", "The same shape", [("Module32FirstW / NextW", "first"), ("szModule == name?", "compare"),
                                                                  ("keep modBaseAddr", "keep")])))
_c = Code(120, 330, 1680, ["BYTE* modBaseAddr;" + " " * 18 + "// from the snapshot",
                           "",
                           "*me.modBaseAddr                     // never: they are in the other process",
                           "base = (uintptr_t)me.modBaseAddr;   // to us, just a number"], fs=34)
add(Scene("ccast", SAY["ccast"], txt("@p-t", 120, 110, "An address in another process", "h", fs=84) + _c.html()
          + _c.mark("@p-k0", 0, "BYTE*") + _c.mark("@p-k1", 2, "*me.modBaseAddr") + _c.mark("@p-k2", 3, "(uintptr_t)me.modBaseAddr;"),
          f"""
    blurIn("#@p-t", 0.3);
    blurIn("#@p-o", 0.6);
    blurIn("#@p-k0", {at('ccast', 'byte')});
    blurIn("#@p-k1", {at('ccast', 'dereference')});
    blurIn("#@p-k2", {at('ccast', 'cast')});
"""))
add(clip_scene("rrun3", "rrun3c", [("rmain3", 1.0, 7.3, NOTERM), ("rrun3", 0.8, None)], "full",
               anchors=[(c_of("rrun3", "console", 6.3 - 0.8), at("rrun3", "loaded") - 0.3)]))

# ---- the Requirements rows of the other functions we called (each crop is the Header and Library rows of that page)
_b = txt("@p-t", 120, 70, "Requirements, page by page", "h", fs=72)
_j = "    blurIn('#@p-t', 0.3);\n"
for _i, (_n, _f, _hdr, _w) in enumerate([("gmh_req", "GetModuleHandleW", "libloaderapi.h (include Windows.h)", "module"),
                                          ("gle_req", "GetLastError", "errhandlingapi.h (include Windows.h)", "last"),
                                          ("fmt_req", "FormatMessageW", "winbase.h (include Windows.h)", "format"),
                                          ("pnext_req", "Process32NextW", "tlhelp32.h", "process"),
                                          ("mnext_req", "Module32NextW", "tlhelp32.h", "module#2")]):
    _rh, _rl = RECTS[_n][_hdr], RECTS[_n]["Kernel32.lib"]
    _y = 186 + _i * 160
    _d = Shot(f"@p-d{_i}", DOCS / f"{_n}.png", 560, _y, 1000, crop=(440, _rh[1] - 14, 800, _rl[1] + _rl[3] - _rh[1] + 28))
    _b += txt(f"@p-f{_i}", 120, _y + 46, _f, "m", fs=38) + _d.html() + _d.mark(f"@p-h{_i}", *_rh, pad=6) + _d.mark(f"@p-k{_i}", *_rl, pad=6)
    _j += (f"    blurIn('#@p-f{_i}', {0.6 + 0.12 * _i:.2f});\n    blurIn('#@p-d{_i}', {0.6 + 0.12 * _i:.2f});\n"
           f"    blurIn('#@p-h{_i}', {at('dreqs', _w)});\n    blurIn('#@p-k{_i}', {at('dreqs', 'every') + 0.1 * _i:.2f});\n")
add(Scene("dreqs", SAY["dreqs"], _b, _j))

# ---- job 4: read
add(docs("drpm", [("rpm_syntax", None, [("[in]  LPCVOID lpBaseAddress,", "address"), ("[out] LPVOID  lpBuffer,", "buffer"),
                                        ("[in]  SIZE_T  nSize,", "bytes"), ("[out] SIZE_T  *lpNumberOfBytesRead", "out")])]))
_b, _j = txt("@p-t", 120, 80, "The names spell it out", "h", fs=80), "    blurIn('#@p-t', 0.3);\n"
for _i, (_l, _m, _w, _cls) in enumerate([("LP", "long pointer", "long", "on"), ("C", "constant", "constant", ""), ("VOID", "any type", "void", "soft")]):
    _b += card(f"@p-c{_i}", 120 + _i * 560, 220, 520, 120, _l, 64, _cls) + txt(f"@p-l{_i}", 140 + _i * 560, 360, _m, "m", fs=40)
    _j += f"    land('#@p-c{_i}', {0.5 + 0.2 * _i:.1f});\n    blurIn('#@p-l{_i}', {at('clp', _w)});\n"
for _i, (_n, _ph, _w) in enumerate([("types_lpcvoid", "A pointer to a constant of any type.", "reads"),
                                    ("types_lpvoid", "A pointer to any type.", "buffer"),
                                    ("types_sizet", "The maximum number of bytes to which a pointer can point. Use for a count that must span the full range of a pointer.", "count")]):
    _d, _r = doc_crop(_n, _ph, f"@p-d{_i}", 120, 460 + _i * 175, 1680, above=20, below=20)
    _b += _d.html()
    _j += f"    blurIn('#@p-d{_i}', {at('clp', _w)});\n"
add(Scene("clp", SAY["clp"], _b, _j))
add(docs("drpmret", [("rpm_ret", None, [("If the function succeeds, the return value is nonzero.", "nonzero"),
                                        ("The entire area to be read must be accessible", "entire")]),
                     ("rpm_req", "requirements", [("onecore.lib", "core")])]))
_r0 = RECTS["rpm_req"]["Kernel32.dll"]
_d, _r = doc_crop("rpm_req", "Kernel32.dll", "@p-d", 1060, 50, 820, above=110, below=30, left=_r0[0] - 490, right=_r0[0] + 320)
prep("donecore", [("donecore", 0.0, None)], "donecore",
     anchors=[(c_of("donecore", "kernel32"), at("donecore", "dumpbin")), (c_of("donecore", "onecore") + 2.5, at("donecore", "links") + 0.3)])
_v = vshot("donecore", "term")
add(Scene("donecore", SAY["donecore"], txt("@p-t", 120, 110, "Is ReadProcessMemory in kernel32.lib?", "h", fs=56, w=900)
          + _d.html() + _d.mark("@p-m1", *RECTS["rpm_req"]["onecore.lib"]) + _d.mark("@p-m2", *_r),
          f"""
    blurIn("#@p-t", 0.3);
    blurIn("#@p-d", 0.6);
    blurIn("#@p-m1", 0.8);
    blurIn("#@p-m2", {at('donecore', 'last')});
""", media=lambda dur, s=_v: s.video(0, dur), early=False))
add(C("rread", "rread", notes=("JOB 4 · READ", "read()", [("handle, address, out, size", "handle"), ("bool: C++'s true/false, not BOOL", "bool"),
                                                         ("void*: a pointer to anything", "void"), ("(LPCVOID)address", "cast"),
                                                         ("fails: print, return false", "failure")])))
add(C("rplayer", "rplayer", notes=("JOB 4 · READ", "The player", [("target.exe + 0x1E4D0", "offset"), ("0x: a hex number", "zero"), ("8 bytes: uintptr_t", "eight"),
                                                                  ("&player: its address", "ampersand"), ("!: not", "exclamation")])))
add(C("rloop", "rloop", notes=("JOB 4 · READ", "The loop", [("-1: the first pass prints", "minus"), ("for (;;): forever", "forever"),
                                                           ("player + 0x10, + 0x14", "health"), ("a read failed: break", "break")])))
add(C("rloop2", "rloop2", notes=("JOB 4 · READ", "Print on change", [("remember the new values", "remember"), ("Sleep(100): 10 reads a second", "sleep"),
                                                                     ("CloseHandle(h)", "close")])))
add(docs("dsleep", [("sleep_page", None, [("[in] DWORD dwMilliseconds", "milliseconds")]),
                    ("sleep_req", "header", [("synchapi.h", "synch"), ("Kernel32.lib", "kernel")])]))
add(C("rrun4", "rrun4", "full"))
add(C("rlive", "rlive", "full", anchors=[(c_of("rlive", "f"), at("rlive", "twenty-eight") - 0.6), (c_of("rlive", "h"), at("rlive", "eighty") - 0.6)]))

# ---- the game
add(clip_scene("gname", "gnamec", [("gname", 0.0, None), ("gname_run", 0.0, None)], "full",
               anchors=[(steps("gname")["end"] + 0.2, at("gname", "run") - 0.2)]))
prep("gcode", [("gcode", 0.0, None)], "gcode", anchors=[(0.2, at("gcode", "static") - 0.6)])
_v = vshot("gcode", "ed")
shutil.copy2(RAW / "gstart.png", V2 / "gstart.png")
_g = Shot("@p-g", V2 / "gstart.png", 120, 100, 1380)
_b, _j = side("gcode", "THE GAME", "ac_client.exe", [("+ 0x17E0A8: from episode 6", "static"), ('printf("player ...")', "print")])
add(Scene("gcode", SAY["gcode"], _g.html() + _b, _j + f"""
    blurIn("#@p-g", 0.3);
    blurOut("#@p-g", {at('gcode', 'static') - 0.5}, 0.3);
""", media=lambda dur, s=_v: s.video(0, dur), early=False))
add(C("gchainw", "gchainw", notes=("THE GAME", "Two more reads", [("player + 0x364: the weapon", "weapon"), ("weapon + 0x14: the magazine", "magazine"),
                                                                  ("uintptr_t, left as it was", "leave"), ("watch what happens", "watch")])))
add(C("gcode2", "gcode2", notes=("THE GAME", "The loop", [("health: player + 0xEC", "health"), ("ammo: read at mag_at", "ammo")])))
add(C("gmistake", "gmistake", "full", anchors=[(c_of("gmistake", "console"), at("gmistake", "player") - 0.5)]))
_b, _j = txt("@p-t", 120, 80, "Eight bytes read: four were the pointer", "h", fs=72), "    blurIn('#@p-t', 0.3);\n"
for _ri, (_lab, _bs, _val, _w0, _w1) in enumerate([
        ("[57E0A8]", ["08", "57", "83", "00", "00", "00", "00", "00"], "835708", "after#2", "zero"),
        ("[835708 + 364]", ["28", "43", "82", "00", "28", "43", "82", "00"], "82432800824328", "weapon", "glued")]):
    _y = 300 + _ri * 330
    _b += txt(f"@p-r{_ri}", 120, _y + 36, _lab, "m", fs=38)
    for _k, _by in enumerate(_bs):
        _b += card(f"@p-b{_ri}{_k}", 520 + _k * 150 + (40 if _k >= 4 else 0), _y, 130, 120, _by, 52, "on" if _k < 4 else "soft")
    _b += txt(f"@p-v{_ri}", 520, _y + 150, f"as one 8-byte uintptr_t: {_val}", "m", fs=44, color=ACC)
    _sel = ", ".join(f"#@p-b{_ri}{_k}" for _k in range(8))
    _j += (f"    blurIn('#@p-r{_ri}', {0.5 + 0.4 * _ri:.1f});\n    each('{_sel}', {0.5 + 0.4 * _ri:.1f}, 0.06);\n"
           f"    blurIn('#@p-v{_ri}', {at('gglued', _w1)});\n")
add(Scene("gglued", SAY["gglued"], _b + txt("@p-x", 520, 960, "orange: the pointer      green: the four bytes after it", "m", fs=30), _j
          + "    blurIn('#@p-x', 1.4);\n"))
add(C("gfix", "gfix", notes=("THE GAME", "The fix", [("uint32_t: 4 bytes", "four"), ("player, weapon, mag_at", "player"),
                                                     ("%X instead of %llX", "percent")])))
add(C("gfixed", "gfixed", "game", mask=False, anchors=[(c_of("gfixed", "console"), at("gfixed", "player") - 0.5)],
      body=txt("@p-t", 40, 80, "Run again", "h", fs=72), js="    blurIn('#@p-t', 0.3);\n"))
_c = Code(80, 260, 1760, ["[[[ac_client.exe + 17E0A8] + 364] + 14]",
                          "",
                          "[400000 + 17E0A8] = [57E0A8]  ->  835708   // the player",
                          "[835708 + 364]    = [835A6C]  ->  824328   // the weapon",
                          "[824328 + 14]     = [82433C]  ->  835848   // the magazine's address",
                          "[835848]                      ->  20       // the magazine"], fs=36)
add(Scene("gchain", SAY["gchain"], txt("@p-t", 80, 100, "Episode 6's chain, one read per bracket pair", "h", fs=68) + _c.html(),
          "    blurIn('#@p-t', 0.3);\n    blurIn('#@p-o', 0.6);\n" + "".join(
              f"    tl.fromTo('#@p-o-l{i}', {{opacity: 0.12}}, {{opacity: 1, duration: 0.3}}, {at('gchain', w)});\n"
              for i, w in [(2, "static"), (3, "player#2"), (4, "weapon#2"), (5, "one#2")])))
add(clip_scene("glive", "glive", [("glive", 2.0, 8.9)], "game", mask=False, body=txt("@p-t", 40, 80, "I fire", "h", fs=72), js="    blurIn('#@p-t', 0.3);\n"))
add(C("gmods", "gmods", "term", body=txt("@p-t", 120, 100, "The module flags, tested", "h", fs=64, w=1700)
      + txt("@p-x", 120, 200, "lab/modules.cpp, built 64-bit, given the game's process ID: modules.exe 25364", "m", fs=34, w=1700),
      js="    blurIn('#@p-t', 0.3);\n    blurIn('#@p-x', 0.6);\n"))
add(C("gclosed", "gclosed", "game", mask=False, anchors=[(c_of("gclosed", "close game"), at("gclosed", "closes") - 0.2)],
      body=txt("@p-t", 40, 80, "The game closes", "h", fs=72), js="    blurIn('#@p-t', 0.3);\n"))

# ---- recap, practice, next
_items = [("Search what you want to do; find the function", "search"), ("Read the syntax: what goes in, what comes out", "syntax"),
          ("Read the return value: what failure looks like", "value"), ("Include the header the table names", "include"),
          ("Check the library", "library"), ("Set dwSize; ask GetLastError", "ask"), ("Size variables like THEIR pointers, not yours", "size")]
_b = txt("@p-t", 120, 60, "How to do it yourself", "h", fs=80)
for _i, (_t, _w) in enumerate(_items):
    _b += card(f"@p-c{_i}", 120, 190 + _i * 112, 1680, 92, f"{_i + 1}. {esc(_t)}", 40, "on" if _i == 6 else "")
add(Scene("recap", SAY["recap"], _b, "    blurIn('#@p-t', 0.3);\n" + "".join(
    f"    land('#@p-c{_i}', {min(at('recap', _w), 0.8) if _i == 0 else at('recap', _w)});\n" for _i, (_t, _w) in enumerate(_items)),
    css=".@p-card { text-align: left; padding-left: 40px; }"))
add(Scene("practice", SAY["practice"],
          txt("@p-t", 120, 70, "Practice, three levels", "h", fs=80)
          + card("@p-a", 120, 230, 1680, 180, "1. Target and the reader again, from an empty project, with only the docs", 40)
          + card("@p-b", 120, 450, 1680, 180, "2. Print the game's full path: QueryFullProcessImageNameW. Find its header, library and access right yourself", 36, "soft")
          + card("@p-c", 120, 670, 1680, 180, "3. Read the reserve ammo: player + 0x11C", 42, "on")
          + txt("@p-x", 120, 900, "the files and the answers: lab/ and lab/solutions/ (link in the description)", "m", fs=34),
          f"""
    blurIn("#@p-t", 0.3);
    land("#@p-a", {at('practice', 'one')});
    land("#@p-b", {at('practice', 'two')});
    land("#@p-c", {at('practice', 'three#2')});
    blurIn("#@p-x", {at('practice', 'three#2') + 0.6});
""", css=".@p-card { line-height: 1.3 !important; padding: 34px 40px; text-align: left; }"))
add(Scene("next", SAY["next"],
          txt("@p-s", 192, 200, "NEXT TIME", "m", fs=60)
          + txt("@p-a", 192, 300, "The reader learns to write", "h", fs=110)
          + txt("@p-b", 192, 450, '<span class="@p-acc">WriteProcessMemory</span>, and the rights it needs', "h", fs=64)
          + card("@p-q", 192, 700, 1500, 150, "Which docs page confused you most?", 52, "soft"),
          f"""
    blurIn("#@p-s", 0.3);
    wipe("#@p-a", 0.6, 0.6);
    blurIn("#@p-b", {at('next', 'write#2')});
    land("#@p-q", {at('next', 'question')});
"""))

_got, _want = [s.sid for s in S], [sid for sid, _ in N]
assert _got == _want, [(a, b) for a, b in zip(_got, _want) if a != b][:3]

if __name__ == "__main__":
    build(__file__, S, "Read a Game's Memory From Your Own C++ Program (Game Hacking from Scratch #9)")
