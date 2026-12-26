#!/usr/bin/env python3
"""selftest_hdpack.py: make a small disc image with made-up pictures (no game data), run rayman_hdpack.py on it as the launcher does, and check
the pack. Used by the kit tests. With --ai it also downloads Real-ESRGAN and runs pass 2; without a usable graphics card it must keep pass 1."""
import collections, multiprocessing, os, random, re, struct, subprocess, sys, tempfile, time, zlib
here = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, here); sys.dont_write_bytecode = True
import rayman_hdpack as tool, rayman_gfx as g, dualpass as d
TOOL = os.path.join(here, 'rayman_hdpack.py'); cpp = os.path.join(here, '..', '..', 'mods', 'plugins', 'rayman_hd_textures.cpp')
if os.path.isfile(cpp):
    v = int(re.search(r'kToolVersion = (\d+)', open(cpp, encoding='utf-8').read()).group(1))
    assert v == tool.VERSION, 'kToolVersion (%d) and VERSION (%d) differ: the launcher would make the pack at every start' % (v, tool.VERSION)

rnd = random.Random(1); some = lambda n: bytes(rnd.randrange(1, 256) for _ in range(n)); u32 = lambda *v: struct.pack('<%dI' % len(v), *v)
def palette(k): return struct.pack('<256H', 0, *[(i * 37 + k * 991) & 0x7FFF | 1 for i in range(1, 256)])
def parts(*p):
    at = 4 + 4 * len(p); head = [len(p)]
    for b in p: head.append(at); at += len(b)
    return u32(*head) + b''.join(p)
