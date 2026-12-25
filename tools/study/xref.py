#!/usr/bin/env python3
"""xref.py <SLES_000.49> <lo hex> [hi hex]: every lui/addiu|lw|sw|... pair in the program whose address falls in lo..hi (default: that word)."""
import struct, sys
b = open(sys.argv[1], 'rb').read()[2048:]; B = 0x80123000
lo = int(sys.argv[2], 16); hi = int(sys.argv[3], 16) if len(sys.argv) > 3 else lo + 4
W = struct.unpack('<%dI' % (len(b) // 4), b); up = {}
OPS = {8: 'addi', 9: 'addiu', 13: 'ori', 32: 'lb', 33: 'lh', 35: 'lw', 36: 'lbu', 37: 'lhu', 40: 'sb', 41: 'sh', 43: 'sw'}
for k in range(0x7000 // 4, 0x9D600 // 4):
    w = W[k]; op = w >> 26; rs = w >> 21 & 31; rt = w >> 16 & 31; im = w & 0xffff
    if op == 15: up[rt] = (im << 16, k); continue
    if op in OPS and rs in up and k - up[rs][1] < 40:
        a = (up[rs][0] + (im if op == 13 else im - 0x10000 if im & 0x8000 else im)) & 0xffffffff
        if lo <= a < hi: print(f'{B + 4 * k:08x} {OPS[op]:5s} {a:08x}')
    if op in (9, 8, 13, 32, 33, 35, 36, 37): up.pop(rt, None)
    elif op == 0: up.pop(w >> 11 & 31, None)
