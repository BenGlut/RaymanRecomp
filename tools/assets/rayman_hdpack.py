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
import collections, functools, os, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rayman_gfx as g, dualpass as d
VERSION = 4      # raise it when the pictures change: the launcher then makes the pack again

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
            a = arts.setdefault((s.w, s.h, px, pal, around, rims), len(arts)); sheet = sheets.setdefault(crc, dict(w=u.w, h=u.h, data=u.data, put={}))
            sheet['put'].setdefault((s.mode, pal), {})[s.x - u.x * k, s.y - u.y, s.w, s.h] = a
        return a
    alive = lambda v: [(zlib.crc32(u.data), u) for u in v.uploads if u.h > 1 and not (u.x == 768 and u.y >= 490)]
    for v, sprites in game.screens():
        live = alive(v)
        for s in sprites: put(v, live, s, game.inks if s in game.text else [v.palette(768 + 16 * s.ink, s.clut, 256 if s.mode else 16)])
    for u in game.drops: sheets[zlib.crc32(u.data)] = dict(w=u.w, h=u.h, data=u.data, put={}, drop=(8, 8, tuple(u.data), tuple(game.base.palette(768, 490, 256))))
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

def tile_outline(a):
    """the outline of a tile, for all that it has around it on the maps: a dot of the tile goes only when nine uses in ten want it away (a hole
    between two tiles shows more than a corner that is not round), a dot is added when half of them want it. As outline(), in rows"""
    bit = 0x8001 if any(a.pal[i] & 0x8000 for i in a.px) else 1; total = sum(n for _, n in a.more); votes = [0] * 4096; most = a.more
    if len(most) > 12: most = sorted(most, key=lambda r: -r[1])[:12]; total = sum(n for _, n in most)
    for rim, n in most:
        big = d.outline([bit * v for v in rim], 24, 24); rows = [big[(y + 16) * 96 + 16:(y + 16) * 96 + 80] for y in range(64)] if big else [b'\1' * 64] * 64
        votes = [v + (n if on else 0) for v, on in zip(votes, b''.join(rows))]
    own = [a.pal[i] != 0 for i in a.px]; new = 2 if bit > 1 else 1
    out = bytes((votes[i] * 10 > total) if own[i // 256 * 16 + i % 64 // 4] else new * (votes[i] * 2 >= total) for i in range(4096))
    return None if all(own) and all(out) else [out[i:i + 64] for i in range(0, 4096, 64)]

# A tile has many neighbours on the maps, and was enlarged beside its most usual ones only: half of the joints of a map are between two pictures
# that do not know each other, and show a line. So both sides of a border move until the step over it is the one that the disc's colours ask for,
# the best for all the joints of the border, by how often the maps show them.
SIDES = [range(0, 256, 16), range(15, 256, 16), range(0, 16), range(240, 256)]       # the texels at the left, right, top and bottom border
FADE = 16        # a correction ends after so many pixels
SOFT = 24, 48    # a step of the disc up to the first is shading, from the second on a real edge of the drawing, which stays as it is
def share(v):
    """how much of a step between two texels of the disc shows between the two dots that meet there: measured inside the AI's pictures of 2315 tiles"""
    return v * min(.6, .25 + abs(v) * .0045)
def border(rows, s):
    """the average colour of the 16 texels at a border of a picture of 64 x 64"""
    line = [rows[y][:4] if s == 0 else rows[y][-4:] for y in range(64)] if s < 2 else [rows[0 if s == 2 else 63][x:x + 4] for x in range(0, 256, 4)]
    out = []
    for i in range(0, 64, 4):
        q = [p for p in line[i:i + 4] if p[3]]; out.append(tuple(sum(p[k] for p in q) / len(q) for k in range(3)) if q else None)
    return out

def along(a, b, both):
    """the steps from a to b, the mean of five texels along the border; None where one of the two is not drawn"""
    v = [tuple(x - y for x, y in zip(p, q)) if k else None for p, q, k in zip(a, b, both)]; out = []
    for i in range(16):
        q = [p for p in v[max(0, i - 2):i + 3] if p]; out.append(tuple(sum(p[c] for p in q) / len(q) for c in range(3)) if q else None)
    return out

def agree(job):
    """how much every border must change: {(tile, side): 16 colours}. job: joins, the colours of the originals, the borders of the pictures"""
    joins, own, now = job; near = collections.defaultdict(list); uses = collections.Counter(); disc = {}
    for (a, b, way), n in joins.items():
        i, j = (a, 1 + 2 * way), (b, 2 * way)
        for z in (i, j):
            if z not in disc: disc[z] = [d.c16(own[z[0]][p])[:3] if own[z[0]][p] else None for p in SIDES[z[1]]]
        both = [all(v) for v in zip(now[i], now[j], disc[i], disc[j])]
        if not any(both): continue
        uses[i] += n; uses[j] += n; ask = []
        for p, q in zip(along(now[i], now[j], both), along(disc[i], disc[j], both)):
            w = q and n * max(0, min(1, (SOFT[1] - max(map(abs, q))) / (SOFT[1] - SOFT[0]))); ask.append((w, tuple(share(y) - x for x, y in zip(p, q))) if w else None)
        if any(ask): near[i].append((j, ask)); near[j].append((i, [v and (v[0], tuple(-x for x in v[1])) for v in ask]))
    off = {z: [(0., 0., 0.)] * 16 for z in near}
    for _ in range(20):
        new = {}
        for z, v in near.items():
            o = []
            for i in range(16):
                t = .1 * uses[z]; r = g_ = b = 0
                for u, ask in v:
                    if ask[i]: k, p = ask[i]; q = off[u][i]; t += k; r += k * (q[0] + p[0]); g_ += k * (q[1] + p[1]); b += k * (q[2] + p[2])
                p = off[z][i]; o.append(tuple(max(-32., min(32., (m + n / t) / 2)) for m, n in zip(p, (r, g_, b))))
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

def join_tiles(joins, arts, hd, say, pool, p0, p1):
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

# The AI's colours are rounded to multiples of 3: one level of 255 away at most, and less memory in the game, which keeps the pictures compressed.
# 127 is a value of the transparency.
ROUND = bytes(v if v == 127 else (v + 1) // 3 * 3 for v in range(256))

def read(source, only, say):
    disc = g.Disc(source)
    if 'RAY/RAY.XXX' not in disc.files: raise ValueError('no RAY folder on this disc: is it Rayman (Europe)?')
    found, sheets, joins = collect(disc, only and [(v[:3], int(v[3:])) for v in only.split(',')]); arts = []
    # a tile keeps the model's colours: its neighbours were made in the same way, and a correction tile by tile shows the joints
    for w, h, px, pal, around, rims in found: arts.append(d.Art(w, h, px, pal, around, 16 if around else 0, flat=not around, line=tile_outline if rims else None, more=rims))
    for s in sheets.values():
        # the index picture serves the draws of 256 colours; those of 16 colours need one picture for each palette
        s['index'] = 1, {k: n for (m, _), put in s['put'].items() if m for k, n in put.items()}
        # a drop has two to 25 dots, too few for the AI: pass 1 rounds it, and the index picture follows the colours of every level
        if 'drop' in s: s['index'] = 1, {(0, 0, 8, 8): len(arts)}; arts.append(d.Art(*s['drop'], small=True))
        s['away'] = {m: d.other_kind(s['w'], s['h'], m, s['kinds'], s['near']) for m in {m for m, _ in s['put']}}
    TOOL.blend = functools.partial(join_tiles, joins); return arts, sheets

TOOL = d.Tool('Rayman', 'rayman_hdpack.py', VERSION, 'rayman-texture-replacements', read, __doc__, only=('--levels', 'only these levels, for a test: JUN01,JUN02'), shades=ROUND, thin=True)
if __name__ == '__main__': d.run(TOOL)
