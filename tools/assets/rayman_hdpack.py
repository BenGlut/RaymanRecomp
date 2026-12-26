#!/usr/bin/env python3
"""rayman_hdpack.py - make an HD texture pack for Rayman (PS1, Europe) from your own disc. Python 3, standard library only.

  rayman_hdpack.py <disc.cue | disc.bin> --out <pack dir> [--ai [<Real-ESRGAN dir>]] [--gpu N] [--jobs N]

The launcher runs it for you: Mods page, "HD Textures (from your disc)". This is the command line version.
Every sprite and every tile is made 4 times larger, alone and with its own colours. Keep the pack on your machine: it is made from the
game's artwork. This tool contains no game data. The two passes are explained in dualpass.py; pass 2 (--ai) needs a graphics card.

Files read by psxrecomp: Hashes.ini + rayman-texture-replacements/TTTTTTTT-*.png, T = CRC-32 of the sheet that the game uploads.
  T-index.png     red = palette index: one picture follows every palette. Pass 1 only.
  T-PPPPPPPP.png  colours, for one palette (P = CRC-32 of the palette). It wins over T-index.
A tile is enlarged with the neighbours it has most often on the maps of its world, so that the drawing goes on from one tile to the next."""
import sys, os, re, argparse, collections, multiprocessing, shutil, struct, tempfile, time, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rayman_gfx as g
from dualpass import *
VERSION = 2      # raise it when the pictures change: the launcher then makes the pack again
IMAGES = 'rayman-texture-replacements'
PAGE = 1024      # the AI works on pages of this size, filled with sprites
# a drawing: w, h, its indices, its palette, and for a tile the 48 x 48 colours of the tile and its 8 neighbours, and what is drawn around it on
# the maps: ((24 x 24 bytes, 1 = drawn: the tile and 4 texels around it), how often)
Art = collections.namedtuple('Art', 'w h px pal around rims', defaults=(None, None))
crc_words = lambda p: zlib.crc32(struct.pack('<%dH' % len(p), *p))

def surroundings(maps, empty=lambda t: not t):
    """for each tile number, the 3 x 3 square of the maps that shows its most usual neighbours, and how often it has each square. A neighbour without
    a picture counts a quarter: a tile made beside nothing has a dark border, which shows where it does have a neighbour"""
    side = collections.defaultdict(collections.Counter); at = collections.defaultdict(dict); squares = collections.defaultdict(collections.Counter); steps = ((-1, 0), (1, 0), (0, -1), (0, 1))
    def cells(W, H, m):
        for y in range(H):
            for x in range(W):
                if m[y * W + x]: yield m[y * W + x], x, y
    get = lambda W, H, m, x, y: m[y * W + x] if 0 <= x < W and 0 <= y < H else 0
    for k in maps:
        for t, x, y in cells(*k):
            for s, (dx, dy) in enumerate(steps): side[t][s, get(*k, x + dx, y + dy)] += 1
    for k in maps:
        for t, x, y in cells(*k):
            score = sum(side[t][s, q] / (4 if empty(q) else 1) for s, (dx, dy) in enumerate(steps) for q in [get(*k, x + dx, y + dy)])
            square = tuple(get(*k, x + dx, y + dy) for dy in (-1, 0, 1) for dx in (-1, 0, 1)); squares[t][square] += 1
            if score > at[t].get('score', -1): at[t] = dict(score=score, square=square)
    return {t: (v['square'], squares[t]) for t, v in at.items()}

