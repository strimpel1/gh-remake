"""Game Hacking from Scratch, episode 11 (v2, the code-along): Write a Signature Scanner in C++.

Long-form YouTube episode, typed and run for real. Every Visual Studio clip is Visual Studio Community 2026 recording
its own editor while lab/ep11_takes.py types the steps of lab/steps/steps.py into C:\\gh\\ep11\\trainer (episode 10's
trainer, lab/steps/start.cpp, grows into lab/trainer.cpp). Every console still is that build's trainer.exe, run against
episode 8's findme.exe (lab/findme.cpp, both builds) and AssaultCube 1.3.0.2 (offline, single player). Every docs still is
the real page on learn.microsoft.com or cppreference.com, in a clean browser window. Raw captures: lab/shots/ep11v2 in the
repo's lab folder.
   Run: python build.py
"""
import json
import shutil
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[0] / "tools"))
sys.path.insert(0, str(HERE))
from kit import Scene, Shot, bar, build, card, cells, fit_clip, tag, term, tile, txt  # noqa: E402,F401
from narration import N  # noqa: E402

A = HERE / "assets"
LAB = HERE / "lab"
RAW = HERE.parents[1] / "lab" / "shots" / "ep11v2"
SAY = dict(N)
DIMC = "#6A9188"
ACC = "#E8490F"

# ---------------------------------------------------------------- the captures
VS_CROP = (0, 85, 1920, 925)       # the part of the Visual Studio window that is shown: from the file tab down to the
                                   # Output pane (title bar, toolbar and status bar left out; measured on the takes)
# The Visual Studio account picture (the GitHub account signed in on this PC; every hive shares it) sits in the title
# bar at raw x 1712-1735, y 13-31 in every take (scan: lab/ep11_avatar.py). It is painted over with the title bar's
# colour on the raw take before anything else, VS stills included, even though VS_CROP leaves the title bar out.
AVATAR = (1704, 2, 40, 38)
MASKED = ("c_", "b_", "v_")        # Visual Studio takes and stills
CW, CH, CM = 14, 28, 0             # console cell size in the stills (px) and the client-area margin


def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def hi(s):
    return f'<span class="hi">{s}</span>'


def dimc(s):
    return f'<span class="dimc">{s}</span>'


DRY = "--dry" in sys.argv          # check the layout and the word anchors before the captures exist
PENDING = "--pending" in sys.argv  # grey stand-ins for the recordings that need the foreground (frame checks only)
PENDING_OK = ("fb1.mp4", "fb2.mp4", "gplay.mp4")


def raw(name, kind):
    """Copy a raw capture into assets/<kind>/ (if it is newer) and return the asset path."""
    src = RAW / name
    dst = A / kind / name
    dst.parent.mkdir(parents=True, exist_ok=True)
    if not src.exists():
        if DRY:
            return dst
        if PENDING and name in PENDING_OK:      # a frame check before the last recordings exist: never rendered
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists():
                subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", "color=c=0x303030:s=1920x1080:d=40",
                                "-r", "30", "-pix_fmt", "yuv420p", str(dst)], check=True)
            return dst
        sys.exit(f"missing capture {src}")
    if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
        if name.startswith(MASKED) and name.endswith(".mp4"):
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", str(src), "-vf",
                            "drawbox=x=%d:y=%d:w=%d:h=%d:color=0x1B1B1B:t=fill" % AVATAR, "-r", "30", "-c:v", "libx264",
                            "-crf", "15", "-pix_fmt", "yuv420p", "-an", str(dst)], check=True)
        elif name.startswith(MASKED) and name.endswith(".png"):
            from PIL import Image, ImageDraw
            im = Image.open(src).convert("RGB")
            x, y, w, h = AVATAR
            ImageDraw.Draw(im).rectangle((x, y, x + w - 1, y + h - 1), fill=(0x1B, 0x1B, 0x1B))
            im.save(dst)
        else:
            shutil.copy2(src, dst)
    return dst


def probe(p):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                         capture_output=True, text=True).stdout.strip()
    return float(out)


def fitted(name, dur, start=0.0, delay=0.0):
    """A recording cut to the scene: held on its last frame if it is shorter; played faster (at most 1.6x) if the
    typing takes longer than the narration, so the take always ends on screen."""
    src = raw(name, "clips")
    if DRY:
        return src
    room = dur - 0.5 - delay
    length = probe(src) - start
    if length > room:
        f = min(1.6, length / room)
        sp = src.with_name(f"{src.stem}_x{int(f * 100)}.mp4")
        if not sp.exists() or sp.stat().st_mtime < src.stat().st_mtime:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(start), "-i", str(src), "-vf",
                            f"setpts=PTS/{f:.3f}", "-r", "30", "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p",
                            "-an", str(sp)], check=True)
        src, start = sp, 0.0
    if delay > 0:                     # hold the first frame: something else is on screen first
        dl = src.with_name(f"{src.stem}_d{int(delay * 10)}_{int(start * 10)}.mp4")
        if not dl.exists() or dl.stat().st_mtime < src.stat().st_mtime:
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-ss", str(start), "-i", str(src), "-vf",
                            f"tpad=start_mode=clone:start_duration={delay}", "-r", "30", "-c:v", "libx264", "-crf", "17",
                            "-pix_fmt", "yuv420p", "-an", str(dl)], check=True)
        src, start = dl, 0.0
    return fit_clip(src, dur, start)


def vs(name, x=40, y=96, w=1840, crop=None, start=0.0, delay=0.0, size=(1920, 1080), id="@p-v"):
    """A recording in a frame (a Visual Studio take by default): (Shot for marks, media function)."""
    crop = crop or VS_CROP
    s = Shot(id, raw(name + ".mp4", "clips"), x, y, w, crop=crop, size=size)

    def media(dur):
        p = fitted(name + ".mp4", dur, start, delay)
        s.path, s.src = p, f"assets/clips/{p.name}"
        return s.video(0, dur)
    return s, media


def still(id, name, x, y, w, crop=None):
    p = raw(name + ".png", "shots")
    return Shot(id, p, x, y, w, crop=crop, size=(1920, 1080) if DRY and not p.exists() else None)


def con(id, name, x, y, r0, r1, cols, scale=1.0):
    """Rows r0..r1 of a console still, `cols` columns wide, drawn at `scale` (1.0: one screen pixel per pixel)."""
    from PIL import Image
    im = Image.open(raw(name + ".png", "shots"))
    cw = min(CM * 2 + CW * cols, im.width)
    return Shot(id, A / "shots" / (name + ".png"), x, y, round(cw * scale) + 16, (0, CM + CH * r0, cw, CH * (r1 - r0 + 1)))


