"""Episode 8 capture session (floats and multipliers, array-of-bytes signatures), in stages. Raw captures: lab/shots/ep08.

    python ep08_cap.py con:1            # start build 1 of the practice program findme.exe in a console window (con:2 = build 2)
    python ep08_cap.py ce               # start Cheat Engine with lab/ce/ep08.CT, place it, attach to findme.exe
    python ep08_cap.py <stage>[:arg] ...  # see the functions below; look at the shots between stages
    python ep08_cap.py stop

Thin layer over ep06_cap.py / ep07_cap.py (same Lua command channel, same mouse and keyboard helpers).
Everything it drives is Cheat Engine's own window, attached to our own practice program or our own offline AssaultCube.
Hold the screen lock (lab/lock.py acquire screen ep08) while this runs.
"""
import ctypes
import json
import os
import subprocess
import sys
import time
from ctypes import wintypes

D = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, D)
import ep07_cap as c  # noqa: E402
import win32con  # noqa: E402
import win32gui  # noqa: E402

e = c.e
e.RAW = os.path.join(D, "shots", "ep08")
os.makedirs(e.RAW, exist_ok=True)
STATE = os.path.join(e.RAW, "state.json")
LAB = os.path.join(D, "..", "videos", "ep08-scripts-that-survive-an-update", "lab")
CEX, MVX = 1600, 640                 # Cheat Engine's main window on the right, the Memory Viewer in the middle
AAF = "TfrmAutoInject"
SCRIPT_TXT = os.path.join(D, "ce", "ep08_script.txt")

SIG_NAIVE = "F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 2F 4B 02 00"
SIG_WILD = "F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 ?? ?? ?? ??"
SIG_SHORT = "F3 0F 5C C8"

V_FIXED = """[ENABLE]
findme.exe+102A:
  db 90 90 90 90

[DISABLE]
findme.exe+102A:
  db F3 0F 5C C8
"""

V_AOB = """[ENABLE]
aobscanmodule(HIT,findme.exe,F3 0F 5C C8 0F 28 C1 48 8B 44 24 08 F3 0F 11 40 04 8B 05 ?? ?? ?? ??)
registersymbol(HIT)

HIT:
  db 90 90 90 90

[DISABLE]
HIT:
  db F3 0F 5C C8

unregistersymbol(HIT)
"""

V_AC = """[ENABLE]
aobscanmodule(AMMO,ac_client.exe,FF 08 8D 44 24 1C 50 51 8B CE E8 ?? ?? ?? ??)
registersymbol(AMMO)

AMMO:
  db 90 90

[DISABLE]
AMMO:
  db FF 08

unregistersymbol(AMMO)
"""


class FONT(ctypes.Structure):
    _fields_ = [("cbSize", wintypes.ULONG), ("nFont", wintypes.DWORD), ("X", wintypes.SHORT), ("Y", wintypes.SHORT),
                ("FontFamily", wintypes.UINT), ("FontWeight", wintypes.UINT), ("FaceName", wintypes.WCHAR * 32)]


def st(**kw):
    d = json.load(open(STATE)) if os.path.exists(STATE) else {}
    if kw:
        d.update(kw)
        json.dump(d, open(STATE, "w"), indent=1)
    return d


def luaf(code, wait=20):
    r = e.lua(code, wait)
    print(r[:2500])
    return r


