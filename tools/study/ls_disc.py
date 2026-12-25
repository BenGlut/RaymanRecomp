#!/usr/bin/env python3
"""ls_disc.py <track01.bin> [outdir]: list the ISO 9660 files of a raw MODE2/2352 track; with outdir, extract the Form 1 ones.
Files whose sectors lie past the data track (CD audio listed as files) are listed as "audio"."""
import os, struct, sys
SS = 2352
f = open(sys.argv[1], 'rb'); n_sec = os.path.getsize(sys.argv[1]) // SS
out = sys.argv[2] if len(sys.argv) > 2 else None
def raw(lba): f.seek(lba * SS); return f.read(SS)
def walk(lba, size, path):
    buf = b''.join(raw(lba + i)[24:2072] for i in range((size + 2047) // 2048)); p = 0
    while p < len(buf):
        l = buf[p]
        if l == 0: p = (p // 2048 + 1) * 2048; continue
        r = buf[p:p + l]; p += l
        lb, sz = struct.unpack('<I', r[2:6])[0], struct.unpack('<I', r[10:14])[0]
        name = r[33:33 + r[32]]
        if name in (b'\0', b'\1'): continue
        name = name.decode('latin1').split(';')[0]
        if r[25] & 2: yield from walk(lb, sz, path + name + '/')
        else: yield path + name, lb, sz
root = raw(16)[24 + 156:24 + 190]
for path, lb, sz in sorted(walk(struct.unpack('<I', root[2:6])[0], struct.unpack('<I', root[10:14])[0], ''), key=lambda x: x[1]):
    ns = (sz + 2047) // 2048
    if lb + ns > n_sec: kind = 'audio'
    else:
        secs = [raw(lb + i) for i in range(ns)]
        kind = 'form2' if any(s[18] & 0x20 for s in secs) else 'form1'
        if out and kind == 'form1':
            d = os.path.join(out, path); os.makedirs(os.path.dirname(d) or '.', exist_ok=True)
            open(d, 'wb').write(b''.join(s[24:2072] for s in secs)[:sz])
    print(f'{lb:7d} {sz:10d} {kind:6s} {path}')