def cm(s, id, row, c0, n, rows=1):
    """A ring around console text: row (of the still), first column, number of columns."""
    x, y = s.pos(CM + CW * c0, CM + CH * row)
    w, h = round(CW * n * s.s), round(CH * rows * s.s)
    return (f'      <div id="{id}" class="{{p}}-mark" style="left: {x - 8}px; top: {y - 4}px; width: {w + 16}px; '
            f'height: {h + 8}px"></div>\n')


def doc(id, name, x, y, w, crop=None):
    return Shot(id, raw(name + ".png", "shots"), x, y, w, crop=crop)


def dm(s, id, name, phrase, k=0, part=None, pad=6):
    """A ring around a phrase of a docs still, where the browser itself said it was (ep11_docs.py rects)."""
    rects = json.load(open(RAW / (name + ".rects.json")))[phrase]
    if not rects:
        sys.exit(f"{name}: phrase not on the page: {phrase}")
    rs = rects if part is None else [rects[part]]
    x0 = min(r[0] for r in rs)
    y0 = min(r[1] for r in rs)
    x1 = max(r[0] + r[2] for r in rs)
    y1 = max(r[1] + r[3] for r in rs)
    return s.mark(id, x0, y0, x1 - x0, y1 - y0, pad)


def scene(sid, body, js, **kw):
    return Scene(sid, SAY[sid], body=body, js=js, **kw)


def code_take(sid, head, js="", extra="", delay=0.0, name=None):
    """A typing take: the heading tag and the recording (lab/shots/ep11v2/c_<sid>.mp4)."""
    _, m = vs(name or "c_" + sid, delay=delay)
    return scene(sid, tag("@p-h", 40, 22, head, 34) + extra, 'land("#@p-h", 0.3);\n' + js, media=m, early=False)


SIG23 = "F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 ?? ?? ?? ??"


def sig(id, x, y, text, fs=40, w=None):
    return term(id, x, y, w or 1760, [esc(text).replace("??", hi("??"))], fs=fs, lh=1.3)


def region_bands(x, y, w, h, regs, total, labels=True):
    """Regions as one bar, widths to scale; regs = (offset, size, label, kind)."""
    out, cx = "", x
    for i, (off, size, label, kind) in enumerate(regs):
        bw = max(round(w * size / total), 44)
        out += card(f"@p-r{i}", cx, y, bw, h, label if bw > 190 else "", 30, kind)
        if labels and (bw > 100 or i == 0):
            out += txt(f"@p-o{i}", cx, y + h + 16, f"+{off:X}", "m", fs=28, color=DIMC)
        cx += bw
    return out


FINDME_REGIONS = [(0x0, 0x1000, "ro", "soft"), (0x1000, 0x18000, "execute read: code", "on"),
                  (0x19000, 0xC000, "read only", "soft"), (0x25000, 0x2000, "rw", "soft"), (0x27000, 0x4000, "ro", "soft")]

# ---------------------------------------------------------------- scenes
scenes = []
S = scenes.append

# ================================================================ CARDS (scenes with no capture)
CARD = {}

CARD["hook"] = (
    txt("@p-t", 120, 60, "today, in Visual Studio, line by line", "h", fs=70)
    + card("@p-a", 120, 230, 520, 150, "text &rarr; bytes", 50, "soft")
    + card("@p-b", 700, 230, 520, 150, "which memory?", 50, "soft")
    + card("@p-c", 1280, 230, 520, 150, "search it", 50, "on")
    + txt("@p-al", 120, 400, '"F3 0F ?? C8"', "m", fs=38, color=DIMC)
    + txt("@p-bl", 700, 400, "ask Windows first", "m", fs=38, color=DIMC)
    + txt("@p-cl", 1280, 400, "exactly one result", "m", fs=38, color=DIMC)
    + txt("@p-e", 120, 600, 'and for every step: <span class="@p-acc">the page of the docs that told us</span>', "h", fs=54)
    + txt("@p-f", 120, 720, "learn.microsoft.com &nbsp; cppreference.com", "m", fs=44),
    """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<turn>>); blurIn("#@p-al", <<bytes>>);
    land("#@p-b", <<ask>>); blurIn("#@p-bl", <<windows>>);
    land("#@p-c", <<search#2>>); blurIn("#@p-cl", <<search#2+0.5>>);
    wipe("#@p-e", <<page>>, 0.6); blurIn("#@p-f", <<documentation>>);
""")

CARD["title"] = (
    txt("@p-s", 192, 250, "GAME HACKING FROM SCRATCH", "m", fs=64)
    + txt("@p-a", 192, 360, "Find Code by Its Bytes", "h", fs=124)
    + txt("@p-b", 192, 510, '<span class="@p-acc">From Your Own Program</span>', "h", fs=112)
    + tile("@p-e", 192, 760, 460, 130, "EPISODE 11", 60),
    """
    blurIn("#@p-s", <<game>>);
    wipe("#@p-a", <<find-0.3>>, 0.6);
    wipe("#@p-b", <<own-0.4>>, 0.6);
    land("#@p-e", <<episode>>);
""")

CARD["bytes"] = (
    txt("@p-t", 80, 40, "the bytes did not move", "h", fs=72)
    + txt("@p-l1", 80, 200, "build 1, +102A", "m", fs=36)
    + sig("@p-s1", 80, 250, "F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 2F 4B 02 00", fs=38)
    + txt("@p-l2", 80, 400, "build 2, +108A", "m", fs=36)
    + sig("@p-s2", 80, 450, "F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 CF 4A 02 00", fs=38)
    + txt("@p-l3", 80, 610, "episode 8's signature, 23 bytes", "m", fs=36)
    + sig("@p-s3", 80, 660, SIG23, fs=38)
    + txt("@p-e", 80, 830, "the last four: a distance to a global, different in each build", "m", fs=36, color=DIMC)
    + tag("@p-g", 1240, 60, "read from both findme.exe files", 28),
    """
    wipe("#@p-t", 0.3, 0.5); land("#@p-g", 0.8);
    blurIn("#@p-l1", 0.5); land("#@p-s1", 0.6, 1.02, 0.4);
    blurIn("#@p-l2", <<both-0.6>>); land("#@p-s2", <<both-0.5>>, 1.02, 0.4);
    blurIn("#@p-l3", <<twenty-three-0.4>>); land("#@p-s3", <<twenty-three>>, 1.02, 0.4);
    blurIn("#@p-e", <<distance>>);
""")

