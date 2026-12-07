"""Check that the practice task of episode 7 can be done on patchme.exe as shipped (videos/ep07-changing-the-code/lab).

Starts patchme.exe in its own console, attaches the lab Cheat Engine (already running with ep07.CT), then:
finds the instruction that writes the ammo, NOPs it, restores it, and runs an enable/disable script that skips the
write only for the player the program's own pointer points at. Prints the three ammo values after every step.
"""
import os
import subprocess
import time

import ep07_cap as c

e = c.e
EXE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "videos", "ep07-changing-the-code", "lab", "patchme.exe")

SCRIPT = """[ENABLE]
alloc(newmem,2048,"patchme.exe"+%X)
label(returnhere)
label(originalcode)
label(exit)

newmem:
  cmp rcx,[patchme.exe+%X]
  je exit

originalcode:
  mov [rcx+08],eax

exit:
  mov rax,[rsp+08]
  jmp returnhere

"patchme.exe"+%X:
  jmp newmem
  nop 3
returnhere:

[DISABLE]
dealloc(newmem)
"patchme.exe"+%X:
  db 89 41 08 48 8B 44 24 08
"""


def press(n=1):
    h = e.capture.find("patchme")
    e.capture.front(h)
    for _ in range(n):
        e.keys("f", 0.05)
    time.sleep(0.4)


def lua(code):
    r = e.lua(code)
    print("   ", r.strip()[:600])
    return r


subprocess.run(["taskkill", "/F", "/IM", "patchme.exe"], capture_output=True)
subprocess.Popen([os.path.abspath(EXE)], creationflags=subprocess.CREATE_NEW_CONSOLE)
time.sleep(2.5)
lua("openProcess('patchme.exe') return getOpenedProcessID()")
time.sleep(1)
r = lua("""local r=AOBScan('89 41 08 48 8B 44 24 08') local a=tonumber(r[0],16) r.destroy() E7P=a
  return string.format('%X %X', a, a-getAddress('patchme.exe'))""")
off = int(r.split()[2], 16)
ptr = int(lua("return string.format('%X', getAddress('patchme.exe')+0x25B50)").split()[1], 16) - 0  # absolute
lua("""E7R={} debugProcess() debug_setBreakpoint(E7P, 1, bptExecute, function() E7R[RCX]=true debug_continueFromBreakpoint(co_run) return 1 end) return 1""")
press(1)
lua("debug_removeBreakpoint(E7P) local s='' for k,_ in pairs(E7R) do s=s..string.format('%X ',k) end return s..string.format(' you=%X', readPointer('patchme.exe+25B50'))")
AMMO = "local s='' for k,_ in pairs(E7R) do s=s..(k==readPointer('patchme.exe+25B50') and 'you ' or 'bot ')..readInteger(k+8)..'  ' end return s"
print("after one F:")
lua(AMMO)
print("NOP the write, F twice:")
lua("writeBytes(E7P,0x90,0x90,0x90) return 1")
press(2)
lua(AMMO)
print("original bytes back, F once:")
lua("writeBytes(E7P,0x89,0x41,0x08) return 1")
press(1)
lua(AMMO)
print("script on, F three times:")
s = SCRIPT % (off, 0x25B50, off, off)
open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ce", "ep07_patchme.cea"), "w", newline="\r\n").write(s)
lua(r"local f=io.open([[D:\AI\gh-remake\lab\ce\ep07_patchme.cea]],'r') local t=f:read('*a') f:close() local ok,di=autoAssemble(t) E7DI=di E7T=t return tostring(ok)")
press(3)
lua(AMMO)
print("script off, F once:")
lua("local ok=autoAssemble(E7T, E7DI) return tostring(ok)..' '..string.format('%X',readInteger(E7P))")
press(1)
lua(AMMO)
subprocess.run(["taskkill", "/F", "/IM", "patchme.exe"], capture_output=True)
