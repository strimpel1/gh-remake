"""Episode 10 v2 capture session, in order (the plan of videos/ep10-write-it-back/PROGRESS.md, rehearsed 2026-12-15).
    python ep10_night.py <first step> [last step]      # steps by name, see PLAN; stops at the first error
Visual Studio must already be running (ep10_vs.py start) with trainer.cpp == vs_s0.cpp. Hold the screen lock.
Every input goes through ep10_vs.py (automation only) and ep10_session.py (console input buffers; SendInput only for
the trainer's hotkeys and the game, foreground-checked)."""
import os
import subprocess
import sys
import time

import win32gui

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import ep10_session as S  # noqa: E402
import ep10_vs as V  # noqa: E402

STEPS = os.path.abspath(os.path.join(D, "..", "videos", "ep10-write-it-back", "vs_steps.txt"))
TRECT = "0,0,1920,1000"        # Target (40,150 760x530) + the trainer's terminal (960,120 940x860)
GRECT = "0,0,2440,980"         # the game (0,0 1583x931) + its console (1600,0 834x975)
DRECT = "0,0,1600,900"         # the developer prompt (40,100 1502x765)
VCVARS = r'call~"C:\Program~Files\Microsoft~Visual~Studio\18\Community\VC\Auxiliary\Build\vcvars64.bat"~>nul'


def take(name):
    V.hide_output() if name not in ("build", "props") else None
    V.take(name, STEPS)


def close_run():
    """After a Ctrl+F5 run: end our trainer (by its pid) and close only our terminal window (by its handle)."""
    d = S.st()
    for p in S.pids_of("trainer.exe"):
        if p in d.get("pids", []) or p == d.get("trainer"):
            subprocess.run(["taskkill", "/F", "/PID", str(p)], capture_output=True, creationflags=0x08000000)
    h = d.get("wt_hwnd")
    time.sleep(0.8)
    if h and win32gui.IsWindow(h):
        win32gui.PostMessage(h, 0x0010, 0, 0)
    for _ in range(40):                     # until our terminal is gone; Windows Terminal shows a short-lived
        time.sleep(0.25)                    # window while it closes one, so give it time to settle
        if not (h and win32gui.IsWindow(h) and win32gui.IsWindowVisible(h)):
            break
    time.sleep(2.5)


def con_trainer_end():
    """A trainer started in our console: end it by pid (it was started by our cmd)."""
    before = S.st().get("con_trainers", [])
    for p in S.pids_of("trainer.exe"):
        if p not in before:
            subprocess.run(["taskkill", "/F", "/PID", str(p)], capture_output=True, creationflags=0x08000000)
    time.sleep(0.8)


def shot_client(key, name):
    h = S.st()[key + "_hwnd"]
    x, y, w, hh = S.capture.rect(h, client=True)
    S.shot(name, f"{x},{y},{w},{hh}")


def trun(name, steps):
    V.front()
    time.sleep(0.5)
    S.rec(name, TRECT, "front:target w:1 f5 " + steps)
    shot_client("wt", name + "_end")
    close_run()


def grun(name, steps):
    V.front()
    S.do("type:con:cls")
    time.sleep(1)
    S.rec(name, GRECT, "front:con w:0.5 type:con:trainer.exe~ac_client.exe w:3 front:game w:1 " + steps)
    shot_client("con", name + "_end")


def dev(name, cmd):
    V.front()
    S.do("type:dev:cls")
    time.sleep(1)
    S.rec(name, DRECT, "front:dev w:1 type:dev:" + cmd + " w:8")
    shot_client("dev", name + "_end")


def restart_target():
    S.kill("target")
    S.kill("conhost_target")
    time.sleep(1.5)
    S.target("40", "150")
    time.sleep(1.5)


PLAN = [
    ("start", lambda: (S.target("40", "150"), time.sleep(2), shot_client("target", "t_start"),
                       S.game(), time.sleep(2), shot_client("game", "g_start"),
                       S.con("con", r"C:\gh\trainer\x64\Debug", "1600", "0", "52", "26", "28"),
                       S.con("dev", r"C:\gh\trainer", "40", "100", "100", "22", "26"),
                       S.do("type:dev:" + VCVARS), time.sleep(6), V.front())),
    ("keep", lambda: take("keep")), ("struct", lambda: take("struct")), ("consts", lambda: take("consts")),
    ("walk", lambda: take("walk")), ("pick", lambda: take("pick")), ("loop", lambda: take("loop")),
    ("args", lambda: take("args")),
    ("t_first", lambda: trun("t_first", "w:10")),
    ("g_fresh", lambda: (grun("g_fresh", "gk:2 w:3 gk:1 w:4"), con_trainer_end())),
    ("trywrite", lambda: (take("trywrite"), V.shot("vs_trywrite_end"))),
    ("t_denied", lambda: trun("t_denied", "w:8")),
    ("onlywrite", lambda: take("onlywrite")),
    ("t_onlywrite", lambda: trun("t_onlywrite", "w:7")),
    ("bothrights", lambda: take("bothrights")),
    ("t_both", lambda: trun("t_both", "w:9")),
    ("pressed", lambda: take("pressed")), ("freezecode", lambda: take("freezecode")),
    ("build", lambda: take("build")), ("props", lambda: take("props")),
    ("dev_lnk", lambda: dev("dev_lnk", "cl~/nologo~trainer.cpp")),
    ("dev_lib", lambda: dev("dev_lib", "cl~/nologo~trainer.cpp~user32.lib")),
    ("pragma", lambda: take("pragma")),
    ("dev_ok", lambda: dev("dev_ok", "cl~/nologo~trainer.cpp")),
    ("t_freeze", lambda: trun("t_freeze", "w:3 tk:r w:2 hot:F7 w:1.5 tk:f w:1.5 tk:f w:1.5 tk:f w:2 hot:F7 w:2")),
    ("g_freeze", lambda: (grun("g_freeze", "hot:F7 w:1 fire:2 w:1 hot:F7 w:1 fire:1 w:3"), con_trainer_end(),
                          S.do("front:game"), time.sleep(0.5), S.gkeys("r", "0.15"), time.sleep(3), S.truth())),
    ("nops", lambda: take("nops")), ("tryplain", lambda: take("tryplain")),
    ("t_plain", lambda: (trun("t_plain", "w:3 hot:F8 w:5"), restart_target())),
    ("writecode", lambda: take("writecode")), ("f8", lambda: take("f8")),
    ("t_patch", lambda: trun("t_patch", "w:3 hot:F8 w:2 tk:f w:1.5 tk:f w:3")),
    ("endkey", lambda: take("endkey")),
    ("g_patch", lambda: (S.truth(), grun("g_patch", "hot:F8 w:1.5 fire:3 w:9 hot:END w:1.5 fire:1 w:3"), con_trainer_end())),
    ("gecp", lambda: take("gecp")),
    ("t_closed", lambda: trun("t_closed", "w:4 tk:q w:4")),
    ("gecpright", lambda: take("gecpright")),
    ("g_closed", lambda: (grun("g_closed", "hot:F8 w:2 gcmd:quit w:6"), con_trainer_end())),
]

if __name__ == "__main__":
    names = [n for n, _ in PLAN]
    a = names.index(sys.argv[1])
    b = names.index(sys.argv[2]) if len(sys.argv) > 2 else a
    for n, f in PLAN[a:b + 1]:
        t = time.time()
        print(f"== {n}", flush=True)
        f()
        print(f"== {n} done {time.time() - t:.0f}s", flush=True)