CARD["jobs"] = (
    txt("@p-t", 80, 40, "what Cheat Engine did for us", "h", fs=72)
    + card("@p-a", 80, 200, 840, 140, "text into bytes", 50, "soft") + txt("@p-al", 80, 360, '"F3 0F ?? C8" &rarr; F3 0F 00 C8 + a mask', "m", fs=34, color=DIMC)
    + card("@p-b", 1000, 200, 840, 140, "the module: where, how big", 44, "soft") + txt("@p-bl", 1000, 360, "base and size", "m", fs=34, color=DIMC)
    + card("@p-c", 80, 470, 840, 140, "read what can be read", 46, "soft") + txt("@p-cl", 80, 630, "and skip what cannot", "m", fs=34, color=DIMC)
    + card("@p-d", 1000, 470, 840, 140, "search: exactly one", 46, "on") + txt("@p-dl", 1000, 630, "or touch nothing", "m", fs=34, color=DIMC)
    + txt("@p-e", 80, 790, 'today: <span class="@p-acc">each of them is code we write</span>', "h", fs=56),
    """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<turn>>); blurIn("#@p-al", <<bytes>>);
    land("#@p-b", <<module>>); blurIn("#@p-bl", <<big>>);
    land("#@p-c", <<read>>); blurIn("#@p-cl", <<tripping>>);
    land("#@p-d", <<search>>); blurIn("#@p-dl", <<exactly>>);
    wipe("#@p-e", <<today>>, 0.6);
""")

CARD["parsecard"] = (
    txt("@p-t", 80, 40, "text in, bytes and a mask out", "h", fs=72)
    + sig("@p-s", 80, 180, '"F3 0F 5C C8 ?? ??"', fs=56, w=1000)
    + txt("@p-l1", 80, 380, "bytes", "m", fs=44)
    + cells("@p-x", 330, 350, ["F3", "0F", "5C", "C8", "00", "00"], size=150, gap=22, on=(4, 5))
    + txt("@p-l2", 80, 580, "mask", "m", fs=44)
    + cells("@p-y", 330, 550, ["x", "x", "x", "x", "?", "?"], size=150, gap=22, on=(4, 5))
    + txt("@p-e", 80, 760, 'x: must match &nbsp; ?: <span class="@p-acc">any byte matches here</span>', "h", fs=56)
    + txt("@p-f", 80, 870, "the 00 is a placeholder: the mask says it is never compared", "m", fs=34, color=DIMC),
    """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-s", <<text>>, 1.02, 0.4);
    blurIn("#@p-l1", <<word>>); each(".c-@p-x", <<word+0.4>>, 0.15);
    blurIn("#@p-f", <<placeholder>>);
    blurIn("#@p-l2", <<mask>>); each(".c-@p-y", <<mask+0.3>>, 0.15);
    wipe("#@p-e", <<x>>, 0.6);
""")

CARD["vector"] = (
    txt("@p-t", 80, 40, "why a vector, not an array", "h", fs=72)
    + card("@p-a", 80, 200, 820, 130, "uint8_t bytes[23];", 44, "soft")
    + txt("@p-al", 80, 350, "the size is fixed when you compile", "m", fs=36, color=DIMC)
    + card("@p-b", 1000, 200, 840, 130, "std::vector&lt;uint8_t&gt; bytes;", 40, "on")
    + txt("@p-bl", 1000, 350, "grows while the program runs", "m", fs=36)
    + cells("@p-x", 1000, 480, ["F3", "0F", "5C"], size=130, gap=18)
    + card("@p-c", 1460, 480, 380, 130, "push_back", 44, "on")
    + txt("@p-d", 1000, 680, "bytes.size() &rarr; 3", "m", fs=48)
    + txt("@p-e", 80, 480, "how many bytes?<br>only known once<br>the text is read", "m", fs=44),
    """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<array's>>); blurIn("#@p-al", <<compile>>);
    blurIn("#@p-e", <<know>>);
    land("#@p-b", <<grows>>); blurIn("#@p-bl", <<grows+0.3>>);
    each(".c-@p-x", <<push>>, 0.2); land("#@p-c", <<push>>);
    blurIn("#@p-d", <<size#2>>);
""")

CARD["readidea"] = (
    txt("@p-t", 80, 40, "one read for the whole module?", "h", fs=72)
    + txt("@p-l", 80, 200, "episode 2: memory is regions, each with a state and a protection", "m", fs=36, color=DIMC)
    + region_bands(80, 300, 1500, 130, FINDME_REGIONS, 0x2B000)
    + card("@p-f", 1600, 300, 240, 130, "?", 60, "")
    + txt("@p-fl", 1600, 450, "after the module", "m", fs=30, color=DIMC)
    + txt("@p-m", 80, 560, "findme.exe in memory: 2B000 bytes, 5 regions", "m", fs=40)
    + txt("@p-e", 80, 720, 'ask for <span class="@p-acc">one page more</span>, and watch', "h", fs=64),
    """
    wipe("#@p-t", 0.3, 0.5);
    blurIn("#@p-l", <<regions>>);
    each("#@p-r0, #@p-r1, #@p-r2, #@p-r3, #@p-r4", <<regions+0.2>>, 0.12);
    blurIn("#@p-o0, #@p-o1, #@p-o2, #@p-o3", <<protection>>);
    blurIn("#@p-m", <<module>>);
    land("#@p-f", <<alone>>); blurIn("#@p-fl", <<address>>);
    wipe("#@p-e", <<watch>>, 0.6);
""")

CARD["rule"] = (
    txt("@p-t", 80, 40, "the rule", "h", fs=80)
    + tile("@p-a", 80, 190, 1760, 170, "never read memory you have not asked about", 60)
    + card("@p-b", 80, 450, 560, 130, "VirtualQueryEx", 48, "soft") + txt("@p-bl", 80, 600, "where each region ends", "m", fs=36, color=DIMC)
    + card("@p-c", 680, 450, 560, 130, "readable?", 52, "soft") + txt("@p-cl", 680, 600, "committed, no NOACCESS, no GUARD", "m", fs=30, color=DIMC)
    + card("@p-d", 1280, 450, 560, 130, "one read each", 50, "on") + txt("@p-dl", 1280, 600, "the whole region at once", "m", fs=36, color=DIMC),
    """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<never>>, 1.05);
    land("#@p-b", <<ask>>); blurIn("#@p-bl", <<ends>>);
    land("#@p-c", <<only>>); blurIn("#@p-cl", <<read#3>>);
    land("#@p-d", <<single>>); blurIn("#@p-dl", <<call>>);
""")