def sprite(w, h, clut, tpage, u, v, ink=0): return struct.pack('<iBBBBBBBBHHBBH', 0, 1, w, h, w, h, 0, 3, 0, clut << 6 | 48 + ink, tpage, u, v, 0)
LETTERS = some(256 * 196); FOUND = collections.namedtuple('FOUND', 'w h px pal around rims')      # what tool.collect() says of a drawing
FND = b'\\RAY\\IMA.XXX;1\0'
def files():
    """a world with one level: 3 tiles in a row on its map, a round sprite of 256 colours and a letter of 16; the sheets of the first screens and of the big letters"""
    sheet = bytearray(200000)                          # the first column is 128 bytes wide from row 8 on, then 256 bytes
    for y in range(24):
        for x in range(24): sheet[(y + 8) * 128 + x + 16] = (1 + (x // 4 + y // 4) % 9) if (x - 11.5) ** 2 + (y - 11.5) ** 2 < 130 else 0
    for y in range(8, 24): sheet[y * 128 + 48:y * 128 + 64] = some(16)                    # for the drawing in front of the backdrop
    sheet[40 * 128:72 * 128] = some(32 * 128); desc = sprite(24, 24, 490, 0x85, 16, 16) + sprite(16, 16, 491, 0x05, 0, 48) + sprite(16, 16, 491, 0x05, 0, 64, 5) + sprite(16, 16, 491, 0x0A, 0, 226)
    ini = parts(sprite(16, 16, 490, 0x8A, 0, 0), some(256 * 40), palette(10), palette(11))
    ray = parts(desc, bytes(sheet), *[palette(k) for k in range(6)]); tiles = some(256 * 160)
    world = parts(b'', b'', b'', palette(2), palette(3), tiles, palette(8) + palette(9), bytes([0, 0, 1, 0] + [255] * 12))
    front = sprite(16, 16, 502, 0x85, 48, 16); head = struct.pack('<HBBBBH', 1, 1, 0, 2, 2, 0) + bytes(10) + bytes(2); fnd = parts(bytes(7) + b'\6', head + palette(20) + palette(21))
    prog = bytearray(0x4000); base = 0x801C3000; struct.pack_into('<I', prog, 0x18, base); struct.pack_into('<I', prog, 0x800 + g.FND_FILES - base, base + 16)
    prog[0x810:0x810 + len(FND)] = FND
    level = parts(bytes(64) + front + bytes(300), b'', struct.pack('<HH12H', 4, 3, 0, 0, 0, 0, 0, 1, 2, 3, 0, 0, 0, 0), some(9000)); return {'RAY.XXX': ray, 'INI.XXX': ini, 'LET2.IMG': LETTERS, 'JUN/JUN.XXX': world, 'JUN/JUN01.XXX': level, 'IMA.XXX': fnd, 'SLES': bytes(prog)}
def image(path, files):
    """a raw disc image: a root with the folder RAY, which holds the files and the folder JUN"""
    sec = {}; at = 30; where = {}
    for n, b in files.items():
        where[n] = at, len(b)
        for i in range(0, len(b), 2048): sec[at] = b[i:i + 2048]; at += 1
    def entry(name, lba, size, folder):
        n = name.encode('latin1'); r = struct.pack('<BBIIII7sBBBHHB', 0, 0, lba, 0, size, 0, b'\0' * 7, 2 if folder else 0, 0, 0, 1, 0, len(n)) + n; r += b'\0' * (len(r) & 1); return bytes([len(r)]) + r[1:]
    def folder(lba, items): sec[lba] = b''.join(entry(*i) for i in [('\0', lba, 2048, True), ('\1', 20, 2048, True)] + items)
    folder(22, [(n[4:] + ';1', *where[n], False) for n in files if '/' in n]); folder(21, [(n + ';1', *where[n], False) for n in files if '/' not in n and n != 'SLES'] + [('JUN', 22, 2048, True)]); folder(20, [('RAY', 21, 2048, True), ('SLES;1', *where['SLES'], False)])
    sec[16] = b'\1CD001\1\0' + b'\0' * 148 + entry('\0', 20, 2048, True)
    with open(path, 'wb') as f:
        for n in range(at): f.write(b'\0' * 24 + sec.get(n, b'').ljust(2048, b'\0') + b'\0' * 280)

def launch(disc, out, *more):                          # the launcher keeps stdin open until the player cancels
    return subprocess.Popen([sys.executable, '-I', '-B', TOOL, disc, '--out', out, '--jobs', '2', '--launcher', *more], stdin=subprocess.PIPE, stdout=subprocess.PIPE)
def main():
    with tempfile.TemporaryDirectory() as t:
        disc = os.path.join(t, 'disc.bin'); image(disc, files()); found, sheets, joins = tool.collect(g.Disc(disc)); arts = [FOUND(*a) for a in found]; tiles = [a for a in arts if a.around]
        assert len(arts) - len(tiles) == 4 + 2 * 16 and len(tiles) == 3, 'found %d sprites and %d tiles' % (len(arts) - len(tiles), len(tiles))
        v = g.Vram(); left = v.put(0, 0, 1, 512, bytes(1030)); assert v.uploads[0].h == 511 and len(left) == 6, 'the game sends 511 rows of a sheet of 512 and goes on after row 512'
        letters = sheets[zlib.crc32(LETTERS)]['put']; assert len(letters) == 16 and all(list(q) == [(0, 0, 16, 16)] for q in letters.values()), 'a letter has a picture for each of the 16 colours of the texts'
        pals = {a.pal for a in arts}; want = lambda k: struct.unpack('<256H', palette(k)); assert want(21) in pals, 'a drawing in front of the backdrop has the colours of row 502'
        assert want(3)[80:96] in pals, 'a small effect has the 16 colours that its number says'
        first = arts[next(iter(letters.values()))[0, 0, 16, 16]].px; assert first == tuple(b >> 4 * i & 15 for y in range(16) for b in LETTERS[y * 256:y * 256 + 8] for i in (0, 1)), 'the big letters are not read from the first row of their sheet'
        # a made-up program that writes two drawings of 8 x 8 dots on its stack: 7 at dot 9; then, one place further, 9 at dot 0 after a loop that empties the rest
        op = lambda o, s, t, n: o << 26 | s << 21 | t << 16 | n & 0xFFFF; call = 3 << 26 | g.LOAD_IMAGE >> 2 & 0x3FFFFFF; sp, a0, a1, v0 = 29, 4, 5, 2; code = [op(9, sp, sp, -96)]
        for o, at, v in ((41, 80, 320), (41, 82, 0), (41, 84, 4), (41, 86, 8), (40, 25, 7)): code += [op(13, 0, v0, v), op(o, sp, v0, at)]
        code += [op(9, sp, a0, 80), call, op(9, sp, a1, 16), op(13, 0, 3, 63), op(9, sp, v0, 79), op(40, v0, 0, 0), op(9, 3, 3, -1), op(1, 3, 1, -3), op(9, v0, v0, -1), op(13, 0, v0, 9), op(40, sp, v0, 16), op(37, sp, v0, 80), op(9, v0, v0, 4), call, op(41, sp, v0, 80), 0x03E00008, 0]
        prog = bytearray(0x800) + struct.pack('<%dI' % len(code), *code); struct.pack_into('<I', prog, 0x18, g.DROPS); one = bytes(9) + b'\7' + bytes(54)
        assert [tuple(u) for u in g.drops(bytes(prog))] == [(320, 0, 4, 8, one), (324, 0, 4, 8, b'\t' + bytes(63))], 'the drops that the program draws are not read'
        assert g.drops(bytes(prog[:-8])) == [] and g.drops(bytes(0x900)) == [], 'another program has no drops'
        # 4 words x 1: a drawing of 16 colours on texels 0 to 7 (bytes 0 to 3), one of 256 on bytes 3 to 5, nothing on bytes 6 and 7
        two = dict(w=4, h=1, kinds=({(0, 0, 8, 1)}, {(3, 0, 3, 1)}), near=({(0, 0, 8, 1)}, {(3, 0, 3, 1)}))
        assert d.other_kind(two['w'], two['h'], 1, two['kinds'], two['near']) == bytes([1, 1, 1, 0, 0, 0, 0, 0]), 'in 256 colours only the bytes that drawings of 16 colours have for themselves are empty'
        assert d.other_kind(two['w'], two['h'], 0, two['kinds'], two['near']) == bytes([0] * 8 + [1] * 4 + [0] * 4), 'in 16 colours only the texels that drawings of 256 colours have for themselves are empty'
        for crc, s in sheets.items():                  # no drawing of the disc loses a dot
            for (m, _), put in s['put'].items():
                gone = d.other_kind(s['w'], s['h'], m, s['kinds'], s['near']); W = s['w'] * (2 if m else 4); assert not any(any(gone[r * W + x:r * W + x + w]) for x, y, w, h in put for r in range(y, y + h)), 'a drawing would be empty'
        for a in tiles:                                # the middle of its surroundings is the tile, and the tiles stand side by side on the map
            col = [a.pal[i] for i in a.px]; assert [a.around[(y + 16) * 48 + x + 16] for y in range(16) for x in range(16)] == col, 'a tile is not in the middle of its neighbours'
        middle = [a for a in tiles if any(a.around[16 * 48 + x] for x in range(16)) and any(a.around[16 * 48 + x] for x in range(32, 48))]; assert len(middle) == 1, 'the neighbours of a tile are not those of the map'
        out = os.path.join(t, 'pack'); t0 = time.time(); p = launch(disc, out, *sys.argv[1:]); lines = p.stdout.read().splitlines(); assert p.wait(60) == 0 and lines[-1].startswith(b'@1.000 '), lines[-3:]
        made = os.path.join(out, tool.TOOL.images); names = sorted(os.listdir(made)); print('whole run: %d pictures, %.1f s, last %r' % (len(names), time.time() - t0, lines[-1]))
        assert d.info(tool.TOOL, out)[0] == tool.VERSION and d.untouched(tool.TOOL, out) and os.path.isfile(os.path.join(out, 'status.txt'))
        for crc, s in sheets.items():
            if not any(m for m, _ in s['put']): continue      # 16 colours only: no index picture
            w, h, c, b = d.read_png(os.path.join(made, '%08x-index.png' % crc)); assert (w, h) == (s['w'] * 8, s['h'] * 4), 'the picture is not 4 times larger'
        crc, put = next((c, q) for c, s in sheets.items() for (m, _), q in s['put'].items() if m and any(k[2:] == (24, 24) for k in q)); x, y, _, _ = next(k for k in put if k[2:] == (24, 24))
        w, h, c, b = d.read_png(os.path.join(made, '%08x-index.png' % crc)); u = sheets[crc]; ink = lambda X, Y: b[((y * 4 + Y) * w + x * 4 + X) * c] != 0
        steps = {sum(ink(X, Y) for X in range(96)) for Y in range(48)}; assert len(steps) > 12, 'the outline of a round sprite is not rounded'          # 24 rows of square texels give 12 widths at most
        for bit in (0, 0x8000):                        # a slope: smooth, and what it adds over empty texels says that it is see-through
            col = [0x1234 | bit if y > 4 + x // 4 else 0 for y in range(16) for x in range(16)]; big = d.outline(col, 16, 16); top = [next(Y for Y in range(64) if big[Y * 64 + X]) for X in range(12, 52)]
            grown = {big[Y * 64 + X] for Y in range(64) for X in range(64) if big[Y * 64 + X] and not col[Y // 4 * 16 + X // 4]}
            assert max(abs(p - q) for p, q in zip(top, top[1:])) <= 2 and grown == {2 if bit else 1}, 'the outline of a slope keeps its steps, or its added dots have the wrong transparency'
        flat = lambda c: d.Art(16, 16, (1,) * 256, (0, c) + (0,) * 254); pic = lambda v: [bytes((v, v, v, 255)) * 64] * 64      # three tiles of one colour that the model made different
        hd = {0: pic(100), 1: pic(110), 2: pic(100)}
        with multiprocessing.Pool(2) as pool: tool.join_tiles({(0, 1, 0): 5, (1, 2, 0): 5}, [flat(0x3DEF), flat(0x3DEF), flat(0x7FFF)], hd, d.Report(False), pool, 0, 1)
        row = hd[0][30] + hd[1][30]; line = [row[x * 4] for x in range(128)]; assert max(abs(p - q) for p, q in zip(line, line[1:])) <= 2 and line[0] == 100 and line[127] == 110 and hd[2] == pic(100), 'a line between two tiles, or a border that the original has was moved'
        try_out = os.path.join(t, 'cancel'); p = launch(disc, try_out); p.stdout.readline(); t0 = time.time(); p.stdin.close(); p.stdout.read(); rc = p.wait(20); left = os.path.isdir(try_out) and os.listdir(try_out)
        assert rc != 0 and not left, 'cancel: rc %d, left behind %r' % (rc, left); print('cancel: rc %d after %.1f s, nothing left' % (rc, time.time() - t0))
        theirs = os.path.join(t, 'theirs', tool.TOOL.images); os.makedirs(theirs); open(os.path.join(theirs, 'mine.png'), 'w').close(); p = launch(disc, os.path.dirname(theirs)); p.stdout.read(); assert p.wait(60) != 0 and os.listdir(theirs) == ['mine.png'], "the player's own pack was touched"
        extra = os.path.join(made, '12345678-index.png'); open(extra, 'w').close(); os.utime(extra, (time.time() + 60,) * 2); p = launch(disc, out); p.stdout.read(); assert p.wait(60) == 0 and any(f.startswith('your-pictures-') for f in os.listdir(out)), "the player's pictures were not kept aside"
        if '--ai' in sys.argv: assert b'pass 2 (AI)' in lines[-1] or b'Pass 2 left out' in lines[-1], lines[-1]
    print('rayman_hdpack self test: OK')
if __name__ == '__main__': main()
