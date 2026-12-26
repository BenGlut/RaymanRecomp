#!/usr/bin/env python3
"""hd_seen.py <disc.cue> <pack folder> [JUN01 ...]: which pictures that the game drew have an HD version? The folder's dumps/ holds what the game drew, one
picture for each pair (sheet in video memory, colour table): plan word dump:1 of pilot.py. Each one is drawn again from the disc; a pair that the HD tool
does not know is listed with its size and place. 16-bit pictures (backgrounds, full screens, film) are never in it: they have no colour table."""
import collections, glob, os, re, sys
W = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(W, '..', 'assets')); sys.dont_write_bytecode = True
import rayman_gfx as g, rayman_hdpack as tool, dualpass as d
disc, pack, only = sys.argv[1], sys.argv[2], {(a[:3], int(a[3:])) for a in sys.argv[3:]}
arts, sheets, _ = tool.collect(g.Disc(disc), only or None); by_size = collections.defaultdict(list); rgb = lambda c: tuple((((c >> 5 * i) & 31) * 255 + 15) // 31 for i in range(3))
for crc, s in sheets.items(): by_size[s['w'], s['h']].append((crc, s))
name = re.compile(r'texupload-(ST)?P([48])-[0-9A-F]{16}-([0-9A-F]{16})-(\d+)x(\d+)-(\d+)-(\d+)-(\d+)x(\d+)-'); has = {f[:17] for f in os.listdir(os.path.join(pack, tool.TOOL.images))}
have, none, rough = [], {}, []
def same(s, mode, pal, x0, y0, w, h, c, px):
    """the crop of the sheet, in these colours, is the picture that the game drew"""
    b, row, table = s['data'], s['w'] * 2, [rgb(v) for v in pal]
    for y in range(h):
        for x in range(w):
            i = b[(y0 + y) * row + (x0 + x if mode else x0 + x >> 1)]
            if not mode: i = i >> (4 if x0 + x & 1 else 0) & 15
            at = (y * w + x) * c
            if pal[i] and tuple(px[at:at + 3]) != table[i] or c == 4 and (px[at + 3] == 0) != (pal[i] == 0): return False
    return True
for f in sorted(glob.glob(os.path.join(pack, 'dumps', '*.png'))):
    m = name.match(os.path.basename(f))
    if not m: none[os.path.basename(f)] = 'another kind of name'; continue
    mode = m[2] == '8'; sw, sh, x0, y0, w, h = map(int, m.groups()[3:]); _, _, c, px = d.read_png(f); hit = known = None
    for crc, s in by_size[sw, sh]:
        for (k, pal), put in s['put'].items():
            if bool(k) != mode or not same(s, k, pal, x0, y0, w, h, c, px): continue
            hit = crc, pal; exact = '%08x-%08x' % (crc, d.crc_words(pal)); known = exact in has or (mode and '%08x-index' % crc in {n[:14] for n in has})
            todo = {(x, y) for y in range(h) for x in range(w) if c < 4 or px[(y * w + x) * c + 3]}; n = len(todo)
            in_mode = lambda v, k: v * (2 if mode else 4) // (2 if k else 4)
            for X, Y, A, B in {(in_mode(x, k), y, in_mode(a, k), b) for (k, _), q in s['put'].items() for x, y, a, b in q}: todo -= {(x, y) for y in range(max(Y - y0, 0), min(Y + B - y0, h)) for x in range(max(X - x0, 0), min(X + A - x0, w))}
            if len(todo) * 50 > n: rough.append((100 * len(todo) // n, os.path.basename(f)))
            break
        if hit: break
    if hit and known: have.append(f)
    else: none[os.path.basename(f)] = ('no picture in the pack' if hit else 'sheet not known' if not by_size[sw, sh] else 'colours or contents not known') + f': {256 if mode else 16} colours, sheet {sw}x{sh}, place {x0},{y0} size {w}x{h}'
print(f'{len(have) + len(none)} pairs of sheet and colours drawn by the game: {len(have)} with an HD picture, {len(none)} without')
for f, why in none.items(): print('  -', why, '|', f)
print(f'{len(rough)} of them have dots that no redrawn picture covers (or dots of a neighbour that the game never drew: look at them)')
for r, f in sorted(rough, reverse=True): print(f'  - {r} % |', f)