CARD["bufwhy"] = (
    txt("@p-t", 80, 40, "why the buffer is a vector", "h", fs=72)
    + card("@p-a", 80, 210, 860, 130, "size: known only at run time", 42, "soft")
    + card("@p-b", 80, 400, 860, 130, "the game's code: 124000 hex", 42, "on")
    + txt("@p-bl", 80, 550, "= 1,196,032 bytes, over a megabyte", "m", fs=36)
    + card("@p-c", 1000, 210, 840, 130, "the stack: 1 MB", 48, "soft")
    + txt("@p-cl", 1000, 360, "a program from Visual Studio, by default", "m", fs=32, color=DIMC)
    + card("@p-d", 1000, 400, 840, 130, "a vector: on the heap", 46, "on")
    + txt("@p-e", 80, 720, "an array that big, inside a function, would not fit on the stack", "m", fs=38, color=DIMC),
    """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<known>>);
    land("#@p-b", <<code>>); blurIn("#@p-bl", <<megabyte>>);
    land("#@p-c", <<stack>>); blurIn("#@p-cl", <<default>>);
    blurIn("#@p-e", <<default+0.4>>);
    land("#@p-d", <<heap>>);
""")

CARD["gwhy"] = (
    txt("@p-t", 80, 40, "FF 08: 53 places", "h", fs=72)
    + card("@p-a", 80, 210, 820, 130, "Cheat Engine, episode 8: 53", 46, "soft")
    + card("@p-b", 1000, 210, 840, 130, "our scan, today: 53", 50, "on")
    + txt("@p-bl", 1000, 360, "44 in the code, 9 read only", "m", fs=38)
    + txt("@p-c", 80, 520, "only one of them is the dec we want", "m", fs=44)
    + tile("@p-e", 80, 730, 1760, 150, "two bytes are not a signature", 64),
    """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<fifty-three>>); land("#@p-b", <<too>>); blurIn("#@p-bl", <<places>>);
    blurIn("#@p-c", <<only>>);
    land("#@p-e", <<signature>>, 1.05);
""")

CARD["recap"] = (
    txt("@p-t", 190, 50, "how to do it yourself", "h", fs=84)
    + card("@p-a", 190, 220, 110, 110, "1", 56, "on") + txt("@p-al", 340, 240, "search the function's name on Microsoft Learn", "m", fs=44)
    + card("@p-b", 190, 370, 110, 110, "2", 56, "on") + txt("@p-bl", 340, 390, "Syntax: which parameters go [in], which [out]", "m", fs=44)
    + card("@p-c", 190, 520, 110, 110, "3", 56, "on") + txt("@p-cl", 340, 540, "Return value: what failure looks like", "m", fs=44)
    + txt("@p-cl2", 340, 600, "then GetLastError says why", "m", fs=36, color=DIMC)
    + card("@p-d", 190, 670, 110, 110, "4", 56, "on") + txt("@p-dl", 340, 690, "Remarks: what the function really does", "m", fs=44),
    """
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-a", <<search>>); blurIn("#@p-al", <<learn>>);
    land("#@p-b", <<syntax>>); blurIn("#@p-bl", <<parameters>>);
    land("#@p-c", <<return>>); blurIn("#@p-cl", <<failure>>); blurIn("#@p-cl2", <<get>>);
    land("#@p-d", <<remarks>>); blurIn("#@p-dl", <<remarks+0.3>>);
""")

CARD["recap2"] = (
    txt("@p-t", 190, 50, "how to do it yourself", "h", fs=84)
    + card("@p-a", 190, 220, 110, 110, "5", 56, "on") + txt("@p-al", 340, 240, "Requirements: the header, the library", "m", fs=44)
    + card("@p-b", 190, 370, 110, 110, "6", 56, "on") + txt("@p-bl", 340, 390, "std:: on cppreference: the header is at the top", "m", fs=44)
    + card("@p-c", 190, 520, 110, 110, "7", 56, "on") + txt("@p-cl", 340, 540, "a failed build: read the first error first", "m", fs=44)
    + card("@p-d", 190, 670, 110, 110, "8", 56, "on") + txt("@p-dl", 340, 690, "never read memory you have not asked about", "m", fs=44),
    """
    wipe("#@p-t", 0.3, 0.6);
    land("#@p-a", <<header>>); blurIn("#@p-al", <<requirements>>);
    land("#@p-b", <<standard>>); blurIn("#@p-bl", <<cppreference>>);
    land("#@p-c", <<first>>); blurIn("#@p-cl", <<error>>);
    land("#@p-d", <<never>>); blurIn("#@p-dl", <<asked>>);
""")

CARD["practice"] = (
    txt("@p-t", 80, 40, "practice, level 1", "h", fs=84)
    + card("@p-a", 80, 220, 1760, 140, "an empty project: write the scanner again", 50, "soft")
    + txt("@p-b", 80, 400, "only the docs open: Microsoft Learn, cppreference", "m", fs=40)
    + txt("@p-c", 80, 470, "lab/trainer.cpp (link in the description) is the answer key,", "m", fs=40)
    + txt("@p-c2", 80, 530, '<span class="@p-acc">not the starting point</span>', "m", fs=40)
    + tag("@p-g", 80, 700, "findme.cpp, trainer.cpp, build.bat, solutions/: links in the description", 30),
    """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<empty>>); blurIn("#@p-b", <<docs>>);
    blurIn("#@p-c", <<lab>>); blurIn("#@p-c2", <<starting>>); land("#@p-g", <<description>>);
""")

CARD["practice2"] = (
    txt("@p-t", 80, 40, "practice, level 2", "h", fs=84)
    + card("@p-a", 80, 220, 1760, 140, "scan the whole process, not only the module", 50, "soft")
    + txt("@p-b", 80, 400, "where does an application's memory start, and end?", "m", fs=40)
    + card("@p-c", 80, 500, 840, 120, "GetSystemInfo", 50, "on")
    + txt("@p-cl", 960, 520, "a page this episode did not read:<br>its syntax, its structure, its header", "m", fs=34, color=DIMC)
    + tag("@p-g", 80, 700, "my answer: lab/solutions/scan_all.cpp", 30),
    """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<whole>>); blurIn("#@p-b", <<start>>);
    land("#@p-c", <<system>>); blurIn("#@p-cl", <<structure>>); land("#@p-g", <<solutions>>);
""")

CARD["practice3"] = (
    txt("@p-t", 80, 40, "practice, level 3", "h", fs=84)
    + card("@p-a", 80, 220, 1760, 140, "the subss of sprint(): exactly 1, in build 1 and build 2", 46, "soft")
    + txt("@p-b", 80, 410, 'trainer.exe findme.exe "<span class="@p-acc">your bytes</span>"', "m", fs=44)
    + txt("@p-b2", 80, 480, "a second word: it scans, and patches nothing", "m", fs=36, color=DIMC)
    + txt("@p-c", 80, 600, "check it: findme.exe answer", "m", fs=44),
    """
    wipe("#@p-t", 0.3, 0.5);
    land("#@p-a", <<sprint>>); blurIn("#@p-b", <<second>>); blurIn("#@p-b2", <<scans>>);
    blurIn("#@p-c", <<answer>>);
""")