# ---------------------------------------------------------------- the practice program
def con(build="1", wrap=""):
    """Start build N of findme.exe in a classic console window with a large font at the top left.
    con:2:wrap starts it through cmd, so the window stays and prints the exit code if the program dies."""
    subprocess.run(["taskkill", "/F", "/IM", "findme.exe"], capture_output=True)
    time.sleep(0.8)
    exe = os.path.abspath(os.path.join(LAB, f"build{build}", "findme.exe"))
    if wrap:
        args = ["conhost.exe", "cmd.exe", "/c", os.path.join(D, "ep08_wrap.cmd"), exe]
    else:
        args = ["conhost.exe", exe]
    subprocess.Popen(args)
    time.sleep(2.0)
    pid = int(subprocess.check_output('tasklist /FI "IMAGENAME eq findme.exe" /FO CSV /NH', shell=True).decode().split(",")[1].strip('"'))
    k = ctypes.windll.kernel32
    k.FreeConsole()
    if k.AttachConsole(pid):
        h = k.CreateFileW("CONOUT$", 0xC0000000, 3, None, 3, 0, None)
        f = FONT()
        f.cbSize = ctypes.sizeof(FONT)
        f.Y, f.FontFamily, f.FontWeight, f.FaceName = 30, 54, 400, "Consolas"
        print("font", k.SetCurrentConsoleFontEx(h, False, ctypes.byref(f)))
        k.FreeConsole()
    time.sleep(0.5)
    w = e.capture.find("Find Me")
    x, y, ww, hh = e.capture.rect(w)
    win32gui.MoveWindow(w, 0, 0, ww + 14, hh + 7, True)
    time.sleep(0.4)
    st(con=w, build=build, pid=pid)
    print("pid", pid, "hwnd", w, e.capture.rect(w))


def conshot(name):
    w = st()["con"]
    e.capture.grab(*e.capture.rect(w), os.path.join(e.RAW, name + ".png"))


def press(keys_, gap="0.7"):
    """Type keys into the practice program's console, one at a time."""
    e.capture.front(st()["con"])
    time.sleep(0.3)
    for ch in keys_:
        e.keys(ch, 0.05)
        time.sleep(float(gap))


def ce(proc="findme.exe"):
    env = dict(os.environ, __COMPAT_LAYER="RunAsInvoker")
    subprocess.Popen([r"C:\Program Files\Cheat Engine\cheatengine-x86_64.exe", os.path.join(D, "ce", "ep08.CT")], env=env)
    c.yes_prompt()
    time.sleep(2.5)
    e.prelude()
    luaf(f"local f=getMainForm() f.Left={CEX} f.Top=0 f.Width=940 f.Height=1000 return 1")
    attach(proc)
    print("ce", e.capture.rect(e.hwnd("ce")))


def attach(proc="findme.exe"):
    luaf(f"openProcess('{proc}') return getOpenedProcessID()")
    time.sleep(1.2)
    luaf(f"""reinitializeSymbolhandler() local b=getAddress('{proc}') return string.format('%X %X', b, getModuleSize('{proc}'))""")


def base():
    return int(e.val("return string.format('%X', getAddress('findme.exe'))"), 16)


def mvlayout(h=560, w=940):
    luaf(f"""local m=getMemoryViewForm() m.show() m.Left={MVX} m.Top=330 m.Width={w} m.Height={h} return 1""")


def mv(top, sel, name=None):
    """Point the disassembler at module offsets (findme.exe+top, selected line findme.exe+sel) and screenshot it."""
    b = base()
    luaf(f"local m=getMemoryViewForm() m.show() m.DisassemblerView.TopAddress=0x{b + int(str(top), 16):X} m.DisassemblerView.SelectedAddress=0x{b + int(str(sel), 16):X} return 1")
    time.sleep(0.5)
    if name:
        e.shot(name, "Memory Viewer", True)


def player():
    """This run's player: id 1, health 100.0, energy 100.0 right after the start (writable memory only)."""
    r = e.val("""local l=AOBScan('01 00 00 00 00 00 C8 42 00 00 C8 42','+W-C') if not l then return 'none' end
      local s='' for i=0,l.Count-1 do s=s..l[i]..' ' end l.destroy() return s""")
    print("player candidates:", r)
    p = r.split()[0]
    st(player=p)
    return int(p, 16)


def rows():
    """Add the health as a Float record (plain address of this run)."""
    p = player()
    luaf(f"""local al=getAddressList() local m=al.createMemoryRecord() m.Description='health' m.Type=vtSingle
      m.Address=string.format('%X', 0x{p + 4:X}) E8H=m return m.Address""")


