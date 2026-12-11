"""Build the English course site for "Game Hacking from Scratch" into site/.

Everything on the site comes from the episodes themselves:
  videos/epNN-*/YOUTUBE.md   title, summary, what you learn, practice, tools, the rule, chapters
  videos/epNN-*/SCRIPT.md    duration
  videos/epNN-*/lab/         practice files (only files tracked by git, so every link works)
  videos/epNN-*/thumbnail.png
  site/_course/notes/epNN.md written lesson notes
  videos/EPISODES.md         the season table (episodes not made yet show as "coming soon")
  D:/AI/studio/autopilot/queue.json   YouTube link + publish time (copied into the pages at build time)
  site/_course/site.json     site settings (an optional paid offer, links)

Run:  python site/_course/build_site.py        (needs: pip install markdown pygments pillow)
"""
import html
import json
import re
import shutil
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import markdown
from PIL import Image
from pygments.formatters import HtmlFormatter
from pygments import highlight
from pygments.lexers import get_lexer_for_filename, TextLexer

HERE = Path(__file__).resolve().parent
SITE = HERE.parent
REPO = SITE.parent
VIDEOS = REPO / "videos"
QUEUE = Path(r"D:\AI\studio\autopilot\queue.json")
CFG = json.loads((HERE / "site.json").read_text(encoding="utf-8"))
GH = "https://github.com/strimpel1/gh-remake"
BASE_URL = CFG["base_url"].rstrip("/") + "/"
CHANNEL = CFG["channel_url"]
PLAYLIST = CFG.get("playlist_url") or CHANNEL
COURSE = "Game Hacking from Scratch"

ARCS = [
    dict(n=1, name="Foundations", tag="Bytes, memory and assembly", eps=range(1, 5),
         blurb="How a game keeps its numbers: bits, bytes and data types, virtual memory and pointers, "
               "one line of assembly, and what is inside an EXE."),
    dict(n=2, name="Cheat Engine", tag="Scan, point, patch", eps=range(5, 9),
         blurb="Find a value in a running game, follow it to a pointer that survives a restart, change the "
               "game's code instead of its values, and write scripts that survive an update."),
    dict(n=3, name="Your Own Trainer", tag="C++ and the Windows API", eps=range(9, 15),
         blurb="Everything Cheat Engine did for us, written in C++: read and write another program's memory, "
               "scan for code by its bytes, and build a trainer that is safe to leave running."),
    dict(n=4, name="Reverse Engineering Tools", tag="Planned next", eps=range(0),
         blurb="Debuggers, disassemblers and rebuilding a game's classes, on our own programs and the same "
               "open-source game. In production."),
]

ICON = {
    "play": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M8 5.5v13l11-6.5z" fill="currentColor"/></svg>',
    "check": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.2 4.2L19 7" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "clock": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="8.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 7.5V12l3 2" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    "cal": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="3.5" y="5" width="17" height="15" rx="2.5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M3.5 10h17M8 3v4M16 3v4" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>',
    "code": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M9 7l-5 5 5 5M15 7l5 5-5 5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "file": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3h8l5 5v13H6z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M14 3v5h5" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
    "ext": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "yt": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M21.6 7.2a2.7 2.7 0 0 0-1.9-1.9C18 4.8 12 4.8 12 4.8s-6 0-7.7.5a2.7 2.7 0 0 0-1.9 1.9C2 8.9 2 12 2 12s0 3.1.4 4.8a2.7 2.7 0 0 0 1.9 1.9c1.7.5 7.7.5 7.7.5s6 0 7.7-.5a2.7 2.7 0 0 0 1.9-1.9c.4-1.7.4-4.8.4-4.8s0-3.1-.4-4.8z" fill="currentColor"/><path d="M10 15.2V8.8l5.2 3.2z" fill="#06191b"/></svg>',
    "shield": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 3l7.5 3v5.5c0 4.6-3.2 8.2-7.5 9.5-4.3-1.3-7.5-4.9-7.5-9.5V6z" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/><path d="M8.5 12l2.5 2.5 4.5-5" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "search": '<svg viewBox="0 0 24 24" aria-hidden="true"><circle cx="11" cy="11" r="6.5" fill="none" stroke="currentColor" stroke-width="2.2"/><path d="M16 16l4.5 4.5" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
    "arrow": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "back": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19 12H5M11 6l-6 6 6 6" fill="none" stroke="currentColor" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"/></svg>',
    "lock": '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="5" y="10.5" width="14" height="10" rx="2" fill="none" stroke="currentColor" stroke-width="2"/><path d="M8.5 10.5V8a3.5 3.5 0 0 1 7 0v2.5" fill="none" stroke="currentColor" stroke-width="2"/></svg>',
    "menu": '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16" stroke="currentColor" stroke-width="2.2" stroke-linecap="round"/></svg>',
}

e = html.escape


# ---------------------------------------------------------------- data

def git_files(rel):
    out = subprocess.run(["git", "-C", str(REPO), "ls-files", rel], capture_output=True, text=True).stdout
    return [l for l in out.splitlines() if l.strip()]


def fmt_dur(sec):
    m, s = divmod(int(round(sec)), 60)
    return f"{m}:{s:02d}"