CARD["next"] = (
    txt("@p-s", 192, 110, "WHAT COMES NEXT", "m", fs=64)
    + txt("@p-a", 192, 210, "A Trainer Worth Keeping", "h", fs=100)
    + card("@p-x", 192, 400, 760, 120, "restores only on End", 46, "soft")
    + card("@p-y", 992, 400, 760, 120, "closed: the patch stays", 44, "on")
    + txt("@p-q", 192, 640, "Which byte of a signature would you", "m", fs=46)
    + txt("@p-q2", 192, 710, "turn into a wildcard first, and why?", "m", fs=46)
    + txt("@p-q3", 192, 790, '<span class="@p-acc">Tell me in the comments.</span>', "m", fs=46),
    """
    blurIn("#@p-s", 0.3);
    land("#@p-x", <<only>>); land("#@p-y", <<stays>>);
    wipe("#@p-a", <<twelve>>, 0.6);
    blurIn("#@p-q", <<byte-0.2>>); blurIn("#@p-q2", <<wildcard>>); blurIn("#@p-q3", <<tell-0.2>>);
""")

# ================================================================ CAPTURE SCENES
CAP = {}


# ---- docs: a still of the real page, one at a time, rings where the browser said each phrase is
def boxes(name):
    return {k: (min(r[0] for r in v), min(r[1] for r in v), max(r[0] + r[2] for r in v) - min(r[0] for r in v),
                max(r[1] + r[3] for r in v) - min(r[1] for r in v))
            for k, v in json.load(open(RAW / (name + ".rects.json"))).items() if v}


def page(head, items, x=160, y=118, w=1600, h=620, extra="", extra_js=""):
    """items: (still, appear word or None, [(phrase or (x, y, w, h), word), ...]). Learn pages are cropped to their
    article column, cppreference pages to their text. The crop of each still holds all its rings."""
    body, js = tag("@p-h", 40, 22, head, 34) + extra, 'land("#@p-h", 0.3);\n' + extra_js
    for n, (name, at, marks) in enumerate(items):
        bx = boxes(name) if (RAW / (name + ".rects.json")).exists() else {}
        rects = [bx[m] if isinstance(m, str) else m for m, _ in marks]
        cx, cw = (430, 1080) if name.startswith(("d_vq", "d_mbi", "d_modentry", "d_rpm", "d_prot")) else (360, 1200)
        if name == "d_vq_search":
            cx = 630
        if rects:
            top = min(r[1] for r in rects)
            bot = max(r[1] + r[3] for r in rects)
            cy, ch = para_crop(name, cx, cw, top, bot, h)
            assert top >= cy and bot <= cy + ch, (name, top, bot)
        else:
            cy, ch = 0, h
        sid = f"@p-d{n}"
        s = Shot(sid, raw(name + ".png", "shots"), x, y, w, crop=(cx, cy, cw, ch))
        body += s.html()
        js += f'land("#{sid}", {at or "0.3"}, 1.02, 0.35);\n' if n == 0 or at is None else f'blurIn("#{sid}", {at}, 0.3);\n'
        for k, ((m, word), r) in enumerate(zip(marks, rects)):
            mid = f"@p-d{n}m{k}"
            body += s.mark(mid, *r, pad=6)
            js += f'land("#{mid}", {word}, 1.1);\n'
            if k:                         # one box at a time: rows are closer together than a box is tall
                js += f'blurOut("#@p-d{n}m{k - 1}", {word}, 0.2);\n'
    return body, js


def para_crop(name, cx, cw, top, bot, h):
    """The rows of a docs still to show: the crop starts at the paragraph that holds the first highlighted phrase
    (a blank gap of 14 px or more above it; a line start if the paragraph does not fit) and ends on a blank row,
    so no sliver of a line above or below is ever cut (ep10 review). Returns (crop top, crop height)."""
    from PIL import Image
    im = Image.open(RAW / (name + ".png")).convert("L")
    W, H = im.size
    px = im.load()
    blank = []
    for yy in range(H):
        row = [px[xx, yy] for xx in range(cx, min(W, cx + cw), 3)]
        blank.append(max(row) - min(row) < 24)

    def starts(gap):
        out = []
        for yy in range(gap, H):
            if not blank[yy] and all(blank[yy - g] for g in range(1, gap + 1)):
                out.append(yy)
        return out
    for gap in (14, 4):
        c = [yy for yy in starts(gap) if yy <= top and yy - 6 + h >= bot + 6]
        if c:
            cy = max(0, max(c) - 6)
            break
    else:
        cy = max(0, min(H - h, round((top + bot) / 2 - h / 2)))
    end = min(H, cy + h)
    while end > bot + 6 and not blank[end - 1]:
        end -= 1
    return cy, end - cy


def docs(sid, head, items, **kw):
    body, js = page(head, items, **kw)
    CAP[sid] = lambda: scene(sid, body, js, early=False)


docs("stouldoc", "cppreference.com: std::stoul", [
    ("d_stoul", None, [("Defined in header", "<<library>>")]),
    ("d_stoul_params", "<<takes>>", [("the string to convert", "<<string>>"),
                                     ("address of an integer to store the number of characters processed", "<<pointer>>"),
                                     ("the number base", "<<base>>")]),
], extra=card("@p-x", 160, 860, 1600, 120, 'std::stoul(L"C8", &amp;used, 16) &rarr; 200, used = 2', 46, "on"),
    extra_js='land("#@p-x", <<sixteen>>);')

docs("strdoc", "cppreference.com: std::basic_string", [
    ("d_string", None, [("Defined in header", "<<top>>")]),
    ("d_string_w", "<<basic-0.2>>", [((392, 504, 232, 28), "<<defined>>"), ((390, 594, 624, 32), "<<wstring#2>>")]),
])

docs("vecdoc", "cppreference.com: std::vector", [
    ("d_vector", None, [("Defined in header", "<<header>>"), ("The elements are stored contiguously", "<<contiguously>>")]),
])

docs("modentry", "learn.microsoft.com: MODULEENTRY32W structure", [
    ("d_modentry", None, [("BYTE    *modBaseAddr;", "<<addr>>"), ("DWORD   modBaseSize;", "<<rows>>")]),
    ("d_modentry_members", "<<size#2-0.3>>", [("The size of the module, in bytes.", "<<bytes>>")]),
])