def armor_row():
    luaf("""local al=getAddressList() local m=al.createMemoryRecord() m.Description='armor (the multiplier)' m.Type=vtSingle
      m.Address='findme.exe+25000' E8A=m return m.CurrentAddress""")


def row(i):
    x, y, w, h = [int(v) for v in e.val("return E6R(getAddressList())").split()]
    return x, y + 24 + 12 + 24 * int(i)


def park():
    x, y, w, h = e.capture.rect(e.hwnd("ce"))
    e.click(x + 500, y + 930)


def ceshot(name):
    park()
    time.sleep(0.3)
    e.shot(name, "ce")


def setvalue(i, text, x=690):
    """Double click the Value cell of address-list row i and type a new value (the real Change Value dialog)."""
    e.front("ce")
    rx, ry = row(i)
    e.click(rx + int(x), ry, double=True)
    time.sleep(0.9)
    print(e.forms())
    e.keys(text, 0.08)
    time.sleep(0.3)
    e.keys("{ENTER}")
    time.sleep(0.5)


def writes(i="0"):
    """Find out what writes to the address of row i (the real window), placed under the console."""
    luaf(f"""local al=getAddressList() al.SelectedRecord=al[{i}] if not debug_isDebugging() then debugProcess() end
      createTimer(600,function() getMainForm().Setbreakpoint1.doClick() end) return 1""")
    time.sleep(3)
    print(e.forms())
    luaf("local f=E6F('TFoundCodeDialog') f.Left=0 f.Top=330 f.Width=620 f.Height=640 return f.Caption")


def wshot(name, sel="0"):
    luaf(f"""local f=E6F('TFoundCodeDialog') local lv=f.FoundCodeList local s=''
      for i=0,lv.Items.Count-1 do s=s..lv.Items[i].Caption..' | '..lv.Items[i].SubItems[0]..'\\n' end
      if lv.Items.Count>{sel} then lv.ItemIndex={sel} lv.Selected=lv.Items[{sel}]
        if lv.OnSelectItem then pcall(lv.OnSelectItem, lv, lv.Items[{sel}], true) end end
      f.mInfo.Height=330 return s""")
    time.sleep(0.6)
    e.shot(name, "opcodes", True)


def wclose():
    luaf("local f=E6F('TFoundCodeDialog') f.btnOK.doClick() return 1")
    time.sleep(0.5)
    luaf("local f=E6F('TFoundCodeDialog') if f then f.btnOK.doClick() end return 1")


# ---------------------------------------------------------------- array-of-bytes scans in the main window
def scanprep(proc="findme.exe"):
    """Value Type: Array of byte (picked with the mouse and keyboard), Writable greyed (= both), range = the module."""
    e.front("ce")
    if "New" in e.val("return getMainForm().btnNewScan.Caption"):
        e.cclick("main", "btnNewScan")
        time.sleep(0.5)
    e.cclick("main", "VarType")
    time.sleep(0.8)
    e.keys("{HOME}" + "{DOWN}" * 8, 0.1)
    time.sleep(0.4)
    e.keys("{ENTER}")
    time.sleep(0.5)
    luaf(f"""local f=getMainForm() local b=getAddress('{proc}') f.cbWritable.State=2
      f.FromAddress.Text=string.format('%X', b) f.ToAddress.Text=string.format('%X', b+getModuleSize('{proc}'))
      return f.VarType.Text..' / '..tostring(f.cbWritable.State)..' / '..f.FromAddress.Text..' / '..f.ToAddress.Text""")