def parse_youtube(text):
    title = re.search(r"\*\*Title:\*\*\s*(.+)", text).group(1).strip()
    desc = re.search(r"\*\*Description:\*\*\s*\n(.*?)\n\*\*Tags:\*\*", text, re.S).group(1).strip()
    blocks = [b.strip() for b in re.split(r"\n\s*\n", desc) if b.strip()]
    out = dict(full_title=title, summary="", learn=[], practice=[], tools=[], rule="", chapters=[])
    out["title"] = re.sub(r"\s*\(Game Hacking from Scratch #\d+\)\s*$", "", title)
    sec = None
    for b in blocks:
        lines = b.splitlines()
        head = lines[0]
        up = re.sub(r"[^A-Z ]", "", head).strip()
        if up.startswith("TOOLS"):
            sec = "tools"; lines = lines[1:]
        elif "IN THIS EPISODE" in up:
            sec = "learn"; lines = lines[1:]
        elif up.startswith("PRACTICE"):
            sec = "practice"; lines = lines[1:]
        elif "ONE RULE" in up:
            sec = "rule"; lines = lines[1:]
        elif up.startswith("CHAPTERS"):
            sec = "chapters"; lines = lines[1:]
        elif not out["summary"]:
            out["summary"] = re.sub(r"^Game Hacking from Scratch, Episode \d+\.\s*", "", b.replace("\n", " "))
            continue
        else:
            sec = None
            continue
        if sec == "learn":
            out["learn"] += [re.sub(r"^\W+", "", l).strip() for l in lines if l.strip()]
        elif sec == "practice":
            out["practice"] += lines
        elif sec == "tools":
            for l in lines:
                l = re.sub(r"^[^\w]+", "", l).strip()
                m = re.match(r"(.*?):\s*(https?://\S+)$", l)
                out["tools"].append((m.group(1), m.group(2)) if m else (l, ""))
        elif sec == "rule":
            out["rule"] += " ".join(lines)
        elif sec == "chapters":
            for l in lines:
                m = re.match(r"(\d+):(\d\d)\s+(.+)", l.strip())
                if m:
                    out["chapters"].append((int(m.group(1)) * 60 + int(m.group(2)), m.group(3)))
            sec = None
    return out