docs("rpmdoc", "learn.microsoft.com: ReadProcessMemory function", [
    ("d_rpm_ret", None, [("The function fails if the requested read operation crosses into an area of the process that is inaccessible.", "<<fails>>")]),
    ("d_rpm_param", "<<last>>", [("[out] lpNumberOfBytesRead", "<<out>>"),
                                 ("A pointer to a variable that receives the number of bytes transferred into the specified buffer.", "<<transferred>>")]),
])

docs("vqsyntax", "learn.microsoft.com: search for the function's name", [
    ("d_vq_search", None, [((652, 117, 858, 62), "<<search>>"),
                           ("VirtualQueryEx function (memoryapi.h) - Win32 apps", "<<open>>")]),
    ("d_vq_syntax", "<<syntax-0.3>>", [("[in]           HANDLE                    hProcess,", "<<handle>>"),
                           ("[in, optional] LPCVOID                   lpAddress,", "<<address>>"),
                           ("[out]          PMEMORY_BASIC_INFORMATION lpBuffer,", "<<out>>"),
                           ("[in]           SIZE_T                    dwLength", "<<size>>")]),
])

docs("vqparams", "learn.microsoft.com: VirtualQueryEx, Parameters", [
    ("d_vq_params", None, [("The handle must have been opened with the PROCESS_QUERY_INFORMATION access right", "<<query>>"),
                           ("This value is rounded down to the next page boundary.", "<<rounded>>")]),
])

docs("vqreturn", "learn.microsoft.com: VirtualQueryEx, Return value", [
    ("d_vq_ret", None, [("The return value is the actual number of bytes returned in the information buffer.", "<<number>>"),
                        ("If the function fails, the return value is zero.", "<<zero>>")]),
])

docs("vqremarks", "learn.microsoft.com: VirtualQueryEx, Remarks", [
    ("d_vq_remarks", None, [("provides information about a region of consecutive pages beginning at a specified address that share the following attributes:", "<<region>>"),
                            ("The function returns the attributes and the size of the region of pages with matching attributes, in bytes.", "<<big>>")]),
], x=330, w=1260, h=730)

docs("vqreq", "learn.microsoft.com: VirtualQueryEx, Requirements", [
    ("d_vq_req", None, [("memoryapi.h (include Windows.h, Memoryapi.h)", "<<header>>"), ("onecore.lib", "<<onecore>>"),
                        ("Kernel32.dll", "<<kernel>>")]),
])

docs("mbidoc", "learn.microsoft.com: MEMORY_BASIC_INFORMATION structure", [
    ("d_mbi", None, [("PVOID  BaseAddress;", "<<base>>"), ("SIZE_T RegionSize;", "<<region>>"), ("DWORD  State;", "<<state>>"),
                     ("DWORD  Protect;", "<<protect>>")]),
])

docs("protdoc", "learn.microsoft.com: Memory Protection Constants", [
    ("d_prot_ro", None, [("PAGE_READONLY", "<<two>>")]),
    ("d_prot", "<<twenty-0.3>>", [("PAGE_EXECUTE_READ", "<<twenty>>")]),
    ("d_prot_ro", "<<four-0.3>>", [("Enables read-only or read/write access to the committed region of pages.", "<<four>>"),
                                   ("PAGE_NOACCESS", "<<no>>"), ("Disables all access to the committed region of pages.", "<<disables>>")]),
    ("d_prot_guard", "<<guard-0.3>>", [("PAGE_GUARD", "<<guard>>"), ("Guard pages thus act as a one-time access alarm.", "<<alarm>>")]),
])


# ---- console stills: the still, its text (ep11_vs.conshot), rings found by text
class Con:
    def __init__(self, id, name, x, y, maxw=1760, maxh=880, r0=None, r1=None, scale=None):
        self.name = name
        p = RAW / (name + ".txt")
        if DRY and not p.exists():
            self.rows, self.meta = [""] * 30, {"rows": 30, "cols": 64, "w": 896, "h": 840}
        else:
            self.rows = p.read_text(encoding="utf-8").split("\n")[:-1]
            self.meta = json.load(open(RAW / (name + ".json")))
        self.cw = self.meta["w"] / self.meta["cols"]
        self.ch = self.meta["h"] / self.meta["rows"]
        used = [i for i, r in enumerate(self.rows) if r.strip()] or [0]
        self.r0 = used[0] if r0 is None else r0
        self.r1 = used[-1] if r1 is None else r1
        cols = max(len(r) for r in self.rows[self.r0:self.r1 + 1]) + 1
        cw = min(round(cols * self.cw) + 12, self.meta["w"])
        chh = round((self.r1 - self.r0 + 1) * self.ch) + 8
        sc = scale or min(1.4, (maxw - 16) / cw, (maxh - 16) / chh)
        self.shot = Shot(id, raw(name + ".png", "shots"), x, y, round(cw * sc) + 16,
                         crop=(0, max(0, round(self.r0 * self.ch) - 4), cw, chh), size=(self.meta["w"], self.meta["h"]))

    def html(self):
        return self.shot.html()

    def find(self, text, k=0):
        hits = [(i, r.index(text)) for i, r in enumerate(self.rows) if text in r]
        if len(hits) <= k:
            if DRY:
                return 0, 0
            sys.exit(f"{self.name}: no '{text}' (occurrence {k}) in the console text")
        return hits[k]

    def mark(self, id, text, k=0, rows=1, n=None):
        r, c = self.find(text, k)
        s = self.shot
        x, y = s.pos(c * self.cw, r * self.ch)
        w, h = round((n or len(text)) * self.cw * s.s), round(rows * self.ch * s.s)
        return (f'      <div id="{id}" class="{{p}}-mark" style="left: {x - 8}px; top: {y - 4}px; width: {w + 16}px; '
                f'height: {h + 8}px"></div>\n')


def console(sid, head, stills, extra="", extra_js="", x=80, y=110, **kw):
    """stills: (name, appear word or None, [(text, word) or (text, word, k)]). One console still at a time."""
    def make_scene():
        body, js = tag("@p-h", 40, 22, head, 34) + extra, 'land("#@p-h", 0.3);\n' + extra_js
        for n, (name, at, marks) in enumerate(stills):
            c = Con(f"@p-c{n}", name, x, y, **kw)
            body += c.html()
            js += (f'land("#@p-c{n}", {at or "0.3"}, 1.02, 0.35);\n' if n == 0 or at is None
                   else f'blurIn("#@p-c{n}", {at}, 0.3);\n')
            for k, m in enumerate(marks):
                text, word, occ = (m + (0,))[:3]
                body += c.mark(f"@p-c{n}m{k}", text, occ)
                js += f'land("#@p-c{n}m{k}", {word}, 1.1);\n'
        return scene(sid, body, js, early=False)
    CAP[sid] = make_scene