def scan(sig, name):
    e.front("ce")
    if "New" in e.val("return getMainForm().btnNewScan.Caption"):
        e.cclick("main", "btnNewScan")
        time.sleep(0.6)
    e.cclick("main", "scanvalue")
    e.keys("^a", 0.05)
    e.keys(sig, 0.03)
    time.sleep(0.4)
    e.cclick("main", "btnNewScan")
    last, same, t0 = None, 0, time.time()
    time.sleep(0.6)
    while time.time() - t0 < 60 and same < 3:
        r = e.lua("local f=getMainForm() return f.foundcountlabel.Caption..'/'..tostring(f.btnNewScan.Enabled)")
        same = same + 1 if (r == last and r.endswith("true")) else 0
        last = r
        time.sleep(0.2)
    res = e.val("""local fl=getMainForm().Foundlist3 local s='' for i=0,math.min(fl.Items.Count,60)-1 do s=s..fl.Items[i].Caption..' ' end return s""")
    print(name, "found:", last, "|", res)
    open(os.path.join(e.RAW, name + ".txt"), "w").write(f"{sig}\n{last}\n{res}\n")
    park()
    time.sleep(0.3)
    e.shot(name, "ce")


# ---------------------------------------------------------------- Auto Assemble
def aa_open(top="1000", sel="102A", proc="findme.exe"):
    """Tools > Auto Assemble from the Memory Viewer, on the selected line."""
    luaf("createTimer(300,function() getMemoryViewForm().AutoInject1.doClick() end) return 1")
    time.sleep(1.5)
    luaf(f"local f=E6F('{AAF}') E8AA=f f.Left=20 f.Top=330 f.Width=1100 f.Height=640 return f.Caption")
    time.sleep(0.5)


def aa_menu():
    print(e.val(f"""local f=E8AA local s='' for j=0,f.ComponentCount-1 do local c=f.Component[j]
          if c.ClassName=='TMenuItem' then s=s..c.Name..' = '..tostring(c.Caption)..'\\n' end end return s"""))


def aa_text(which, name):
    text = {"fixed": V_FIXED, "aob": V_AOB, "ac": V_AC}[which]
    open(SCRIPT_TXT, "w", encoding="utf-8", newline="\r\n").write(text)
    luaf(r"local f=io.open([[D:\AI\gh-remake\lab\ce\ep08_script.txt]],'r') local s=f:read('*a') f:close() E8AA.Assemblescreen.Lines.Text=s return #s")
    time.sleep(0.6)
    e.cclick(AAF, "btnExecute", 300, -150)
    e.shot(name, "Auto assemble", True)


def aa_assign(desc):
    luaf("createTimer(300,function() E8AA.Assigntocurrentcheattable1.doClick() end) return 1")
    time.sleep(1.5)
    luaf(f"""for i=0,getFormCount()-1 do local f=getForm(i) if f.ClassName=='{AAF}' and f.Visible then f.close() end end
      local al=getAddressList() local m=al[al.Count-1] m.Description='{desc}' return al.Count""")
    time.sleep(0.8)


def tick(i):
    """Tick / untick the Active box of address-list row i with a real click."""
    e.front("ce")
    x, y = row(int(i))
    e.click(x + 21, y)
    time.sleep(0.8)
    luaf("local al=getAddressList() local s='' for i=0,al.Count-1 do s=s..al[i].Description..'='..tostring(al[i].Active)..' ' end return s")


def stop():
    try:
        e.lua("local al=getAddressList() for i=0,al.Count-1 do al[i].Active=false end return 1", 3)
        time.sleep(0.5)
        e.lua("closeCE() return 1", 3)
    except Exception:
        pass
    time.sleep(1)
    for exe in ("findme.exe", "ac_client.exe", "cheatengine-x86_64.exe"):
        subprocess.run(["taskkill", "/F", "/IM", exe], capture_output=True)
    print("stopped")


def main():
    for a in sys.argv[1:]:
        f, *args = a.split(":")
        if f not in ("con", "ce", "stop", "game"):
            e.prelude()
        globals()[f](*args)


def wait(s_="1"):
    time.sleep(float(s_))