def season_table():
    rows = {}
    for line in (VIDEOS / "EPISODES.md").read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*(\d+)\s*\|\s*`([^`]+)`\s*\|\s*([^|]+?)\s*\|", line)
        if m:
            rows[int(m.group(1))] = dict(folder=m.group(2), title=m.group(3).strip())
    return rows


def queue_info():
    try:
        q = json.loads(QUEUE.read_text(encoding="utf-8"))
    except OSError:
        return {}
    items = q["items"] if isinstance(q, dict) else q
    out = {}
    for it in items:
        if it.get("slug") == "game-hacking" and it.get("url"):
            vid = re.search(r"(?:youtu\.be/|v=)([\w-]{11})", it["url"])
            out[it["ep"]] = dict(video=vid.group(1) if vid else "", publish=it.get("publish_at", ""))
    return out


def load_episodes():
    table = season_table()
    q = queue_info()
    eps = []
    for n in sorted(table):
        folder = table[n]["folder"]
        d = VIDEOS / folder
        ep = dict(n=n, folder=folder, slug=folder[2:], made=(d / "YOUTUBE.md").exists())
        if ep["made"]:
            ep.update(parse_youtube((d / "YOUTUBE.md").read_text(encoding="utf-8")))
            ends = re.findall(r"\((\d+(?:\.\d+)?)[–-](\d+(?:\.\d+)?)\)", (d / "SCRIPT.md").read_text(encoding="utf-8"))
            ep["seconds"] = float(ends[-1][1]) if ends else 0
            ep.update(q.get(folder, dict(video="", publish="")))
            ep["lab"] = [f for f in git_files(f"videos/{folder}/lab") if not f.endswith(".gitignore")]
            notes = HERE / "notes" / f"ep{n:02d}.md"
            ep["notes_md"] = notes.read_text(encoding="utf-8") if notes.exists() else ""
        else:
            ep["title"] = table[n]["title"]
        ep["arc"] = next((a for a in ARCS if n in a["eps"]), None)
        eps.append(ep)
    return eps


# ---------------------------------------------------------------- assets

def make_thumbs(eps):
    out = SITE / "assets" / "img"
    out.mkdir(parents=True, exist_ok=True)
    for ep in eps:
        src = VIDEOS / ep["folder"] / "thumbnail.png"
        if not ep["made"] or not src.exists():
            continue
        im = Image.open(src).convert("RGB")
        for suffix, w in (("", 1280), ("-sm", 640)):
            dst = out / f"ep{ep['n']:02d}{suffix}.webp"
            if not dst.exists() or dst.stat().st_mtime < src.stat().st_mtime:
                im.resize((w, w * 9 // 16), Image.LANCZOS).save(dst, "WEBP", quality=82, method=6)
    # social card = the newest thumbnail
    newest = [ep for ep in eps if ep["made"]][-1]
    shutil.copyfile(out / f"ep{newest['n']:02d}.webp", out / "og.webp")
    Image.open(VIDEOS / newest["folder"] / "thumbnail.png").convert("RGB").resize((1200, 675)).save(out / "og.jpg", quality=85)


def write_data(eps):
    data = []
    for ep in eps:
        row = dict(n=ep["n"], title=ep["title"], made=ep["made"], url=f"episodes/{ep['slug']}/")
        if ep["made"]:
            row.update(publish=ep["publish"], video=ep["video"], dur=fmt_dur(ep["seconds"]),
                       learn=ep["learn"], arc=ep["arc"]["name"] if ep["arc"] else "")
        data.append(row)
    js = "window.GHFS=" + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n"
    (SITE / "assets" / "js").mkdir(parents=True, exist_ok=True)
    (SITE / "assets" / "js" / "data.js").write_text(js, encoding="utf-8")
    css = HtmlFormatter(style="github-dark").get_style_defs(".hl")
    (SITE / "assets" / "css" / "code.css").write_text(css, encoding="utf-8")


# ---------------------------------------------------------------- page shell

def nice_date(iso):
    if not iso:
        return ""
    d = datetime.fromisoformat(iso)
    return d.strftime("%b %d, %Y").replace(" 0", " ")


def is_out(ep, now):
    return bool(ep.get("publish")) and datetime.fromisoformat(ep["publish"]) <= now


def page(title, body, root, desc, path, og_img="assets/img/og.jpg", extra_head="", body_class=""):
    full = title if title == COURSE else f"{title} | {COURSE}"
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(full)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{BASE_URL}{path}">
<meta property="og:type" content="website">
<meta property="og:title" content="{e(full)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{BASE_URL}{og_img}">
<meta property="og:url" content="{BASE_URL}{path}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#06191b">
<link rel="icon" href="{root}assets/img/favicon.svg" type="image/svg+xml">
<link rel="preload" href="{root}assets/fonts/Inter-latin.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}assets/css/site.css">
<link rel="stylesheet" href="{root}assets/css/code.css">
{extra_head}
</head>
<body class="{body_class}">
<a class="skip" href="#main">Skip to content</a>
<header class="topbar" id="top">
  <div class="wrap topbar-in">
    <a class="brand" href="{root}index.html" aria-label="{COURSE}, home">
      <span class="brand-mark" aria-hidden="true"><i></i><i></i><i></i><i></i></span>
      <span class="brand-text"><b>Game Hacking</b><small>from Scratch</small></span>
    </a>
    <nav class="nav" id="nav" aria-label="Main">
      <a href="{root}course/index.html">Course</a>
      <a href="{root}setup/index.html">Setup</a>
      <a href="{root}index.html#rule">The rule</a>
      <a href="{root}index.html#faq">FAQ</a>
      <a href="{PLAYLIST}" target="_blank" rel="noopener">YouTube {ICON['ext']}</a>
    </nav>
    <div class="top-actions">
      <button class="search-btn" type="button" data-search aria-label="Search episodes">{ICON['search']}<span>Search</span><kbd>Ctrl K</kbd></button>
      <a class="btn btn-sm btn-primary" href="{root}course/index.html" data-continue>Start free</a>
      <button class="menu-btn" type="button" aria-label="Menu" aria-controls="nav" aria-expanded="false" data-menu>{ICON['menu']}</button>
    </div>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="footer">
  <div class="wrap footer-in">
    <div class="footer-brand">
      <a class="brand" href="{root}index.html"><span class="brand-mark" aria-hidden="true"><i></i><i></i><i></i><i></i></span>
      <span class="brand-text"><b>Game Hacking</b><small>from Scratch</small></span></a>
      <p>A video course by <a href="{CHANNEL}" target="_blank" rel="noopener">PixelCode Academy</a>. Practiced only on open-source games played offline and on programs written for the course.</p>
    </div>
    <div class="footer-cols">
      <div><h4>Course</h4><a href="{root}course/index.html">All episodes</a><a href="{root}setup/index.html">Setup and tools</a><a href="{root}index.html#rule">The one rule</a></div>
      <div><h4>Watch</h4><a href="{PLAYLIST}" target="_blank" rel="noopener">YouTube playlist</a><a href="{CHANNEL}" target="_blank" rel="noopener">PixelCode Academy</a></div>
      <div><h4>Code</h4><a href="{GH}" target="_blank" rel="noopener">Practice programs on GitHub</a><a href="{root}he/index.html" lang="he">שיעורים בעברית</a></div>
    </div>
  </div>
  <div class="wrap footer-base"><span>© {datetime.now().year} PixelCode Academy</span><span>For learning on your own machine. Never online games, never other players.</span></div>
</footer>
<div class="search" id="search" hidden>
  <div class="search-panel" role="dialog" aria-modal="true" aria-label="Search episodes">
    <div class="search-field">{ICON['search']}<input type="search" placeholder="Search episodes, topics, Windows calls..." autocomplete="off" aria-label="Search"><kbd>Esc</kbd></div>
    <ul class="search-results" role="listbox"></ul>
  </div>
</div>
<script>window.GHROOT="{root}";</script>
<script src="{root}assets/js/data.js"></script>
<script src="{root}assets/js/site.js" defer></script>
</body>
</html>
"""


# ---------------------------------------------------------------- pieces

def status_badge(ep, now):
    if not ep["made"]:
        return '<span class="badge badge-soon">Coming soon</span>'
    if is_out(ep, now):
        return f'<span class="badge badge-live" data-status data-publish="{ep["publish"]}">{ICON["play"]}Watch</span>'
    return (f'<span class="badge badge-premiere" data-status data-publish="{ep["publish"]}">'
            f'Premieres {nice_date(ep["publish"])}</span>')


def ep_row(ep, root, now):
    if not ep["made"]:
        return f"""<li class="ep-row is-soon">
  <div class="ep-thumb ep-thumb-soon"><span>#{ep['n']}</span></div>
  <div class="ep-body"><div class="ep-kicker">Episode {ep['n']}</div><h3>{e(ep['title'])}</h3>
  <p class="muted">In production.</p></div>
  <div class="ep-side">{status_badge(ep, now)}</div>
</li>"""
    url = f"{root}episodes/{ep['slug']}/index.html"
    return f"""<li class="ep-row" data-ep="{ep['n']}">
  <a class="ep-thumb" href="{url}" tabindex="-1" aria-hidden="true"><img src="{root}assets/img/ep{ep['n']:02d}-sm.webp" alt="" loading="lazy" width="640" height="360"><span class="dur">{fmt_dur(ep['seconds'])}</span></a>
  <div class="ep-body"><div class="ep-kicker">Episode {ep['n']}<span class="done-mark" aria-label="completed">{ICON['check']}Done</span></div>
  <h3><a href="{url}">{e(ep['title'])}</a></h3>
  <p class="muted">{e(ep['summary'][:180].rsplit(' ', 1)[0] + '...' if len(ep['summary']) > 180 else ep['summary'])}</p></div>
  <div class="ep-side">{status_badge(ep, now)}</div>
</li>"""


def arc_block(arc, eps, root, now, open_=True):
    items = [ep for ep in eps if ep["arc"] is arc]
    made = [ep for ep in items if ep["made"]]
    mins = sum(ep["seconds"] for ep in made) / 60
    meta = f"{len(made)} episode{'s' if len(made) != 1 else ''} · {int(mins)} min" if made else "In production"
    rows = "\n".join(ep_row(ep, root, now) for ep in items)
    listing = f'<ol class="ep-list">{rows}</ol>' if rows else \
        f'<p class="arc-empty">Episodes are being made. <a href="{CHANNEL}?sub_confirmation=1" target="_blank" rel="noopener">Subscribe on YouTube</a> to get them first.</p>'
    return f"""<section class="arc" id="arc-{arc['n']}">
  <header class="arc-head">
    <div class="arc-num">Arc {arc['n']}</div>
    <div><h2>{e(arc['name'])} <span class="arc-tag">{e(arc['tag'])}</span></h2><p>{e(arc['blurb'])}</p></div>
    <div class="arc-meta">{meta}</div>
  </header>
  {listing}
</section>"""


# ---------------------------------------------------------------- pages

def build_index(eps, now):
    root = ""
    made = [ep for ep in eps if ep["made"]]
    total_min = sum(ep["seconds"] for ep in made) / 60
    programs = len({f for ep in made for f in ep["lab"] if f.endswith(".cpp")})
    out_now = [ep for ep in made if is_out(ep, now)]
    latest = out_now[-1] if out_now else made[0]
    stack = [made[-1], made[4], made[0]] if len(made) > 5 else made[:3]
    stack_html = "".join(
        f'<a class="stack-card s{i}" href="episodes/{ep["slug"]}/index.html" aria-label="Episode {ep["n"]}: {e(ep["title"])}">'
        f'<img src="assets/img/ep{ep["n"]:02d}.webp" alt="" width="1280" height="720"></a>' for i, ep in enumerate(stack))
    arcs = "\n".join(arc_block(a, eps, root, now) for a in ARCS)
    tool_names = [re.split(r",| \(", t["name"])[0].strip() for t in merged_tools(made)]
    offer = CFG.get("offer")
    if offer:
        inc = "".join(f"<li>{ICON['check']}{e(x)}</li>" for x in offer.get("includes", []))
        offer_html = f"""<section class="band offer" id="get"><div class="wrap offer-in">
  <div><div class="eyebrow">{e(offer.get('eyebrow', 'Course pass'))}</div><h2>{e(offer['name'])}</h2><p class="lead">{e(offer.get('pitch', ''))}</p><ul class="ticks">{inc}</ul></div>
  <div class="price-card"><div class="price">{e(offer['price'])}</div><div class="muted">{e(offer.get('price_note', ''))}</div>
  <a class="btn btn-primary btn-lg" href="{e(offer['url'])}" target="_blank" rel="noopener">{e(offer.get('cta', 'Get the course'))} {ICON['arrow']}</a>
  <p class="fine">{e(offer.get('fine', ''))}</p></div></div></section>"""
    else:
        offer_html = f"""<section class="band cta-band" id="get"><div class="wrap cta-in">
  <div><div class="eyebrow">Free on YouTube</div><h2>Every episode, free. New ones every Thursday.</h2>
  <p class="lead">Watch on YouTube, read the notes here, build the practice programs from GitHub. Subscribe so the next episode finds you.</p></div>
  <div class="cta-actions"><a class="btn btn-primary btn-lg" href="course/index.html" data-continue>Start Episode 1 {ICON['arrow']}</a>
  <a class="btn btn-ghost btn-lg" href="{CHANNEL}?sub_confirmation=1" target="_blank" rel="noopener">{ICON['yt']} Subscribe</a></div></div></section>"""

    body = f"""
<section class="hero">
  <div class="hero-bg" aria-hidden="true"></div>
  <div class="wrap hero-in">
    <div class="hero-copy">
      <div class="eyebrow"><span class="dot"></span>Free video course · C++ · Windows</div>
      <h1>Game Hacking<br><span class="accent">from Scratch</span></h1>
      <p class="lead">From the four bytes behind a health bar to your own C++ trainer. Real tools on a real open-source game, played offline, with every number on screen taken from a real run.</p>
      <div class="hero-actions">
        <a class="btn btn-primary btn-lg" href="episodes/{made[0]['slug']}/index.html" data-continue>Start Episode 1 {ICON['arrow']}</a>
        <a class="btn btn-ghost btn-lg" href="course/index.html">See all {len(eps)} episodes</a>
      </div>
      <dl class="stats">
        <div><dt>Episodes</dt><dd>{len(made)}</dd></div>
        <div><dt>Of video</dt><dd>{int(total_min // 60)}h {int(total_min % 60)}m</dd></div>
        <div><dt>Practice programs</dt><dd>{programs}</dd></div>
        <div><dt>Online games</dt><dd>0</dd></div>
      </dl>
    </div>
    <div class="hero-art" aria-hidden="false">
      <div class="stack">{stack_html}</div>
      <div class="hex-card" aria-label="A memory viewer line from episode 1">
        <div class="hex-top"><i></i><i></i><i></i><span>health = 100</span></div>
        <code><b>64</b> 00 00 00</code>
        <small>little endian · 4 bytes · int</small>
      </div>
    </div>
  </div>
</section>

<section class="section how">
  <div class="wrap">
    <div class="section-head"><div class="eyebrow">How every episode works</div><h2>Watch it. Read it. Build it.</h2></div>
    <div class="steps">
      <article class="step"><div class="step-n">01</div><h3>Watch</h3><p>A continuous 8 to 10 minute episode. The tool attached to the game, the program running next to it, nothing faked.</p></article>
      <article class="step"><div class="step-n">02</div><h3>Read</h3><p>Written notes for every episode: the same lesson in text, with the exact addresses, bytes and code, so you can work at your own speed.</p></article>
      <article class="step"><div class="step-n">03</div><h3>Build</h3><p>A small practice program per episode, on GitHub, with its real output from the video. Compile it and check your answer.</p></article>
      <article class="step"><div class="step-n">04</div><h3>Track</h3><p>Mark episodes complete and pick up where you left off. Your progress stays in your browser.</p></article>
    </div>
  </div>
</section>

<section class="section curriculum" id="curriculum">
  <div class="wrap">
    <div class="section-head"><div class="eyebrow">Curriculum</div><h2>Four arcs, one skill at a time</h2>
    <p class="lead">Each episode assumes only what the earlier ones taught. Start at the top.</p></div>
    <div class="progress-line" data-progress hidden><div class="bar"><i></i></div><span></span><a class="btn btn-sm btn-primary" href="#" data-continue>Continue</a></div>
    {arcs}
  </div>
</section>

<section class="section rule" id="rule">
  <div class="wrap rule-in">
    <div class="rule-icon">{ICON['shield']}</div>
    <div>
      <div class="eyebrow">The one rule of the course</div>
      <h2>Offline. Open source. Your own programs.</h2>
      <p class="lead">Everything in this course is practiced on open-source games, played offline, and on programs written for the course. Never on online games, never against other players, nothing about getting past an anti-cheat. Episode 1 says it out loud; every episode after it shows it by example.</p>
    </div>
  </div>
</section>

<section class="section learn-grid">
  <div class="wrap">
    <div class="section-head"><div class="eyebrow">What you need</div><h2>A Windows PC and free tools</h2></div>
    <div class="need">
      <div class="need-card"><h3>Tools used in the course</h3><ul class="chips">{''.join(f'<li>{e(t)}</li>' for t in tool_names)}</ul><a class="link" href="setup/index.html">Setup guide with links {ICON['arrow']}</a></div>
      <div class="need-card"><h3>What you should know</h3><p>Nothing about hacking. Episode 1 starts from bits and bytes, and the early episodes come with small ready-to-compile practice programs. From episode 9 on, the course writes a C++ trainer step by step; if C++ is new to you, the channel has a full C++ course to start with.</p><a class="link" href="{CHANNEL}" target="_blank" rel="noopener">PixelCode Academy on YouTube {ICON['ext']}</a></div>
    </div>
  </div>
</section>

{offer_html}

<section class="section faq" id="faq">
  <div class="wrap faq-in">
    <div class="section-head"><div class="eyebrow">FAQ</div><h2>Questions</h2></div>
    <div class="faq-list">
      <details><summary>Is it really free?</summary><p>Yes. Every episode is on YouTube, the written notes are on this site, and the practice programs are on GitHub.</p></details>
      <details><summary>Will this get me banned from a game?</summary><p>The course never touches an online game. Everything runs on an open-source game played offline, against bots or alone, and on small programs written for the course.</p></details>
      <details><summary>What game do you use?</summary><p>AssaultCube 1.3.0.2, an open-source shooter, played offline. Episodes also use practice programs of our own, where every address is printed so you can check your work.</p></details>
      <details><summary>Do I need to know C++?</summary><p>Not to start. In the first two arcs you compile and run small practice programs that are already written. Arc 3 writes a trainer in C++ step by step; the channel's C++ course covers the language itself.</p></details>
      <details><summary>Why do some episodes say "Premieres"?</summary><p>A new episode goes public on YouTube every Thursday. The written notes and practice files are here before that, so you can read ahead.</p></details>
      <details><summary>Where is my progress saved?</summary><p>In your browser's local storage, on this device only. Nothing is sent anywhere.</p></details>
    </div>
  </div>
</section>
"""
    desc = ("A free video course: from the bytes behind a health bar to your own C++ trainer. Cheat Engine, "
            "the Windows API and assembly, on an open-source game played offline.")
    return page(COURSE, body, root, desc, "", body_class="home")


def build_course(eps, now):
    root = "../"
    arcs = "\n".join(arc_block(a, eps, root, now) for a in ARCS)
    body = f"""
<section class="page-hero"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a><span>/</span><span>Course</span></nav>
  <h1>All episodes</h1>
  <p class="lead">{len([x for x in eps if x['made']])} episodes made, {len([x for x in eps if not x['made']])} more in this arc in production. One new episode every Thursday.</p>
  <div class="progress-line" data-progress><div class="bar"><i></i></div><span>0 of {len([x for x in eps if x['made']])} complete</span><a class="btn btn-sm btn-primary" href="#" data-continue>Start</a></div>
</div></section>
<section class="section tight"><div class="wrap">{arcs}</div></section>
"""
    return page("All episodes", body, root, "Every episode of Game Hacking from Scratch, in order, with notes and practice programs.", "course/")


def render_notes(md_text):
    if not md_text.strip():
        return "", []
    md = markdown.Markdown(extensions=["fenced_code", "tables", "toc", "codehilite", "sane_lists"],
                           extension_configs={"codehilite": {"guess_lang": False, "css_class": "hl"},
                                              "toc": {"toc_depth": "2-2"}})
    body = md.convert(md_text)
    toc = [(t["id"], t["name"]) for t in md.toc_tokens]

    def callout(m):
        kind = m.group(1).lower().replace(" ", "-")
        return f'<blockquote class="callout callout-{kind}">\n<p><strong>{m.group(1)}:</strong>'
    body = re.sub(r"<blockquote>\s*<p><strong>(Note|Watch out|Try it):</strong>", callout, body)
    body = body.replace("<table>", '<div class="table-wrap"><table>').replace("</table>", "</table></div>")
    return body, toc


def lab_kind(name):
    if name.endswith(".out.txt"):
        return "Real output from the video"
    return {".cpp": "C++ source", ".bat": "Build script", ".asm": "Compiler assembly listing", ".py": "Python script",
            ".txt": "Saved output", ".dat": "Data file", ".obj": "Object file"}.get(Path(name).suffix, "File")


def build_episode(ep, eps, now):
    root = "../../"
    n = ep["n"]
    made = [x for x in eps if x["made"]]
    i = made.index(ep)
    prev_ep = made[i - 1] if i > 0 else None
    next_ep = made[i + 1] if i + 1 < len(made) else next((x for x in eps if x["n"] == n + 1), None)
    notes_html, toc = render_notes(ep["notes_md"])
    arc = ep["arc"]

    learn = "".join(f"<li>{ICON['check']}<span>{e(x)}</span></li>" for x in ep["learn"])
    chapters = "".join(
        f'<li><button type="button" data-seek="{t}"><span class="t">{fmt_dur(t)}</span><span>{e(lab)}</span></button></li>'
        for t, lab in ep["chapters"])
    toc_html = "".join(f'<li><a href="#{tid}">{e(name)}</a></li>' for tid, name in toc)

    lab_rows = []
    for f in ep["lab"]:
        name = Path(f).name
        lab_rows.append(f'<li><a href="{GH}/blob/main/{f}" target="_blank" rel="noopener">{ICON["file"]}'
                        f'<span class="fname">{e(name)}</span><span class="fkind">{lab_kind(name)}</span>{ICON["ext"]}</a></li>')
    cpps = [f for f in ep["lab"] if f.endswith(".cpp")]
    main_src = ""
    if cpps:
        pick = next((f for f in cpps if Path(f).name in ("trainer.cpp", "reader.cpp")), None) or \
            max(cpps, key=lambda f: (REPO / f).stat().st_size)
        src = (REPO / pick).read_text(encoding="utf-8", errors="replace")
        try:
            lexer = get_lexer_for_filename(pick)
        except Exception:
            lexer = TextLexer()
        code = highlight(src, lexer, HtmlFormatter(cssclass="hl"))
        lines = src.count("\n") + 1
        main_src = (f'<details class="source"><summary>{ICON["code"]}<span>Read <b>{e(Path(pick).name)}</b> here</span>'
                    f'<span class="muted">{lines} lines</span></summary>{code}</details>')
    practice_text = " ".join(l for l in ep["practice"] if not l.startswith("http") and not l.rstrip().endswith(":"))
    practice_text = re.sub(r"\s+", " ", practice_text).strip()
    tools = "".join(
        (f'<li><a href="{e(u)}" target="_blank" rel="noopener"><b>{e(nm.split(",")[0])}</b>'
         f'<span>{e(nm.split(",", 1)[1].strip()) if "," in nm else ""}</span>{ICON["ext"]}</a></li>' if u else
         f'<li><div><b>{e(nm.split(",")[0])}</b><span>{e(nm.split(",", 1)[1].strip()) if "," in nm else ""}</span></div></li>')
        for nm, u in ep["tools"] if "github.com/strimpel1" not in u and not nm.lower().startswith(("target.cpp", "reader.cpp", "trainer.cpp", "the programs", "patchme", "findme", "scanme", "vault", "bytes.cpp", "where.cpp", "calls.cpp", "savegame", "peek.cpp")))

    def pager_card(x, label, cls):
        if not x:
            return '<span></span>'
        if not x.get("made"):
            return (f'<div class="pager-card {cls} is-soon"><small>{label}</small><b>Episode {x["n"]}: {e(x["title"])}</b>'
                    f'<span class="muted">Coming soon</span></div>')
        return (f'<a class="pager-card {cls}" href="{root}episodes/{x["slug"]}/index.html"><img src="{root}assets/img/ep{x["n"]:02d}-sm.webp" alt="" loading="lazy" width="640" height="360">'
                f'<div><small>{label}</small><b>Episode {x["n"]}: {e(x["title"])}</b></div></a>')

    out = is_out(ep, now)
    yt_url = f"https://youtu.be/{ep['video']}" if ep["video"] else PLAYLIST
    notes_section = notes_html or '<p class="muted">The written notes for this episode are on their way. The video, chapters and practice files are below.</p>'
    body = f"""
<section class="ep-hero">
  <div class="wrap">
    <nav class="crumbs" aria-label="Breadcrumb"><a href="{root}index.html">Home</a><span>/</span><a href="{root}course/index.html">Course</a><span>/</span><a href="{root}course/index.html#arc-{arc['n']}">Arc {arc['n']}: {e(arc['name'])}</a></nav>
    <div class="ep-eyebrow">Episode {n}<span class="sep"></span>{e(arc['name'])}</div>
    <h1>{e(ep['title'])}</h1>
    <p class="lead">{e(ep['summary'])}</p>
    <ul class="meta">
      <li>{ICON['clock']}{fmt_dur(ep['seconds'])}</li>
      <li>{ICON['cal']}<span data-date="{ep['publish']}">{('Out ' if out else 'Premieres ') + nice_date(ep['publish'])}</span></li>
      <li>{ICON['code']}{len(cpps)} practice program{'s' if len(cpps) != 1 else ''}</li>
      <li>{ICON['file']}{len(ep['lab'])} lab files</li>
    </ul>
  </div>
</section>

<section class="ep-main">
  <div class="wrap ep-grid">
    <article class="ep-article">
      <div class="player" data-player data-video="{ep['video']}" data-publish="{ep['publish']}">
        <img src="{root}assets/img/ep{n:02d}.webp" alt="Episode {n} thumbnail" width="1280" height="720">
        <button class="play" type="button" aria-label="Play episode {n}">{ICON['play']}</button>
        <div class="premiere-card"><div>{ICON['lock']}<b>Premieres on YouTube</b><span data-premiere>{nice_date(ep['publish'])}</span>
        <small>Read the notes and build the practice program now.</small>
        <a class="btn btn-sm btn-ghost" href="{CHANNEL}?sub_confirmation=1" target="_blank" rel="noopener">{ICON['yt']} Subscribe to get it</a></div></div>
      </div>

      <section class="card learn" aria-labelledby="learn-h">
        <h2 id="learn-h">In this episode</h2>
        <ul class="ticks two">{learn}</ul>
      </section>

      <section class="notes prose" id="notes" aria-label="Lesson notes">
        <div class="notes-head"><div class="eyebrow">Lesson notes</div><span class="muted">The same lesson as the video, in text.</span></div>
        {notes_section}
      </section>

      <section class="card practice" id="practice-files" aria-labelledby="pf-h">
        <div class="card-head"><h2 id="pf-h">Practice files</h2><a class="link" href="{GH}/tree/main/videos/{ep['folder']}/lab" target="_blank" rel="noopener">Open the lab folder on GitHub {ICON['ext']}</a></div>
        {f'<p class="practice-task">{e(practice_text)}</p>' if practice_text else ''}
        <ul class="files">{''.join(lab_rows)}</ul>
        {main_src}
      </section>

      {f'<section class="card tools" aria-labelledby="tools-h"><h2 id="tools-h">Tools in this episode</h2><ul class="tool-list">{tools}</ul></section>' if tools else ''}

      <aside class="rule-note">{ICON['shield']}<p><b>The one rule.</b> {e(ep['rule'])}</p></aside>

      <nav class="pager" aria-label="Episodes">{pager_card(prev_ep, 'Previous', 'prev')}{pager_card(next_ep, 'Next', 'next')}</nav>
    </article>

    <aside class="ep-side-col">
      <div class="side-sticky">
        <button class="btn btn-done" type="button" data-done="{n}">{ICON['check']}<span>Mark as complete</span></button>
        <a class="btn btn-ghost btn-block" href="{yt_url}" target="_blank" rel="noopener" data-ytlink>{ICON['yt']} Watch on YouTube</a>
        <div class="side-box"><h3>Chapters</h3><ol class="chapters">{chapters}</ol></div>
        {f'<div class="side-box"><h3>Notes</h3><ol class="toc">{toc_html}</ol></div>' if toc_html else ''}
      </div>
    </aside>
  </div>
</section>
"""
    return page(f"Episode {n}: {ep['title']}", body, root, ep["summary"][:300], f"episodes/{ep['slug']}/",
                og_img=f"assets/img/ep{n:02d}.webp", body_class="episode")


def merged_tools(made):
    """One entry per tool across all episodes (the MSVC links differ in path only; GitHub tools differ by owner)."""
    tools = {}
    for ep in made:
        for name, url in ep["tools"]:
            if not url or "github.com/strimpel1" in url:
                continue
            parts = re.sub(r"^https?://(www\.)?", "", url).split("/")
            key = "/".join(parts[:2]) if parts[0] == "github.com" else parts[0]
            tools.setdefault(key, dict(name=name, url=url, eps=[]))
            if ep["n"] not in tools[key]["eps"]:
                tools[key]["eps"].append(ep["n"])
    if "visualstudio.microsoft.com" in tools:
        tools["visualstudio.microsoft.com"].update(
            name="Visual Studio Community, free: the MSVC C++ compiler (cl), dumpbin and the build tools",
            url="https://visualstudio.microsoft.com/vs/community/")
    return sorted(tools.values(), key=lambda t: t["eps"][0])


def build_setup(eps, now):
    root = "../"
    made = [x for x in eps if x["made"]]
    cards = []
    for t in merged_tools(made):
        head, _, rest = t["name"].partition(",")
        used = ", ".join(str(x) for x in t["eps"])
        cards.append(f"""<a class="tool-card" href="{e(t['url'])}" target="_blank" rel="noopener">
  <div class="tool-top"><b>{e(head)}</b>{ICON['ext']}</div><p>{e(rest.strip()[:1].upper() + rest.strip()[1:]) if rest else ''}</p>
  <small>Used in episode{'s' if len(t['eps']) > 1 else ''} {used}</small></a>""")
    body = f"""
<section class="page-hero"><div class="wrap">
  <nav class="crumbs" aria-label="Breadcrumb"><a href="../index.html">Home</a><span>/</span><span>Setup</span></nav>
  <h1>Setup and tools</h1>
  <p class="lead">Everything the course uses is free. Install each tool when the first episode that needs it comes up.</p>
</div></section>
<section class="section tight"><div class="wrap">
  <div class="tool-grid">{''.join(cards)}</div>
  <div class="setup-cols">
    <div class="card"><h2>Building the practice programs</h2>
      <ol class="steps-list">
        <li>Install Visual Studio Community with the C++ workload: it brings MSVC, the compiler the lab files are written for.</li>
        <li>Open the episode's lab folder on GitHub and download its files, or clone the repository once: <code>git clone {GH}.git</code></li>
        <li>From episode 9 on, each lab folder has a <code>build.bat</code> that builds the programs 64-bit with MSVC.</li>
        <li>Every program has its real output from the video saved next to it as <code>*.out.txt</code>: run yours and compare.</li>
      </ol></div>
    <div class="card"><h2>The game</h2>
      <p>The course uses <b>AssaultCube 1.3.0.2</b>, an open-source shooter, played offline: single player, alone or against bots. The addresses and offsets in the episodes are for that exact version.</p>
      <p class="muted">Cheat Engine runs as your normal user throughout the course, without administrator rights.</p></div>
  </div>
  <aside class="rule-note big">{ICON['shield']}<p><b>The one rule.</b> Practice only on open-source games played offline and on programs written for the course. Never online games, never other players, nothing about getting past an anti-cheat.</p></aside>
</div></section>
"""
    return page("Setup and tools", body, root, "The free tools Game Hacking from Scratch uses, with links, and how to build the practice programs.", "setup/")


def build_404():
    body = f"""<section class="page-hero center"><div class="wrap"><div class="code404">0x404</div><h1>Nothing at this address</h1>
<p class="lead">The page you followed is not here. Like a pointer after a restart.</p>
<a class="btn btn-primary btn-lg" href="/gh-remake/index.html">Back to the course</a></div></section>"""
    return page("Not found", body, "/gh-remake/", "Page not found.", "404.html")


def main():
    now = datetime.now(timezone.utc)
    eps = load_episodes()
    made = [ep for ep in eps if ep["made"]]
    make_thumbs(eps)
    write_data(eps)
    (SITE / "index.html").write_text(build_index(eps, now), encoding="utf-8")
    for sub, html_ in (("course", build_course(eps, now)), ("setup", build_setup(eps, now))):
        (SITE / sub).mkdir(exist_ok=True)
        (SITE / sub / "index.html").write_text(html_, encoding="utf-8")
    for ep in made:
        d = SITE / "episodes" / ep["slug"]
        d.mkdir(parents=True, exist_ok=True)
        (d / "index.html").write_text(build_episode(ep, eps, now), encoding="utf-8")
    (SITE / "404.html").write_text(build_404(), encoding="utf-8")
    urls = ["", "course/", "setup/"] + [f"episodes/{ep['slug']}/" for ep in made]
    (SITE / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        + "".join(f"  <url><loc>{BASE_URL}{u}</loc></url>\n" for u in urls) + "</urlset>\n", encoding="utf-8")
    (SITE / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {BASE_URL}sitemap.xml\n", encoding="utf-8")
    (SITE / ".nojekyll").write_text("", encoding="utf-8")
    # the Hebrew lessons moved from the root to /he/: keep their old addresses working
    for old in (SITE / "he").rglob("*.html"):
        rel = old.relative_to(SITE / "he").as_posix()
        if rel == "index.html":
            continue
        stub = SITE / rel
        stub.parent.mkdir(parents=True, exist_ok=True)
        target = "../" * rel.count("/") + "he/" + rel
        stub.write_text(f'<!DOCTYPE html><meta charset="utf-8"><title>Moved</title><link rel="canonical" href="{BASE_URL}he/{rel}">'
                        f'<meta http-equiv="refresh" content="0; url={target}"><a href="{target}">This lesson moved here.</a>\n', encoding="utf-8")
    missing = [ep["n"] for ep in made if not ep["notes_md"]]
    print(f"built: index, course, setup, 404, {len(made)} episode pages; notes missing for {missing or 'none'}")
    for ep in made:
        print(f"  ep{ep['n']:02d} {fmt_dur(ep['seconds'])} chapters={len(ep['chapters'])} learn={len(ep['learn'])} "
              f"lab={len(ep['lab'])} tools={len(ep['tools'])} video={ep['video']} publish={ep['publish'][:10]}")


if __name__ == "__main__":
    main()