# ---- two windows recorded in one rectangle: each shown as its own crop of the same clip
def pair(name, left, right, start=0.0, lx=60, rx=None, y=150, lw=None, rw=None):
    """left/right: keys of RAW/<name>.rects.json ("findme", "game", "trainer"); each crop is that window's client area."""
    p = RAW / (name + ".rects.json")
    R = json.load(open(p)) if p.exists() else {"rec": [0, 0, 1920, 1080], left: [0, 0, 900, 300], right: [900, 0, 900, 800]}
    rx0, ry0, RW, RH = R["rec"]
    shots, medias = [], []
    for key, x, w in ((left, lx, lw), (right, rx, rw)):
        cx, cy, cw, ch = R[key]
        crop = (cx - rx0, cy - ry0, cw, ch)
        s, m = vs(name, x=x, y=y, w=w, crop=crop, start=start, size=(RW, RH), id=f"@p-{key[0]}")
        shots.append(s)
        medias.append(m)
    return shots, (lambda dur: "".join(m(dur) for m in medias))


def steps_at(name, what, k=0):
    """When the k-th step `what` started in a recording (its .steps.txt)."""
    p = RAW / (name + ".steps.txt")
    if not p.exists():
        return 0.0
    hits = [float(ln.split()[0]) for ln in p.read_text().splitlines() if ln.split()[1:2] == [what]]
    return hits[k] if len(hits) > k else 0.0


# ---- Visual Studio takes
TAKES = {
    "open": "Visual Studio 2026: episode 10's trainer",
    "oldline": "out: the addresses we typed in",
    "table": "a table: what the code looks like",
    "uint8": "uint8_t: exactly one byte",
    "rows": "one row per program",
    "argv": "the row for the program we name",
    "usage": "until the scan exists: code = 0",
    "parsehead": "parse_signature: text in, bytes and mask out",
    "split": "one word at a time",
    "wild": "?? : any byte",
    "stoulcode": "two hex digits: std::stoul",
    "stoulcheck": "not exactly one byte? say so",
    "includes": "the two headers, and build again",
    "useparse": "main: parse, and print what came out",
    "sizecode": "module_base: the size too",
    "readcode": "the experiment: the module + one page",
    "querycode": "VirtualQueryEx, and the right it needs",
    "delexp": "the experiment goes",
    "scanhead": "scan(): from start to end",
    "scanloop": "one region at a time",
    "regionend": "where the region ends",
    "scancall": "main: scan the module",
    "readable": "readable regions only",
    "buf": "the whole region, one read",
    "loops": "every start, every byte",
    "loopcard": "x: compare.  ?: skip",
    "pushfound": "a match: its address",
    "listcode": "main: what scan found",
    "onecode": "exactly one, or nothing",
    "onecode2": "patch what was found",
    "wcode": "write_code: n bytes",
}
for _sid, _head in TAKES.items():
    CAP[_sid] = (lambda a, b: (lambda: code_take(a, b)))(_sid, _head)

# stoul's Exceptions first, then the typing
_exc = Shot("@p-x", raw("d_stoul_exc.png", "shots"), 160, 118, 1600, crop=(360, 290, 1200, 140))
CAP["stoulexc"] = lambda: code_take(
    "stoulexc", "cppreference.com: std::stoul, Exceptions",
    extra=_exc.html() + _exc.mark("@p-xm", *boxes("d_stoul_exc")["if no conversion could be performed"], pad=6)
    if (RAW / "d_stoul_exc.rects.json").exists() else _exc.html(),
    js='land("#@p-x", 0.3, 1.02, 0.35); land("#@p-xm", <<conversion>>, 1.1); blurOut("#@p-x, #@p-xm", <<try-0.4>>, 0.3);',
    delay=7.5)

def _builderr():
    s, m = vs("b_err")
    body = (tag("@p-h", 40, 22, "Build: it fails. The Output window: the first error", 34)
            + s.mark("@p-m", 24, 930, 715, 20, 6)    # the selected line, measured on lab/shots/ep11v2/b_err.png
            + card("@p-e", 160, 300, 1600, 110, "error C2039: 'wstring': is not a member of 'std'", 44, "on"))
    js = 'land("#@p-h", 0.3); land("#@p-m", <<printed>>, 1.1); land("#@p-e", <<wstring>>);'
    return scene("builderr", body, js, media=m, early=False)


CAP["builderr"] = _builderr

CAP["noaddr"] = lambda: scene("noaddr", tag("@p-h", 40, 22, "the table: no address in it", 34)
                              + still("@p-s", "v_noaddr", 40, 96, 1840, crop=VS_CROP).html()
                              + card("@p-a", 160, 880, 760, 110, "code moved: found again", 42, "soft")
                              + card("@p-b", 1000, 880, 760, 110, "bytes changed: 0, no patch", 42, "on"),
                              'land("#@p-h", 0.3); land("#@p-s", 0.3, 1.02, 0.35); land("#@p-a", <<moves>>); land("#@p-b", <<zero>>);',
                              early=False)

# ---- consoles
console("run0", "x64\\Debug: trainer.exe, for real", [
    ("r0_2", None, [("usage: trainer.exe", "<<arguments>>"), ("no signature for target.exe", "<<know>>")])])
console("run1", "trainer.exe findme.exe: the parsed signature", [
    ("r1_1", None, [("F3 0F 5C C8", "<<twenty-three>>"), ("00 00 00 00", "<<zeros>>"), ("????", "<<question>>"),
                    ("findme.exe is not running", "<<running>>")])])
console("run1b", "three mistakes, on purpose", [
    ("r1b_3", None, [("not a byte: 0G", "<<g>>"), ("not a byte: ZZ", "<<threw>>"), ("not a byte: 0F5C", "<<either>>")])])
console("run2", "findme.exe build 1 is running", [
    ("r2_1", None, [("is loaded at", "<<address>>"), ("size 2B000", "<<spans>>")])])
console("readrun", "one read: the module and one page more", [
    ("rr_1", None, [("error 299", "<<nine#2>>"), ("got 2B000", "<<got>>")])])
console("regionrun", "the module's regions", [
    ("rg_1", None, [("+0 ", "<<five>>", 0), ("state  1000", "<<thousand#1>>"), ("protect  20", "<<twenty>>")])])
console("runfull", "episode 8's full signature", [
    ("rf_1", None, [("1 found", "<<execute>>"), ("found at +102A", "<<result>>")])])
console("gtwo", "ac_client.exe, only FF 08", [
    ("g2_1", None, [("44 found", "<<forty-four>>"), ("9 found", "<<nine>>"),
                    ("53 results, not exactly one", "<<patched>>")])])