def rec(name, *steps):
    """rec:name:step,arg:step,arg ... : record the whole lab area (console, Memory Viewer, Cheat Engine) while the steps run."""
    with e.Rec(name, 0, 0, 2552, 1064):
        time.sleep(1.5)
        for s_ in steps:
            f, *a = s_.split(",")
            globals()[f](*a)
        time.sleep(1.8)



def rehealth():
    """A new process: point the health row at this run's player."""
    p = player()
    luaf(f"local al=getAddressList() al[0].Address=string.format('%X', 0x{p + 4:X}) return al[0].Address")



# ---------------------------------------------------------------- the game (AssaultCube, offline)
def game():
    c.game()
    ce("ac_client.exe")
    luaf("""local f=getMainForm() f.Foundlist3.Columns[0].Width=210 f.Foundlist3.Columns[1].Width=200
      local m=getMemoryViewForm() m.show() m.Left=1600 m.Top=0 m.Width=940 m.Height=560
      local al=getAddressList() local r=al.createMemoryRecord() r.Description='ammo' r.Type=vtDword
      r.Address='"ac_client.exe"+17E0A8' r.OffsetCount=1 r.Offset[0]=0x140
      local p=readInteger(getAddress('ac_client.exe')+0x17E0A8)
      local x=al.createMemoryRecord() x.Description='position x' x.Type=vtSingle x.Address=string.format('%08X', p+0x28)
      return x.Address""")
    time.sleep(0.8)
    e.shot("g_game", "game")
    print(c.truth())


def mva(top, sel, name=None):
    """The disassembler at absolute addresses (hex)."""
    luaf(f"local m=getMemoryViewForm() m.show() m.DisassemblerView.TopAddress=0x{top} m.DisassemblerView.SelectedAddress=0x{sel} return 1")
    time.sleep(0.5)
    if name:
        e.shot(name, "Memory Viewer", True)


def gwrites(i="1"):
    luaf(f"""local al=getAddressList() al.SelectedRecord=al[{i}] if not debug_isDebugging() then debugProcess() end
      createTimer(600,function() getMainForm().Setbreakpoint1.doClick() end) return 1""")
    time.sleep(3)
    luaf("local f=E6F('TFoundCodeDialog') f.Left=1600 f.Top=300 f.Width=760 f.Height=700 return f.Caption")


def walk(secs="1.2"):
    """Give the game the mouse, then hold W."""
    import ep07_cmd as k
    e.front("game")
    time.sleep(0.4)
    e.fire(1, 0.6)
    k.tap(0x57, hold=float(secs))
    time.sleep(0.5)
    print(c.truth())


def wlist(name):
    r = e.val("""local f=E6F('TFoundCodeDialog') local lv=f.FoundCodeList local s=''
      for i=0,lv.Items.Count-1 do s=s..lv.Items[i].Caption..' | '..lv.Items[i].SubItems[0]..'\\n' end return s""")
    print(r)
    open(os.path.join(e.RAW, name + ".txt"), "w").write(r)


def toggle(i="2", name="g_toggle"):
    """One recording: tick the script, fire (the count stays), untick it, fire (it drops)."""
    x, y = row(i)
    e.front("game")
    time.sleep(0.5)
    e.fire(1, 0.8)
    print("before", c.truth()["mag"])
    with e.Rec(name, 0, 0, 2552, 1064):
        time.sleep(1.5)
        e.front("ce")
        e.click(x + 21, y)
        time.sleep(1.2)
        print("on", c.truth()["code"][:26])
        e.fire(1, 0.6)
        e.fire(4, 1.0)
        print("mag after firing with the script on", c.truth()["mag"])
        time.sleep(0.8)
        e.front("ce")
        e.click(x + 21, y)
        time.sleep(1.2)
        print("off", c.truth()["code"][:26])
        e.fire(1, 0.6)
        e.fire(3, 1.0)
        time.sleep(1.5)
    print("after", c.truth())


if __name__ == "__main__":
    main()
