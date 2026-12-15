"""Episode 11 v2: the capture takes, in order, on top of the shared lab/codealong.py (ported 2026-12-15 from the
retired ep11_vs.py). Hold the screen lock first (python lab/lock.py acquire screen ep11), only 00:00-07:00.

    python ep11_takes.py speeds                 # typing speed per take, from the voiced narration (no screen)
    python ep11_takes.py take <scene> [build]   # record one code take (the scene id is the step id)
    python ep11_takes.py builds <name> [secs]   # record a build of the current file (b_err)
    python ep11_takes.py runs <name> <cmd> ...  # console stills: each command typed, a still after each
    python ep11_takes.py fm <name> <build> <keys>  # findme + trainer side by side, recorded: keys like "F8 h h END h"
    python ep11_takes.py phase code1|code2|...|findme|game

Input safety (owner rule): code, builds and the editor's scrolling go into Visual Studio through EnvDTE; console
commands and findme's keys go into that console's own input buffer (WriteConsoleInputW); only the trainer's hotkeys
(F8, End) and the game's mouse button are real input, each sent only while one of OUR windows is the foreground
window in that instant (codealong.hot / codealong.fire), never forced. Every console still is a real run of the
trainer.exe that Visual Studio just built.
"""
import json
import os
import sys
import time

os.environ["CODEALONG_EP"] = "ep11-signature-scan-in-cpp"
D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import codealong as ca  # noqa: E402

EPDIR = ca.EP
sys.path.insert(0, os.path.join(EPDIR, "..", "tools"))
sys.path.insert(0, EPDIR)
FINDME = r"C:\gh\ep11\findme"        # episode 8's findme.exe, both builds (copies of videos/ep11-*/lab/build1, build2)


def durations():
    import azure_tts
    from pathlib import Path
    from narration import N
    vo = azure_tts.voice_lines(Path(EPDIR), [t for _, t in N])
    return {k: x["duration"] for (k, _), x in zip(N, vo)}


def speed(sid, dur, build_secs=0.0):
    import steps
    st = steps.states()
    log = next(lg for s, _, lg in st if s == sid)
    chars = 0
    for kind, _, arg in log:
        text = arg if kind in ("after", "before") else (arg[2] if kind == "sub" else "")
        chars += sum(len(ln.lstrip(" ")) for ln in text.split("\n"))
    avail = dur + 1.1 - 1.6 - 0.9 * len(log) - build_secs
    need = chars / max(avail, 1.0)
    return chars, round(min(22.0, max(11.0, need)), 1), round(need, 1)


def speeds():
    d = durations()
    import steps
    for sid, _ in steps.STEPS:
        b = 7.0 if sid == "includes" else 0.0
        chars, cps, need = speed(sid, d[sid], b)
        flag = "  <- clip will be sped up" if need > 22 else ""
        print(f"{sid:11s} voice {d[sid]:5.1f}s  {chars:4d} chars  cps {cps:4.1f} (needs {need:4.1f}){flag}")


DUR = {}


def take(sid, build="0"):
    if not DUR:
        DUR.update(durations())
    b = float(build)
    _, cps, _ = speed(sid, DUR[sid], b)
    # each character costs one EnvDTE call too (about 25 ms, measured on the first takes): ask for more, get cps
    real = round(min(60.0, 1.0 / max(1.0 / cps - 0.025, 1.0 / 60)), 1)
    ca.step(sid, "c_" + sid, "1", str(real), str(b))


def builds(name, secs="12"):
    ca.build(name, secs)
    ca.park_mouse()
    ca.vsshot(name)


def runs(name, *cmds):
    """Commands typed into one console, a still name_<k>.png (+ its text) after each command k ("cls" makes none).
    The console: "ep11game" for the game runs (g*), "ep11answer" for findme's answer mode (in C:\\gh\\ep11\\findme),
    "ep11run" otherwise (the project's x64\\Debug folder)."""
    cn = "ep11game" if name.startswith("g") else ("ep11answer" if name == "fa" else "ep11run")
    st = ca.c9.st()
    if not st.get(cn):
        if cn == "ep11answer":
            ca.con(cn, "60", "14", "1200", "600", FINDME)
        else:
            ca.con(cn, "96", "26", "200", "120")
    for k, cmd in enumerate(cmds):
        if cmd.upper() in ("END", "F8"):
            ca.hot(cmd, into=cn)
            time.sleep(1.2)
        elif cmd == "KILL":                 # end the waiting trainer by its process id: no key, no still
            ca.endrun(cn)
            time.sleep(0.8)
            continue
        elif cmd == "cls":
            ca.run(cn, "cls")
            time.sleep(0.6)
            continue
        else:
            ca.run(cn, cmd)
            time.sleep(2.5)
        ca.park_mouse()
        ca.conshot(cn, f"{name}_{k}")
        print("still", f"{name}_{k}.png")