console("gscan", "ac_client.exe, all six bytes", [
    ("g6_1", None, [("size 1B9000", "<<thousand>>"), ("+1A5000", "<<sharing>>"), ("exactly one: +C73EF", "<<result>>")])])


def _runshort():
    body = tag("@p-h", 40, 22, "your own signature: 4 bytes, 2 wildcards", 34)
    c = Con("@p-c0", "rs_1", 60, 110, maxw=1100)
    a = Con("@p-c1", "fa_1", 1200, 560, maxw=660)
    body += c.html() + c.mark("@p-m1", "found at +102A") + c.mark("@p-m2", "found at +107A") + a.html()
    body += a.mark("@p-m3", "sprint")
    js = """land("#@p-h", 0.3); land("#@p-c0", 0.3, 1.02, 0.35);
    land("#@p-m1", <<zero#1>>, 1.1); land("#@p-m2", <<seven>>, 1.1);
    land("#@p-c1", <<answer>>, 1.02, 0.35); land("#@p-m3", <<sprint>>, 1.1);"""
    return scene("runshort", body, js, early=False)


CAP["runshort"] = _runshort


def _queryrun():
    body = tag("@p-h", 40, 22, "what is after the module?", 34)
    c = Con("@p-c0", "rq_1", 60, 110, maxw=1000)
    if not DRY:                       # only the last lines: the wrapped error line made the whole console too small to read
        r0, r1 = c.find("asked for")[0], c.find("after the module")[0]
        c = Con("@p-c0", "rq_1", 60, 110, maxw=900, r0=r0, r1=r1)
    body += c.html() + c.mark("@p-m1", "state 10000")
    b = boxes("d_mbi_state") if (RAW / "d_mbi_state.rects.json").exists() else {}
    d = Shot("@p-d", raw("d_mbi_state.png", "shots"), 60, 330, 1800, crop=(430, 360, 1080, 184))   # ends above the next line
    body += d.html()
    if b:
        body += d.mark("@p-m2", *b["MEM_FREE"], pad=6) + d.mark("@p-m3", *b["Indicates free pages not accessible to the calling process and available to be allocated."], pad=6)
    js = """land("#@p-h", 0.3); land("#@p-c0", 0.3, 1.02, 0.35); land("#@p-m1", <<state>>, 1.1);
    land("#@p-d", <<table>>, 1.02, 0.35); land("#@p-m2", <<free>>, 1.1); land("#@p-m3", <<accessible>>, 1.1);"""
    return scene("queryrun", body, js, early=False)


CAP["queryrun"] = _queryrun



def _moved():
    body = (txt("@p-t", 80, 40, "an address belongs to one build", "h", fs=66)
            + card("@p-a", 80, 190, 820, 120, "episode 10: +C73EF, typed in", 44, "soft"))
    c = Con("@p-c0", "fa_2", 80, 380, maxw=1760, maxh=560)
    body += c.html() + c.mark("@p-m1", "findme.exe+102A") + c.mark("@p-m2", "findme.exe+108A")
    js = """wipe("#@p-t", 0.3, 0.5); land("#@p-a", <<typed>>);
    land("#@p-c0", <<find>>, 1.02, 0.35); land("#@p-m1", <<zero#1>>, 1.1); land("#@p-m2", <<moved>>, 1.1);"""
    return scene("moved", body, js, early=False)


CAP["moved"] = _moved

# ---- findme.exe and the trainer, recorded together
def _fm(sid, rec, start_step=None, head="", js=""):
    def make():
        st = steps_at(rec, start_step) - 0.6 if start_step else 0.0
        (f, k), media = pair(rec, "findme", "trainer", start=max(0.0, st), lx=60, rx=900, y=150, lw=800, rw=980)
        return scene(sid, tag("@p-h", 40, 22, head, 34), 'land("#@p-h", 0.3);\n' + js, media=media, early=False)
    CAP[sid] = make


_fm("fb1", "fb1", None, "findme.exe build 1: F8, then H, H")
_fm("fb1e", "fb1", "END", "End: the bytes go back")
_fm("fb2", "fb2", None, "findme.exe build 2: the same trainer.exe")
_fm("fb2e", "fb2", "END", "End, in build 2")


# ---- the game and the trainer, recorded together
def _game(sid, start_step=None, k=0, head="", js=""):
    def make():
        st = steps_at("gplay", start_step, k) - 0.6 if start_step else 0.0
        (g, t), media = pair("gplay", "game", "trainer", start=max(0.0, st), lx=30, rx=1210, y=130, lw=1160, rw=680)
        return scene(sid, tag("@p-h", 40, 22, head, 34), 'land("#@p-h", 0.3);\n' + js, media=media, early=False)
    CAP[sid] = make


_game("cold", "hot:F8", 0, "AssaultCube 1.3.0.2, offline: the trainer was given six bytes")
_game("gpatch", "hot:F8", 0, "F8: two NOPs where the scan found the code")
_game("gend", "hot:END", 0, "End: FF 08 back")


# ================================================================ the order of the video
def make():
    out = []
    for sid, _ in N:
        if sid in CARD:
            body, js = CARD[sid]
            out.append(scene(sid, body, js))
        elif sid in CAP:
            out.append(CAP[sid]())
        else:
            sys.exit(f"scene {sid}: no layout")
    return out


def dry():
    """Every scene is laid out and every <<word>> is checked against the voiced narration; nothing is written."""
    import re
    bad = 0
    for i, sc in enumerate(make(), 1):
        wj = json.load(open(A / "voice" / f"{i:02d}.words.json"))
        words = [re.sub(r"[^a-z0-9'-]", "", (w[0] if isinstance(w, list) else w["word"]).lower())
                 for w in (wj["words"] if isinstance(wj, dict) else wj)]
        for m in re.finditer(r"<<(.+?)>>", sc.js):
            mm = re.match(r"^(.+?)(?:#(\d+))?([+-]\d+(?:\.\d+)?)?$", m.group(1))
            w, k = re.sub(r"[^a-z0-9'-]", "", mm.group(1).lower()), int(mm.group(2) or 1)
            if w in ("end", "dur"):
                continue
            hits = [x for x in words if x == w] or [x for x in words if x.startswith(w)]
            if len(hits) < k:
                bad += 1
                print(f"{sc.sid}: <<{m.group(1)}>> not spoken: {' '.join(words)}")
    print("dry run:", len(N), "scenes,", bad, "bad anchors")


if __name__ == "__main__":
    if DRY:
        dry()
    else:
        build(__file__, make(), "Game Hacking from Scratch 11: Find Code by Its Bytes From Your Own Program")