def collect(disc, only=None):
    """-> (arts, sheets, joins): joins = {(art, art to its right or below it, 0 right / 1 below): how often the maps show it}, sheets = {crc: dict(w, h, data, put={(mode, palette): {(x, y, w, h): number of the art}},
    kinds=[places of the drawings of 16 colours, of 256], near=[the same, with those that another sheet covers], drop=a drop or a flake, alone on its
    sheet)}, x and w in texels"""
    game = g.Game(disc); arts = {}; sheets = {}; joins = collections.Counter(); kinds = collections.defaultdict(lambda: (set(), set())); near_by = collections.defaultdict(lambda: (set(), set()))
    def put(v, live, s, pals, around=None, rims=None):          # -> its number, or None: in no sheet of this moment, or nothing to see
        k = 2 if s.mode else 4; hit = None
        for crc, u in live:
            x0, x1 = max(s.x, u.x * k), min(s.x + s.w, (u.x + u.w) * k); y0, y1 = max(s.y, u.y), min(s.y + s.h, u.y + u.h)
            if x0 < x1 and y0 < y1: near_by[crc][s.mode].add((x0 - u.x * k, y0 - u.y, x1 - x0, y1 - y0))
            if u.x * k <= s.x and s.x + s.w <= (u.x + u.w) * k and u.y <= s.y and s.y + s.h <= u.y + u.h: hit = crc, u
        if not hit: return None
        a = None; kinds[hit[0]][s.mode].add((s.x - hit[1].x * k, s.y - hit[1].y, s.w, s.h))
        px = tuple(v.texels(s.x, s.y, s.w, s.h, s.mode)); crc, u = hit
        for pal in pals:
            if not any(pal[i] for i in px): continue
            a = arts.setdefault(Art(s.w, s.h, px, pal, around, rims), len(arts)); sheet = sheets.setdefault(crc, dict(w=u.w, h=u.h, data=u.data, put={}))
            sheet['put'].setdefault((s.mode, pal), {})[s.x - u.x * k, s.y - u.y, s.w, s.h] = a
        return a
    alive = lambda v: [(zlib.crc32(u.data), u) for u in v.uploads if u.h > 1 and not (u.x == 768 and u.y >= 490)]
    for v, sprites in game.screens():
        live = alive(v)
        for s in sprites: put(v, live, s, game.inks if s in game.text else [v.palette(768 + 16 * s.ink, s.clut, 256 if s.mode else 16)])
    for u in game.drops: sheets[zlib.crc32(u.data)] = dict(w=u.w, h=u.h, data=u.data, put={}, drop=Art(8, 8, tuple(u.data), tuple(game.base.palette(768, 490, 256))))
    for world in g.WORLDS:
        levels = [n for n in range(1, 30) if 'RAY/%s/%s%02d.XXX' % (world, world, n) in disc.files and (not only or (world, n) in only)]
        if not levels: continue
        every = {n: game.level(world, n) for n in levels}; full = {t for v, _, tiles, _ in every.values() for t, s in tiles for p in [v.palette(768, s.clut, 256)] if any(p[i] for i in v.texels(s.x, s.y, 16, 16, 1))}; around = {}; near = surroundings([v[3] for v in every.values()], lambda t: t not in full)
        for n, (v, sprites, tiles, (W, H, m)) in every.items():
            live = alive(v); place = dict(tiles); seen = {}; art = {}; drawn = {}
            def tile(t):                              # the colours of a tile, 256 of them; an empty one for a number without a picture
                if t not in seen:
                    s = place.get(t); p = v.palette(768, s.clut, 256) if s else None; seen[t] = [p[i] for i in v.texels(s.x, s.y, 16, 16, 1)] if s else [0] * 256
                return seen[t]
            def shape(t):                             # what is drawn of a tile: 16 rows of 16 bytes
                if t not in drawn: b = bytes(map(bool, tile(t))); drawn[t] = [b[i:i + 16] for i in range(0, 256, 16)]
                return drawn[t]
            def rim(q): return b''.join(shape(q[y])[r][12:] + shape(q[y + 1])[r] + shape(q[y + 2])[r][:4] for y, rs in ((0, range(12, 16)), (3, range(16)), (6, range(4))) for r in rs)
            for s in sprites - game.text: put(v, live, s, [v.palette(768 + 16 * s.ink, s.clut, 256 if s.mode else 16)])
            for t, s in tiles:
                sq = [tile(q) for q in near[t][0]] if t in near else None
                if t in near and t not in around:
                    rims = collections.Counter()
                    for q, k in near[t][1].items(): rims[rim(q)] += k
                    around[t] = tuple(sorted(rims.items()))
                art[t] = put(v, live, s, [v.palette(768, s.clut, 256)], sq and tuple(sq[y // 16 * 3 + x // 16][y % 16 * 16 + x % 16] for y in range(48) for x in range(48)), around.get(t))
            now = [art.get(t) for t in m]
            for i, a in enumerate(now):
                if a is None: continue
                if (i + 1) % W and now[i + 1] is not None: joins[a, now[i + 1], 0] += 1
                if i + W < W * H and now[i + W] is not None: joins[a, now[i + W], 1] += 1
    for crc, s in sheets.items(): s['kinds'] = kinds[crc]; s['near'] = near_by[crc]
    return list(arts), sheets, joins

def edge(a):
    """texels around a drawing: a tile has its whole neighbours, more than the model looks at (18 pixels of its x2 picture)"""
    return 16 if a.around else PAD

def wide(a):
    """the colours of a drawing with its surroundings: a tile has its neighbours, a sprite repeats its border"""
    if a.around: return list(a.around)
    col = [a.pal[i] for i in a.px]; xs = [min(max(x, 0), a.w - 1) for x in range(-PAD, a.w + PAD)]
    return [col[min(max(y, 0), a.h - 1) * a.w + x] for y in range(-PAD, a.h + PAD) for x in xs]

def inside(big, W, a, n, step=1):
    """cut the border off a picture n times larger"""
    e = edge(a); return [big[(y * W + e * n) * step:(y * W + (e + a.w) * n) * step] for y in range(e * n, (e + a.h) * n)]

def plain(a):
    """pass 1, x4 -> rows of palette indices"""
    e = edge(a); W, H = a.w + 2 * e, a.h + 2 * e; pal = a.pal; col = wide(a); xs = [min(max(x, 0), a.w - 1) for x in range(-PAD, a.w + PAD)]
    # a value is an index of the palette, or 1000 + a colour of a neighbour
    val = [1000 + c for c in col]
    for y in range(a.h):
        for x in range(a.w): val[(y + e) * W + x + e] = a.px[y * a.w + x]
    if not a.around: val = [a.px[min(max(y, 0), a.h - 1) * a.w + x] for y in range(-PAD, a.h + PAD) for x in xs]
    near = nearness(lambda v: v - 1000 if v >= 1000 else pal[v]); big = scale2x(scale2x(val, W, H, near), W * 2, H * 2, near); memo = {}
    def own(v):                                       # a neighbour's colour that came in: the nearest one of this palette
        if v < 1000: return v
        if v not in memo:
            c = v - 1000; f = lambda q: (q & 31, q >> 5 & 31, q >> 10 & 31); r = f(c)
            memo[v] = min(set(a.px), key=lambda i: ((pal[i] == 0) != (c == 0), sum((p - q) ** 2 for p, q in zip(f(pal[i]), r))))
        return memo[v]
    return [bytes(map(own, r)) for r in inside(big, W * 4, a, 4)]

def before(a):
    """pass 1 at x2 on the padded colours -> RGB rows for a page of the AI"""
    e = edge(a); W, H = a.w + 2 * e, a.h + 2 * e; big = scale2x(fill(wide(a), W, H), W, H, nearness(lambda v: v)); tab = {v: c16(v)[:3] for v in set(big)}
    return [b''.join([tab[v] for v in big[y * W * 2:(y + 1) * W * 2]]) for y in range(H * 2)]

def tile_outline(a):
    """the outline of a tile, for all that it has around it on the maps: a dot of the tile goes only when nine uses in ten want it away (a hole
    between two tiles shows more than a corner that is not round), a dot is added when half of them want it. As outline(), in rows"""
    bit = 0x8001 if any(a.pal[i] & 0x8000 for i in a.px) else 1; total = sum(n for _, n in a.rims); votes = [0] * 4096; most = a.rims
    if len(most) > 12: most = sorted(most, key=lambda r: -r[1])[:12]; total = sum(n for _, n in most)
    for rim, n in most:
        big = outline([bit * v for v in rim], 24, 24); rows = [big[(y + 16) * 96 + 16:(y + 16) * 96 + 80] for y in range(64)] if big else [b'\1' * 64] * 64
        votes = [v + (n if d else 0) for v, d in zip(votes, b''.join(rows))]
    own = [a.pal[i] != 0 for i in a.px]; new = 2 if bit > 1 else 1
    out = bytes((votes[i] * 10 > total) if own[i // 256 * 16 + i % 64 // 4] else new * (votes[i] * 2 >= total) for i in range(4096))
    return None if all(own) and all(out) else [out[i:i + 64] for i in range(0, 4096, 64)]

def after(job):
    """the AI's picture of one drawing, padded, RGB x4 -> RGBA rows, with its average colours and a sharp transparency"""
    a, rgb = job; e = edge(a); W, H = a.w + 2 * e, a.h + 2 * e; b = [bytearray(rgb[k::3]) for k in range(3)]; col = wide(a); look = [c16(v) for v in fill(list(col), W, H)]
    look = [v for r in inside(look, W, a, 1) for v in r]; o = e * 4
    # a tile keeps the model's colours: its neighbours were made in the same way, and a correction tile by tile shows the joints
    if not a.around: keep_colour(b, W * 4, o * W * 4 + o, a.w * 4, a.h * 4, means([bytes([v[k] for v in look]) for k in range(3)], a.w, 0, a.w, a.h, 16))
    draw = tile_outline(a) if a.rims else outline(col, W, H)
    if draw and not a.rims: draw = inside(draw, W * 4, a, 4)
    rows = []
    for y in range(a.h * 4):
        r = bytearray(b'\xff' * (a.w * 16)); s = (y + o) * W * 4 + o
        for k in range(3): r[k::4] = b[k][s:s + a.w * 4]
        if draw:
            for x, v in enumerate(draw[y]):
                if not v: r[x * 4:x * 4 + 4] = b'\0\0\0\0'
                elif v == 2: r[x * 4 + 3] = 127     # see-through, over a texel that is empty on the disc
        rows.append(bytes(r))
    return rows

# A tile has many neighbours on the maps, and was enlarged beside its most usual ones only: half of the joints of a map are between two pictures
# that do not know each other, and show a line. So both sides of a border move to each other, by the average that all their joints ask for.
SIDES = [range(0, 256, 16), range(15, 256, 16), range(0, 16), range(240, 256)]       # the texels at the left, right, top and bottom border
FADE = 16        # a correction ends after so many pixels
def border(rows, s):
    """the average colour of the 16 texels at a border of a picture of 64 x 64"""
    line = [rows[y][:4] if s == 0 else rows[y][-4:] for y in range(64)] if s < 2 else [rows[0 if s == 2 else 63][x:x + 4] for x in range(0, 256, 4)]
    out = []
    for i in range(0, 64, 4):
        q = [p for p in line[i:i + 4] if p[3]]; out.append(tuple(sum(p[k] for p in q) / len(q) for k in range(3)) if q else None)
    return out

def agree(job):
    """how much every border must change: {(tile, side): 16 colours}. job: joins, the colours of the originals, the borders of the pictures"""
    joins, own, now = job; near = collections.defaultdict(list); uses = collections.Counter()
    for (a, b, d), n in joins.items():
        i, j = (a, 1 + 2 * d), (b, 2 * d); uses[i] += n; uses[j] += n; w = []
        for p, q, e, f in zip(SIDES[i[1]], SIDES[j[1]], now[i], now[j]):       # where the original has a step of two colour levels, the picture keeps it
            p, q = own[a][p], own[b][q]; w.append(n * max(0, 1 - sum(abs(x - y) for x, y in zip(c16(p), c16(q))) / 48) if p and q and e and f else 0)
        if any(w): near[i].append((j, w)); near[j].append((i, w))
    nil = (0., 0., 0.); off = {z: [nil] * 16 for z in near}
    for _ in range(20):
        new = {}
        for z, v in near.items():
            e = now[z]; o = []
            for i in range(16):
                t = .1 * uses[z]; r = g_ = b = 0; x, y, c = e[i] or nil
                for u, w in v:
                    k = w[i]
                    if k: t += k; p = now[u][i]; q = off[u][i]; r += k * (p[0] + q[0] - x); g_ += k * (p[1] + q[1] - y); b += k * (p[2] + q[2] - c)
                p = off[z][i]; o.append(tuple(max(-16., min(16., (m + n / t) / 2)) for m, n in zip(p, (r, g_, b))))
            new[z] = o
        off = new
    return off

def join(job):
    """move the borders of a tile's picture"""
    n, rows, off = job; f = [(1 - i / FADE) ** 2 * (1 + 2 * i / FADE) for i in range(FADE)] + [0] * (64 - FADE); lines = []
    for o in off:                                     # 16 texels -> 64 pixels, without steps
        q = [((i + .5) / 4 - .5) for i in range(64)]; q = [(int(max(v, 0)), max(v, 0) % 1) for v in q]
        lines.append(o and [tuple(a * (1 - t) + b * t for a, b in zip(o[i], o[min(i + 1, 15)])) for i, t in q])
    out = []
    for y in range(64):
        r = bytearray(rows[y])
        for x in range(64):
            v = [(w, l[i]) for w, l, i in ((f[x], lines[0], y), (f[63 - x], lines[1], y), (f[y], lines[2], x), (f[63 - y], lines[3], x)) if w and l]
            if not v or not r[x * 4 + 3]: continue
            t = max(1, sum(w for w, _ in v))
            for k in range(3): r[x * 4 + k] = max(0, min(255, round(r[x * 4 + k] + sum(w * c[k] for w, c in v) / t)))
        out.append(bytes(r))
    return n, out

def join_tiles(arts, joins, hd, say, pool, p0, p1):
    """put the borders of the tiles in agreement, in hd"""
    joins = {k: n for k, n in joins.items() if hd.get(k[0]) and hd.get(k[1])}; top = {}
    def root(a):
        while top.setdefault(a, a) != a: a = top[a]
        return a
    for a, b, _ in joins: top[root(a)] = root(b)
    group = collections.defaultdict(dict)             # the tiles of one world
    for k, n in joins.items(): group[root(k[0])][k] = n
    jobs = []
    for q in group.values():
        t = {a for k in q for a in k[:2]}; jobs.append((q, {a: [arts[a].pal[i] for i in arts[a].px] for a in t}, {(a, s): border(hd[a], s) for a in t for s in range(4)}))
    jobs.sort(key=lambda j: -len(j[0])); off = {}
    for part in say.pool(pool.imap_unordered(agree, jobs), len(jobs), p0, (p0 + p1) / 2, 'Finishing: tiles'): off.update(part)
    todo = [(a, hd[a], [off.get((a, s)) for s in range(4)]) for a in sorted({a for a, _ in off})]
    hd.update(say.pool(pool.imap_unordered(join, todo), len(todo), (p0 + p1) / 2, p1, 'Finishing: tiles'))

def pages(arts):
    """place every padded drawing on pages, x2 -> [(height, [(number, x, y)])]"""
    out = []; x = y = row = 0; now = []
    for n in sorted(range(len(arts)), key=lambda n: (-arts[n].h - 2 * edge(arts[n]), -arts[n].w)):
        w, h = (arts[n].w + 2 * edge(arts[n])) * 2, (arts[n].h + 2 * edge(arts[n])) * 2
        if x + w > PAGE: x = 0; y += row; row = 0
        if y + h > PAGE: out.append(now); now = []; x = y = row = 0
        now.append((n, x, y)); x += w; row = max(row, h)
    return out + [now]

def write_page(job):
    path, items = job; b = bytearray(b'\x80\x80\x80\xff' * (PAGE * PAGE))
    for a, x, y in items:
        w = (a.w + 2 * edge(a)) * 2
        for r, row in enumerate(before(a)):
            s = ((y + r) * PAGE + x) * 4
            for k in range(3): b[s + k:s + k + w * 4:4] = row[k::3]
    png(path, PAGE, PAGE, bytes(b)); return 1

def read_page(job):
    """-> [(number, RGBA rows or None when the card returned a damaged picture)]"""
    src, dst, items = job; W, H, c, b = read_png(dst); sw, sh, sc, sb = read_png(src); out = []
    if (W, H) != (PAGE * 2, PAGE * 2): raise ValueError('unexpected size: ' + dst)
    for n, a, x, y in items:
        w, h = (a.w + 2 * edge(a)) * 2, (a.h + 2 * edge(a)) * 2
        cut = lambda d, S, c, m: b''.join(d[((y * m + r) * S + x * m) * c:((y * m + r) * S + (x + w) * m) * c] for r in range(h * m))
        big, small = cut(b, W, c, 2), cut(sb, sw, sc, 1)
        if c == 4: big = b''.join(big[i:i + 3] for i in range(0, len(big), 4))
        out.append((n, None if damaged([big[k::3] for k in range(3)], w * 2, (w, h, sc, small)) else after((a, big))))
    return out

def other_kind(sheet, mode):
    """1 for each texel of a sheet that only drawings of the other kind (16 or 256 colours) use, by the game's own tables of all the levels. Read in
    this kind it is noise. A texel that both kinds use, or that no table names, stays 0"""
    W = sheet['w'] * (2 if mode else 4); m = bytearray(W * sheet['h'])
    def fill(places, v):
        for x, y, w, h in places:
            for r in range(y, y + h): m[r * W + x:r * W + x + w] = v * w
    fill([((x + 1) // 2, y, (x + w) // 2 - (x + 1) // 2, h) if mode else (x * 2, y, w * 2, h) for x, y, w, h in sheet['kinds'][1 - mode]], b'\1')
    fill(sheet['near'][mode], b'\0'); return bytes(m)

NOTHING = b'\0' * 16
def write_sheet(job):
    """one picture of a sheet: base = the sheet with square texels, then the drawings, the largest last. The places in away stay empty: they are
    half of a picture, and the game keeps the pictures in memory, compressed"""
    path, w, h, data, mode, pal, put, away = job; tw = w * (2 if mode else 4); W = tw * 4
    px = data if mode else bytes(v for b in data for v in (b & 15, b >> 4)); size = 1 if pal is None else 4; tab = None if pal is None else [c16(c) for c in pal]; rows = []
    for y in range(h):
        r = px[y * tw:(y + 1) * tw]
        r = b''.join([bytes((v,)) * 4 for v in r] if tab is None else [NOTHING if o else tab[v] * 4 for v, o in zip(r, away[y * tw:(y + 1) * tw])]); rows += [bytearray(r) for _ in range(4)]
    for (x, y, aw, ah), art in sorted(put, key=lambda p: p[0][2] * p[0][3]):
        for r, row in enumerate(art): rows[y * 4 + r][x * 4 * size:(x + aw) * 4 * size] = row
    b = b''.join(rows)
    if pal is None: v = bytearray(b'\0\0\0\xff' * len(b)); v[::4] = b; b = bytes(v)
    png(path, W, h * 4, b); return 1

# The AI's colours are rounded to multiples of 3: one level of 255 away at most, and less memory in the game, which keeps the pictures compressed.
# 127 is a value of the transparency.
ROUND = bytes(v if v == 127 else (v + 1) // 3 * 3 for v in range(256))

def pack_1(arts, sheets, out, say, pool, p0, p1):
    rows = say.pool(pool.imap(plain, arts), len(arts), p0, p0 + (p1 - p0) * .8, 'Pass 1: clean-up')
    # the index picture serves the draws of 256 colours; those of 16 colours need one picture for each palette
    jobs = [(os.path.join(out, '%08x-index.png' % crc), s['w'], s['h'], s['data'], 1, None, [(k, rows[n]) for (m, _), put in s['put'].items() if m for k, n in put.items()], None) for crc, s in sheets.items() if 'drop' not in s]
    # a drop has two to 25 dots, too few for the AI: pass 1 rounds it, and the index picture follows the colours of every level
    jobs += [(os.path.join(out, '%08x-index.png' % crc), s['w'], s['h'], s['data'], 1, None, [((0, 0, 8, 8), plain(s['drop']))], None) for crc, s in sheets.items() if 'drop' in s]
    gone = {(crc, m): other_kind(s, m) for crc, s in sheets.items() for m in {m for m, _ in s['put']}}
    for crc, s in sheets.items():
        for (m, pal), put in s['put'].items():
            if not m: tab = [c16(c) for c in pal]; jobs.append((os.path.join(out, '%08x-%08x.png' % (crc, crc_words(pal))), s['w'], s['h'], s['data'], 0, pal, [(k, [b''.join([tab[v] for v in r]) for r in rows[n]]) for k, n in put.items()], gone[crc, 0]))
    say.pool(pool.imap_unordered(write_sheet, jobs), len(jobs), p0 + (p1 - p0) * .8, p1, 'Pass 1: sheets'); return rows

def pack_2(exe, arts, sheets, joins, rows, out, say, tmp, pool, p0, p1, p2, gpu=None):
    """-> (pictures, damaged drawings, what failed or None, note or None)"""
    src = os.path.join(tmp, 'src'); os.makedirs(src); page = pages(arts); name = lambda i: '%04d.png' % i
    n = len(say.pool(pool.imap_unordered(write_page, [(os.path.join(src, name(i)), [(arts[k], x, y) for k, x, y in p]) for i, p in enumerate(page)]), len(page), p0, p1, 'Preparing pass 2'))
    say(p1, 'Pass 2: testing the graphics card', True); found = cards(exe, say, tmp); what = []
    if gpu is not None: todo = [(gpu, dict(found).get(gpu, 'graphics card %d' % gpu))]
    else: todo = found[:1] + [c for c in found if c[1] != found[0][1]][:1] or [(None, 'the graphics card')]
    for turn, (card, title) in enumerate(todo):
        if turn: say(p1, 'Pass 2: testing ' + title, True)
        dst = os.path.join(tmp, 'dst-%d' % turn); os.makedirs(dst); why = try_card(exe, card, say, tmp); hd = {}
        if not why:
            done = lambda: len(os.listdir(dst)); say(p1, 'Pass 2: AI', True)
            code, err = ask_ai(exe, card, src, dst, say, lambda: say(p1 + (p2 - p1) * done() / n, 'Pass 2: AI: %d of %d' % (done(), n)))
            if LOST.decode() in err: why = 'the graphics card stopped (Vulkan error -4) after %d of %d pictures' % (done(), n)
            elif code or done() != n: why = 'Real-ESRGAN failed (%d of %d pictures): %s' % (done(), n, last(code, err))
            else:
                for part in say.pool(pool.imap_unordered(read_page, [(os.path.join(src, name(i)), os.path.join(dst, name(i)), [(k, arts[k], x, y) for k, x, y in p]) for i, p in enumerate(page)]), n, p2, p2 + (.95 - p2) * .6, 'Finishing'): hd.update(part)
                bad = sum(v is None for v in hd.values())
                if bad * 20 > max(len(arts), 20): why = 'the graphics card returned damaged pictures (%d of %d)' % (bad, len(arts))
        if not why: break
        what.append((title, why)); print('pass 2 on %s: %s' % (title, why), file=sys.stderr, flush=True)
    else: return 0, 0, '. '.join('%s: %s' % w for w in what) + '. Pass 2 needs a graphics card with Vulkan or Metal', None
    join_tiles(arts, joins, hd, say, pool, p2 + (.95 - p2) * .6, p2 + (.95 - p2) * .7)
    def art(k, pal):
        if hd[k]: return [r.translate(ROUND) for r in hd[k]]
        tab = [c16(c) for c in pal]; return [b''.join([tab[v] for v in r]) for r in rows[k]]
    gone = {(crc, m): other_kind(s, m) for crc, s in sheets.items() for m in {m for m, _ in s['put']}}
    jobs = ((os.path.join(out, '%08x-%08x.png' % (crc, crc_words(pal))), s['w'], s['h'], s['data'], m, pal, [(k, art(q, pal)) for k, q in put.items()], gone[crc, m]) for crc, s in sheets.items() for (m, pal), put in s['put'].items())
    total = sum(len(s['put']) for s in sheets.values()); say.pool(pool.imap_unordered(write_sheet, jobs), total, p2 + (.95 - p2) * .7, .98, 'Pass 2: sheets'); say.card = title
    return total, bad, None, '%s was used, because %s failed: %s' % (title, what[0][0], what[0][1]) if what else None

def head(out):
    try:
        with open(os.path.join(out, 'Hashes.ini'), encoding='utf-8', errors='replace') as f: return f.read(400)
    except OSError: return ''
def is_ours(out): return 'made by rayman_hdpack.py' in head(out)
def info(out):
    """(version, passes) of a pack that this tool made, else (0, 0)"""
    m = re.search(r'version=(\d+) passes=(\d)', head(out)); return (int(m[1]), int(m[2])) if m and is_ours(out) else (0, 0)
def untouched(folder):
    """true when the pack is as this tool left it: no other file and no picture newer than Hashes.ini, which is written last"""
    try:
        t = os.stat(os.path.join(folder, 'Hashes.ini')).st_mtime + 2
        return all(re.fullmatch(r'[0-9a-f]{8}-([0-9a-f]{8}|index)\.png', e.name) and e.stat().st_mtime <= t for e in os.scandir(os.path.join(folder, IMAGES)))
    except OSError: return False
def write_ini(folder, passes, failed=False, gpu=None, card=None):
    with open(os.path.join(folder, 'Hashes.ini'), 'w') as f:
        f.write('; Rayman HD textures, made by rayman_hdpack.py from your own disc\n; version=%d passes=%d%s gpu=%s\n' % (VERSION, passes, ' ai=failed' if failed else '', 'auto' if gpu is None else gpu))
        if card: f.write('; pass 2 on: %s\n' % card)

def build(a, say, tmp, pool):
    """make the pictures in tmp/new; returns (number of passes, why pass 2 is missing or not complete, or None, worth another try)"""
    new = os.path.join(tmp, 'new'); os.makedirs(new); exe = why = None; again = False
    if a.ai:
        try:
            exe = find_ai(a.ai) if a.ai != 'download' else get_ai(a.ai_cache or os.path.join(a.out, 'tools'), say)
            if not exe: sys.exit('no realesrgan-ncnn-vulkan with models/%s-x2.bin in %s' % (MODEL, a.ai))
        except NoAI as e: why = str(e); again = isinstance(e, NoDownload)
    if why and a.launcher and is_ours(a.out): return 0, why, again           # a pass 1 pack is already there
    say(.1, 'Reading the disc', True)
    try: disc = g.Disc(a.source)
    except (OSError, ValueError, struct.error) as e: sys.exit(str(e))
    if 'RAY/RAY.XXX' not in disc.files: sys.exit('no RAY folder on this disc: is it Rayman (Europe)?')
    arts, sheets, joins = collect(disc, a.levels and [(v[:3], int(v[3:])) for v in a.levels.split(',')]); rows = pack_1(arts, sheets, new, say, pool, .12, .4 if exe else .97)
    if not exe: return 1, why, again
    n, bad, err, note = pack_2(exe, arts, sheets, joins, rows, new, say, tmp, pool, .4, .5, .75, a.gpu)
    if err: return 1, err, False
    note = [note] if note else []
    if bad: note.append('%d of %d drawings came back damaged from the graphics card and keep pass 1' % (bad, len(arts)))
    return 2, '. '.join(note) or None, False

def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument('source'); p.add_argument('--out', required=True); p.add_argument('--ai', nargs='?', const='download')
    p.add_argument('--gpu', type=int, help='graphics card for pass 2: 0, 1, 2... (default: the first real one, then another one when that one fails)')
    p.add_argument('--ai-cache', help='where the downloaded Real-ESRGAN is kept (default: <pack dir>/tools)')
    p.add_argument('--levels', help='only these levels, for a test: JUN01,JUN02'); p.add_argument('--launcher', action='store_true', help=argparse.SUPPRESS)
    p.add_argument('--jobs', type=int, default=max(1, (os.cpu_count() or 2) // 2)); a = p.parse_args(); out = os.path.join(a.out, IMAGES); say = Report(a.launcher)
    if os.path.isdir(out) and os.listdir(out) and not is_ours(a.out): sys.exit(out + ' holds a pack that this tool did not make: choose another folder, or move it away')
    os.makedirs(a.out, exist_ok=True)
    for d in os.listdir(a.out):                       # left by a run that was cut short
        if d.startswith('rayman-hd-'): shutil.rmtree(os.path.join(a.out, d), ignore_errors=True)
    with tempfile.TemporaryDirectory(prefix='rayman-hd-', dir=a.out) as tmp, multiprocessing.Pool(a.jobs) as pool:
        passes, why, again = build(a, say, tmp, pool)
        if why: why = ('Pass 2 left out: ' if passes < 2 else '') + ' '.join(why.split())
        if why and not a.launcher: print(why, file=sys.stderr)
        if passes:
            say(.99, 'Installing the pack', True); new = os.path.join(tmp, 'new')
            if os.path.isdir(out):                    # pictures that the player changed are kept aside
                os.rename(out, os.path.join(tmp, 'old') if untouched(a.out) else os.path.join(a.out, 'your-pictures-%d' % time.time()))
            os.rename(new, out); write_ini(a.out, passes, why and passes < 2 and not again, a.gpu, say.card)
    n = len(os.listdir(out)); text = '%d HD pictures, %s' % (n, 'pass 1 and pass 2 (AI)' + (' on ' + say.card if say.card else '') if passes == 2 else 'pass 1 only')
    if why: text += '. ' + why[:240]
    with open(os.path.join(a.out, 'status.txt'), 'w') as f: f.write(text + '\n')
    say(1, text, True)

if __name__ == '__main__':
    try: main()
    except KeyboardInterrupt: sys.exit('stopped')
