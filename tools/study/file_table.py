#!/usr/bin/env python3
"""file_table.py <SLES_000.49>: the game's table of files (36 bytes each): name, RAM address it is read to, disc position, size.
Format string kept in the EXE: {"%s", (void*)0x%08x, (void*)0x%08x, {{m,s,f,track},size,"name"}}."""
import struct, sys
b = open(sys.argv[1], 'rb').read()[2048:]; B = 0x80123000; N = len(b)
def name(p):
    if not B <= p < B + N: return None
    s = b[p - B:p - B + 40].split(b'\0')[0]
    return s.decode('latin1') if s[:1] == b'\\' and s.endswith(b';1') else None
o = 0x801C65DC - B; S = 36
while name(struct.unpack_from('<I', b, o - S)[0]): o -= S
while name(struct.unpack_from('<I', b, o)[0]):
    p, a1, a2, pos, size = struct.unpack_from('<IIIII', b, o)
    m, s, f, t = b[o + 12:o + 16]
    print(f'{B + o:08x} {name(p):32s} {a1:08x} {a2:08x} {m:02x}:{s:02x}:{f:02x}:{t:02x} {size:9d} {b[o + 20:o + S].split(bytes(1))[0].decode("latin1")}'); o += S
