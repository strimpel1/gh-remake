"""Episode 8, checks that need no running process: disassemble a range of a PE file and count the matches of an
array-of-bytes signature inside its code section. The files are only read.

    python ep08_static.py dis  <exe> <rva hex> <count>          # capstone listing: module+offset, bytes, text
    python ep08_static.py scan <exe> "F3 0F 5C C8 ?? ..."       # every match in the executable section(s), as module+offset
"""
import struct
import sys

import capstone


def pe(path):
    d = open(path, "rb").read()
    o = struct.unpack_from("<I", d, 0x3C)[0]
    n = struct.unpack_from("<H", d, o + 6)[0]
    opt = struct.unpack_from("<H", d, o + 20)[0]
    is64 = struct.unpack_from("<H", d, o + 24)[0] == 0x20B
    secs = []
    for i in range(n):
        s = o + 24 + opt + 40 * i
        name = d[s:s + 8].rstrip(b"\0").decode()
        vsize, va, rsize, raw = struct.unpack_from("<IIII", d, s + 8)
        ch = struct.unpack_from("<I", d, s + 36)[0]
        secs.append((name, va, vsize, raw, rsize, ch))
    return d, secs, is64


def code(path):
    d, secs, is64 = pe(path)
    return [(va, d[raw:raw + min(vsize, rsize)]) for name, va, vsize, raw, rsize, ch in secs if ch & 0x20000000], is64


def scan(path, sig):
    pat = [None if t.startswith("?") else int(t, 16) for t in sig.split()]
    first = bytes([pat[0]])
    out = []
    for va, blob in code(path)[0]:
        i = blob.find(first)
        while i != -1:
            if i + len(pat) <= len(blob) and all(p is None or blob[i + k] == p for k, p in enumerate(pat)):
                out.append(va + i)
            i = blob.find(first, i + 1)
    return out


def dis(path, rva, count):
    secs, is64 = code(path)
    md = capstone.Cs(capstone.CS_ARCH_X86, capstone.CS_MODE_64 if is64 else capstone.CS_MODE_32)
    out = []
    for va, blob in secs:
        if va <= rva < va + len(blob):
            for ins in md.disasm(blob[rva - va:rva - va + 16 * count], rva):
                out.append((ins.address, ins.bytes.hex(" ").upper(), f"{ins.mnemonic} {ins.op_str}"))
                if len(out) == count:
                    break
    return out


if __name__ == "__main__":
    if sys.argv[1] == "dis":
        for a, b, t in dis(sys.argv[2], int(sys.argv[3], 16), int(sys.argv[4])):
            print(f"+{a:X}  {b:<30} {t}")
    else:
        r = scan(sys.argv[2], sys.argv[3])
        print(len(r), "match(es):", " ".join(f"+{a:X}" for a in r[:40]))