def findme(build="1", x="0", y="0"):
    """Episode 8's findme.exe (build 1 or 2) in its own console window, titled "Find Me"."""
    ca.app("findme", os.path.join(FINDME, f"build{build}", "findme.exe"), "Find Me", x, y, cwd=FINDME)


def fm(name, build, keys, trainer_cmd="trainer.exe findme.exe"):
    """findme (build 1 or 2) on the left, the trainer's console on the right, both recorded in one clip.
    findme's keys go into its console's input buffer; F8 and End are real keys, sent only while the trainer's
    console (ours) is the foreground window."""
    findme(build, "200", "160")
    fh = ca.c9.st()["findme"]
    if not ca.c9.st().get("ep11fmt"):
        ca.con("ep11fmt", "88", "30", "1000", "160")
    th = ca.c9.st()["ep11fmt"]
    ca.run("ep11fmt", "cls")
    time.sleep(0.6)
    if not ca.aim(th):
        raise ca.FocusLost("the trainer's console is not in front: no take")
    ca.AIM["hwnd"] = None
    fx, fy, fw, fhh = ca.e.capture.rect(fh)
    tx, ty, tw, thh = ca.e.capture.rect(th)
    x0, y0 = min(fx, tx) - 20, min(fy, ty) - 20
    x1, y1 = max(fx + fw, tx + tw) + 20, max(fy + fhh, ty + thh) + 20
    w, h = (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
    marks = []
    ca.park_mouse()
    with ca.e.Rec(name, x0, y0, w, h) as r:
        time.sleep(0.8)
        ca.run("ep11fmt", trainer_cmd)
        marks.append(f"{time.time() - r.t0:7.2f} run")
        time.sleep(3.0)
        for k in keys.split():
            if k.upper() in ("F8", "END"):
                ca.hot(k, into="ep11fmt")
            else:
                ca.keys("findme", k, "0")
            marks.append(f"{time.time() - r.t0:7.2f} {k}")
            time.sleep(1.6)
        time.sleep(1.0)
    ca.park_mouse()
    ca.conshot("ep11fmt", name + "_trainer")
    open(os.path.join(ca.RAW, name + ".steps.txt"), "w").write("\n".join(marks) + "\n")
    json.dump({"rec": [x0, y0, w, h], "findme": list(ca.e.capture.rect(fh, client=True)),
               "trainer": list(ca.e.capture.rect(th, client=True))},
              open(os.path.join(ca.RAW, name + ".rects.json"), "w"))
    print(name, "recorded", x0, y0, w, h)


def game():
    """AssaultCube 1.3.0.2 offline (codealong.game: refuses if one is already running), and a console for the
    trainer to its right."""
    ca.game()
    if not ca.c9.st().get("ep11game"):
        ca.con("ep11game", "64", "31", "1600", "0")


def gplay(name="gplay"):
    """The trainer patches the game, recorded with the game and its console in one rectangle:
    trainer started, then (recorded) F8, one short click (the first click only grabs the mouse; patched, it costs
    nothing), fire 3 s, End, fire 2 s. A fresh game: the magazine holds 20."""
    ca.run("ep11game", "cls")
    time.sleep(0.6)
    ca.run("ep11game", "trainer.exe ac_client.exe")
    time.sleep(3.0)
    g = ca.c9.st()["game_hwnd"]
    if not ca.aim(g):
        raise ca.FocusLost("the game is not in front: no take")
    ca.AIM["hwnd"] = None
    time.sleep(0.6)
    ch = ca.c9.st()["ep11game"]
    gx, gy, gw, ghh = ca.e.capture.rect(g, client=True)
    cx, cy, cw, chh = ca.e.capture.rect(ch, client=True)
    x0, y0 = max(0, min(gx, cx)), max(0, min(gy, cy))
    x1, y1 = max(gx + gw, cx + cw), max(gy + ghh, cy + chh)
    w, h = (x1 - x0) // 2 * 2, (y1 - y0) // 2 * 2
    marks = []
    with ca.e.Rec(name, x0, y0, w, h) as r:
        for step in ("w:1", "hot:F8", "w:1.2", "fire:0.05", "w:0.6", "fire:3", "w:1.2", "hot:END", "w:1.5", "fire:2", "w:1.2"):
            op, _, arg = step.partition(":")
            marks.append(f"{time.time() - r.t0:7.2f} {step}")
            if op == "w":
                time.sleep(float(arg))
            elif op == "hot":
                ca.hot(arg, into="game")
            elif op == "fire":
                ca.fire(arg)
    open(os.path.join(ca.RAW, name + ".steps.txt"), "w").write("\n".join(marks) + "\n")
    json.dump({"rec": [x0, y0, w, h], "game": [gx, gy, gw, ghh], "trainer": [cx, cy, cw, chh]},
              open(os.path.join(ca.RAW, name + ".rects.json"), "w"))
    ca.conshot("ep11game", name + "_trainer")
    print(name, "recorded", x0, y0, w, h)


def gstop():
    """Close the game this session started (by its process id). Never Cheat Engine."""
    s = ca.c9.st()
    ca.kill_pid(s.get("game_pid"))
    ca.kill_pid(s.get("game_launcher"))


def open_take():
    """The project as episode 10 left it: from the top of trainer.cpp down to the loop, scrolled at reading pace
    (Visual Studio's own scroll command, no keys)."""
    ca.vsfront()
    ca.goto(1)
    ca.scroll("0")
    time.sleep(0.8)
    h = ca.vs_hwnd()
    if not ca.show(h):
        sys.exit("Visual Studio is covered: no take")
    ca.AIM["hwnd"] = None
    with ca.e.Rec("c_open", *ca.e.capture.rect(h)):
        time.sleep(1.5)
        ca.scroll("150", "0.085")
        time.sleep(1.0)


def noaddr_still():
    """The finished table, for the closing scene."""
    import steps
    final = steps.states()[-1][1].split("\n")
    line = next(i for i, ln in enumerate(final) if ln.startswith("struct Cheat {")) + 1
    ca.vsfront()
    ca.goto(line + 28)
    ca.goto(line - 1)
    time.sleep(0.8)
    ca.park_mouse()
    ca.vsshot("v_noaddr")


def phase(name):
    """One part of the capture session, in order."""
    P = {
        "code1": lambda: (ca.reset("0"), time.sleep(2), open_take(),
                          [take(t) for t in ("oldline", "table", "uint8", "rows", "argv", "usage")],
                          ca.build(None, "15"), runs("r0", "cls", "trainer.exe", "trainer.exe target.exe")),
        "code2": lambda: ([take(t) for t in ("parsehead", "split", "wild", "stoulcode", "stoulexc", "stoulcheck")],
                          builds("b_err", "14"), take("includes", "7"), take("useparse"), ca.build(None, "15"),
                          runs("r1", "cls", "trainer.exe findme.exe"),
                          runs("r1b", "cls", 'trainer.exe findme.exe "F3 0G"', 'trainer.exe findme.exe "ZZ"',
                               'trainer.exe findme.exe "F3 0F5C"')),
        "code3": lambda: (take("sizecode"), ca.build(None, "15"), findme("1", "1500", "1100"),
                          runs("r2", "cls", "trainer.exe findme.exe", "KILL"),
                          take("readcode"), ca.build(None, "15"), runs("rr", "cls", "trainer.exe findme.exe", "KILL"),
                          take("querycode"), ca.build(None, "15"), runs("rq", "cls", "trainer.exe findme.exe", "KILL")),
        "code4": lambda: ([take(t) for t in ("delexp", "scanhead", "scanloop", "regionend", "scancall")],
                          ca.build(None, "15"), runs("rg", "cls", "trainer.exe findme.exe", "KILL")),
        "code5": lambda: ([take(t) for t in ("readable", "buf", "loops", "loopcard", "pushfound", "listcode")],
                          ca.build(None, "15"), runs("rs", "cls", 'trainer.exe findme.exe "F3 0F 5C C8 ?? ??"'),
                          runs("rf", "cls", "trainer.exe findme.exe", "KILL"),
                          runs("fa", "cls", r"build1\findme.exe answer", r"build2\findme.exe answer")),
        "code6": lambda: ([take(t) for t in ("onecode", "onecode2", "wcode")], ca.build(None, "15"), noaddr_still()),
        "findme": lambda: (fm("fb1", "1", "F8 h h END h"), fm("fb2", "2", "F8 h h END h")),
        "game": lambda: (game(), runs("g2", "cls", 'trainer.exe ac_client.exe "FF 08"'),
                         runs("g6", "cls", 'trainer.exe ac_client.exe "FF 08 8D 44 24 1C"'), gplay(), gstop()),
    }
    P[name]()


FUN = dict(speeds=speeds, take=take, builds=builds, runs=runs, fm=fm, findme=findme, game=game, gplay=gplay,
           gstop=gstop, open_take=open_take, noaddr_still=noaddr_still, phase=phase)

if __name__ == "__main__":
    FUN[sys.argv[1]](*sys.argv[2:])
