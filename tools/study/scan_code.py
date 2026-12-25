#!/usr/bin/env python3
"""scan_code.py <folder>: does any extracted file hold MIPS code? Counts, in aligned little-endian words,
'jr ra' (03E00008), 'addiu sp,sp,-n' (27BDFxxx/27BDExxx) and 'sw ra,n(sp)' (AFBFxxxx). Real code has many of each."""
import os, struct, sys
for d, _, fs in sorted(os.walk(sys.argv[1])):
    for n in sorted(fs):
        p = os.path.join(d, n); b = open(p, 'rb').read(); best = (0, 0, 0, 0)
        for o in range(4):
            w = struct.unpack_from('<%dI' % ((len(b) - o) // 4), b, o)
            t = (sum(x == 0x03E00008 for x in w), sum(x >> 16 == 0x27BD and x & 0x8000 != 0 for x in w), sum(x >> 16 == 0xAFBF for x in w), o)
            best = max(best, t)
        magic = 'PS-X EXE' if b[:8] == b'PS-X EXE' else ''
        if any(best[:3]) or magic: print(f'{best[0]:5d} jr ra {best[1]:5d} sp- {best[2]:5d} sw ra  align {best[3]}  {len(b):8d}  {os.path.relpath(p, sys.argv[1])} {magic}')
