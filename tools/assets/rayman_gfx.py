#!/usr/bin/env python3
"""rayman_gfx.py: where the pictures of Rayman (PS1, Europe) are, read from the player's own disc. Python 3, standard library only.

The game copies whole sheets to video memory as they are in its files. A sheet mixes many sprites; each sprite has a 20-byte descriptor in the
data of the game (RAY.XXX) or of the level: its page, its place, its size and its colour table. This file repeats the copies in a picture of the
video memory and lists the sprites, so that each one can be enlarged alone, with its own colours. No game data is in it.
How the game places its sheets: the decompilation https://github.com/rayman-decomp/rayman-ps1-decomp (CC0), checked against the running game."""
import collections, os, re, struct, zlib
WORLDS = ('JUN', 'MUS', 'MON', 'IMG', 'CAV', 'CAK')
Upload = collections.namedtuple('Upload', 'x y w h data')          # x, w in words of video memory
Sprite = collections.namedtuple('Sprite', 'x y w h mode clut ink', defaults=(0,))     # x, w in texels from the left edge of the video memory; clut = the row
#                                                                                     of its colours, ink = which 16 of that row for a drawing of 16 colours

FND_FILES, FND_OF_LEVEL = 0x801C5E8C, 0x801C35C8      # in the European program: the files of the backdrops, 36 bytes each; one number for each level, 30 a world
class Disc:
    """the files of a raw (2352 bytes a sector) data track"""
    def __init__(self, path):
        if path.lower().endswith('.cue'):
            m = re.search(r'FILE\s+"([^"]+)"', open(path, encoding='utf-8', errors='replace').read())
            if not m: raise ValueError('no FILE line in ' + path)
            path = os.path.join(os.path.dirname(os.path.abspath(path)), m[1])
        self.f = open(path, 'rb'); root = self.sector(16)
        if root[1:6] != b'CD001': raise ValueError(path + ' is not a raw (2352 bytes per sector) disc image')
        self.files = {}; self.walk(struct.unpack_from('<I', root, 158)[0], struct.unpack_from('<I', root, 166)[0], '')
    def sector(self, n): self.f.seek(n * 2352 + 24); return self.f.read(2048)
    def walk(self, lba, size, path):
        for s in range((size + 2047) // 2048):
            b = self.sector(lba + s); p = 0
            while p < 2048 and b[p]:
                r = b[p:p + b[p]]; p += b[p]; at, n = struct.unpack_from('<I', r, 2)[0], struct.unpack_from('<I', r, 10)[0]; name = r[33:33 + r[32]].decode('latin1').split(';')[0]
                if name in ('\0', '\1'): continue
                if r[25] & 2: self.walk(at, n, path + name + '/')
                else: self.files[path + name] = at, n
    def read(self, name):
        at, n = self.files[name]; return b''.join(self.sector(at + i) for i in range((n + 2047) // 2048))[:n]

def blocks(b):
    """the parts of a .XXX file: a count, that many offsets, the parts"""
    n = struct.unpack_from('<I', b)[0]; p = struct.unpack_from('<%dI' % n, b, 4) + (len(b),); return [b[p[i]:p[i + 1]] for i in range(n)]

def place(n):
    """Calcul_vram: the end of n bytes of pictures -> (page, row). Pages 0 and 1 are the narrow column, 64 words wide, the others are 128 wide"""
    r = (n >> 7) + (0x40 if n > 0x8DFFF else 0); page = 0 if r < 0x100 else (r >> 9) + 1; return page, r & 255 if page < 2 else r >> 1 & 255

class Vram:
    """a picture of the video memory, with the list of the copies that made it"""
    def __init__(self): self.b = bytearray(1024 * 512 * 2); self.uploads = []
    def copy(self): v = Vram(); v.b[:] = self.b; v.uploads = list(self.uploads); return v
    def put(self, x, y, w, h, data):
        n = w * h * 2
        if n <= 0: return data
        if len(data) < n: data = data + b'\0' * (n - len(data))
        rest = data[n:]; h = min(h, 511)                  # LoadImage of Sony's library never sends more than 511 rows
        for r in range(h): self.b[((y + r) * 1024 + x) * 2:((y + r) * 1024 + x + w) * 2] = data[r * w * 2:(r + 1) * w * 2]
        self.uploads.append(Upload(x, y, w, h, bytes(data[:w * h * 2]))); return rest
    def sheet(self, first, last, y0, y1, data):
        """load_img: pictures from (page first, row y0) to (page last, row y1), column by column"""
        a, b = first >> 1, last >> 1; end = y1 + ((last & 1) << 8); top = y0 + ((first & 1) << 8)
        col = lambda c: (0x140, 64) if c <= 0 else (c * 128 + 256, 128)
        def one(c, y, h, d): return self.put(col(c)[0], y, col(c)[1], h, d)
        def wide(c, d, data): return self.put(col(c)[0], 0, col(d)[0] - col(c)[0], 512, data)
        if first < 10 and last >= 10:                     # the last columns stop at row 480: the colour tables are below
            if first >= 8: data = one(a, top, 480 - top, data)
            elif first >= 6: data = one(a, top, 512 - top, data); data = one(b - 1, 0, 480, data)
            else: data = one(a, top, 512 - top, data); data = wide(a + 1, b - 1, data); data = one(b - 1, 0, 480, data)
            one(b, 0, end, data)
        elif a == b: one(a, top, end - top, data)
        elif top == 0: data = wide(a, b, data); one(b, 0, end, data)
        else:
            data = one(a, top, 512 - top, data)
            if b - a >= 2: data = wide(a + 1, b, data)
            one(b, 0, end, data)
    def palette(self, x, y, n): return struct.unpack_from('<%dH' % n, self.b, (y * 1024 + x) * 2)
    def texels(self, x, y, w, h, mode):
        """indices of a rectangle, x and w in texels of that mode (0: 16 colours, 1: 256)"""
        out = []
        for r in range(y, y + h):
            if mode == 1: out += self.b[r * 2048 + x:r * 2048 + x + w]
            else: out += [self.b[r * 2048 + (i >> 1)] >> (4 if i & 1 else 0) & 15 for i in range(x, x + w)]
        return out

def sprites(b):
    """the descriptors in a block of data: {offset: Sprite}. They are found by their form: a colour table at x 768, a page of the picture area"""
    out = {}
    for o in range(0, len(b) - 19, 4):
        n, w, h, sw, sh, clut, tp, u, v = b[o + 4], b[o + 5], b[o + 6], b[o + 7], b[o + 8], *struct.unpack_from('<HHBB', b, o + 12)
        mode = tp >> 7 & 3
        ink = (clut & 63) - 48; ok = 490 <= clut >> 6 <= 495 if ink == 0 else mode == 0 and clut >> 6 == 491 and ink > 0      # splashes, bubbles, butterflies...
        if n and w and h and sw <= w and sh <= h and ok and tp < 0x200 and mode < 2 and tp & 15 >= 5 and u + w <= 256 and v + h <= 256:
            out[o] = Sprite((tp & 15) * (128 if mode else 256) + u, (tp >> 4 & 1) * 256 + v, w, h, mode, clut >> 6, ink)
    return out

def backdrop(b):
    """the 16 drawings that move in front of a level's backdrop (first block of a level file): their colours are in the file of the backdrop"""
    out = set()
    for o in range(64, min(len(b) - 17, 384), 20):
        w, h, sw, sh, clut, tp, u, v = *b[o + 5:o + 9], *struct.unpack_from('<HHBB', b, o + 12)
        if w and h and sw <= w and sh <= h and clut & 63 == 48 and 496 <= clut >> 6 <= 503 and tp & 15 >= 5 and tp >> 7 & 3 == 1 and u + w <= 256 and v + h <= 256:
            out.add(Sprite((tp & 15) * 128 + u, (tp >> 4 & 1) * 256 + v, w, h, 1, clut >> 6))
    return out

DROPS, LOAD_IMAGE = 0x801446DC, 0x801BC5F8            # in the European program: the routine that draws the drops and flakes, and Sony's copy to the video memory
def drops(b, start=DROPS):
    """the rain and the snow are in no file: the program writes nine drawings of 8 x 8 dots, dot by dot, on its stack and sends each of them above
    the first sheet. This runs the few kinds of instructions of that routine -> [Upload], or [] when the program is another one"""
    at = start - struct.unpack_from('<I', b, 0x18)[0] + 0x800; reg = [0] * 32; mem = {}; out = []; pc = 4; then = None
    if not 0x800 <= at <= len(b) - 4 or struct.unpack_from('<I', b, at)[0] >> 16 != 0x27BD: return []      # it starts with addiu sp, sp, -n
    for _ in range(4000):
        if not 0 <= at + pc <= len(b) - 4: return []
        v = struct.unpack_from('<I', b, at + pc)[0]; op, s, t, d, n = v >> 26, v >> 21 & 31, v >> 16 & 31, v >> 11 & 31, v & 0xFFFF
        near = (n ^ 0x8000) - 0x8000; a = (reg[s] + near) & 0xFFFFFFFF; now, then = then, None; here = pc; pc += 4
        if v == 0x03E00008: return out                                              # jr ra
        if op == 9 and t != 29: reg[t] = a                                          # addiu
        elif op == 13: reg[t] = reg[s] | n                                          # ori
        elif op == 0 and v & 63 == 33: reg[d] = (reg[s] + reg[t]) & 0xFFFFFFFF       # addu
        elif op == 37: reg[t] = mem.get(a, 0) | mem.get(a + 1, 0) << 8              # lhu
        elif op in (40, 41):                                                        # sb, sh
            for k in range(op - 39): mem[a + k] = reg[t] >> 8 * k & 255
        elif op == 1 and t == 1 and reg[s] < 1 << 31: then = here + 4 + 4 * near    # bgez: the loops that empty the stack
        elif op == 3: then = 'send' if v & 0x3FFFFFF == LOAD_IMAGE >> 2 & 0x3FFFFFF else None      # jal
        reg[0] = 0
        if now == 'send':                                                           # the instruction after a call or a branch runs before it
            x, y, w, h = [mem.get(reg[4] + k, 0) | mem.get(reg[4] + k + 1, 0) << 8 for k in (0, 2, 4, 6)]
            if (w, h) != (4, 8): return []
            out.append(Upload(x, y, w, h, bytes(mem.get(reg[5] + k, 0) for k in range(w * h * 2))))
        elif now is not None: pc = now
    return []

class Game:
    """the video memory of any level, as the game fills it"""
    def __init__(self, disc):
        self.d = disc; self.ray = blocks(disc.read('RAY/RAY.XXX')); self.base = Vram(); v = self.base; self.ends = [len(self.ray[1]) + 0x400]
        v.sheet(0, place(self.ends[0])[0], 8, place(self.ends[0])[1], self.ray[1])
        for i, y in ((2, 492), (3, 495), (4, 490), (5, 491), (6, 493), (7, 494)): v.put(768, y, 256, 1, self.ray[i])
        self.fixed = set(sprites(self.ray[0]).values()); self.text = {s for s in self.fixed if s.mode == 0 and s.ink == 0}      # the letters; the texts choose one of 16 inks
        self.fnd = self.backdrops(); self.inks = [self.base.palette(768 + 16 * i, 492, 16) for i in range(16)]      # display_text: colour i of a text = 16 colours of row 492
    def backdrops(self):
        """-> {(world, level): name of its backdrop's file}, from two tables of the program"""
        name = [n for n in self.d.files if n.startswith('SLES')]; self.drops = []
        if not name: return {}
        b = self.d.read(name[0]); self.drops = drops(b); at = lambda a: a - struct.unpack_from('<I', b, 0x18)[0] + 0x800; out = {}
        for i, w in enumerate(WORLDS):
            for n in range(30):
                a = struct.unpack_from('<I', b, at(FND_FILES) + 36 * b[at(FND_OF_LEVEL) + 30 * i + n])[0]; out[w, n + 1] = b[at(a):].split(b';')[0].decode('latin1').replace('\\', '/').strip('/')
        return out
    def grow(self, v, end, data):
        a, b = place(end), place(end + len(data)); v.sheet(a[0], b[0], a[1], b[1], data); return end + len(data)
    def screens(self):
        """-> [(video memory, sprites)] outside the levels: Rayman of the first screens (INI.XXX), then the letters of the menus, the map and the
        messages (LET2.IMG). load_vram_ini puts the first at page 6, row 0; load_vram_let2 the second at page 6, row 226 (Europe; 80 of page 7 elsewhere)"""
        p = blocks(self.d.read('RAY/INI.XXX')); v = self.base.copy(); end = place(0x50000 + len(p[1])); v.sheet(6, end[0], 0, end[1], p[1])
        for i, y in ((2, 490), (3, 491)): v.put(768, y, 256, 1, p[i])
        b = self.d.read('RAY/LET2.IMG'); w = self.base.copy(); end = place(0x5E200 + len(b)); w.sheet(6, end[0], 226, end[1], b)
        return [(v, set(sprites(p[0]).values())), (w, self.text)]
    def world(self, w):
        """-> (video memory, end of the pictures, tiles as Sprites whose clut is 504 or more)"""
        p = blocks(self.d.read('RAY/%s/%s.XXX' % (w, w))); v = self.base.copy(); end = self.ends[0]
        if p[2]: end = self.grow(v, end, p[2])
        v.put(768, 490, 256, 1, p[3]); v.put(768, 491, 256, 1, p[4]); page, row = place(0xAC000 - len(p[5]))
        if page < 8: page, row = 8, 0
        elif row & 15:
            row = row + 15 & 0xFFF0
            if row >= 256: row = 0; page += 1
            if page == 9 and row > 224: page += 1; row = row + 32 & 240
        v.sheet(page, 11, row, 224, p[5]); n = len(p[6]) // 512; v.put(768, 504, 256, n, p[6]); tiles = []
        for t, c in enumerate(p[7]):
            if c == 255 or t == 0: continue
            r = ((page - 8) << 8) + row + (t & ~15)
            if page < 10 and r >= 480: r += 32
            if (r >> 8) + 8 < 12: tiles.append((t, Sprite(((r >> 8) + 8 >> 1) * 256 + 512 + (t & 15) * 16, (r >> 8 & 1) * 256 + (r & 0xF0), 16, 16, 1, 504 + c)))
        return v, end, tiles, set(sprites(p[1]).values())
    def level(self, w, n):
        """-> (video memory, sprites, tiles, map as (width, height, tile numbers))"""
        v, end, tiles, more = self.world(w); v = v.copy(); p = blocks(self.d.read('RAY/%s/%s%02d.XXX' % (w, w, n))); self.grow(v, end, p[3])
        f = self.fnd.get((w, n)); f = blocks(self.d.read(f)) if f in self.d.files else None; drawings = set()
        if f and f[0][7] >= 6:                            # InitBG: only these kinds of backdrop have drawings; the colour tables go to row 503 and up
            drawings = backdrop(p[0]); o = len(f[1]) - 512 * f[1][4]
            for i in range(f[1][4]): v.put(768, 503 - i, 256, 1, f[1][o + 512 * i:o + 512 * (i + 1)])
        m = p[2][2:] if p[2][:2] == b'MM' else p[2]; W, H = struct.unpack_from('<HH', m)
        return v, self.fixed | more | set(sprites(p[1]).values()) | drawings, tiles, (W, H, [t & 0x3FF for t in struct.unpack_from('<%dH' % (W * H), m, 4)])
