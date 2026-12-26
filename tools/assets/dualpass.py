#!/usr/bin/env python3
"""dualpass.py: the two passes of "DualPass HD" on one picture, and the care around the graphics card. Python 3, standard library only.
Taken unchanged from the HD tool of Micro Machines V3 (tools/assets/mmv3_hdpack.py, version 7, same author and licence): correct a fault there too.
Pass 1 is Scale2x with a colour tolerance, twice. Pass 2 is the x2 model of Real-ESRGAN on the x2 picture of pass 1."""
import math, os, re, struct, zlib, hashlib, multiprocessing, platform, shutil, subprocess, sys, tempfile, threading, time, zipfile

def png(path, w, h, rgba):
    raw = b''.join(b'\0' + rgba[y * w * 4:(y + 1) * w * 4] for y in range(h))
    def ck(t, d): return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    open(path, 'wb').write(b'\x89PNG\r\n\x1a\n' + ck(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) +
                           ck(b'IDAT', zlib.compress(raw, 6)) + ck(b'IEND', b''))

def c16(v):
    if v == 0: return b'\0\0\0\0'
    r = (v & 31) << 3; g = ((v >> 5) & 31) << 3; b = ((v >> 10) & 31) << 3
    return bytes((r | r >> 5, g | g >> 5, b | b >> 5, 255))

PAD = 8          # border repeated around a picture for the AI stage, cut off afterwards
MODEL = 'realesr-animevideov3'
AI_URL = 'https://github.com/xinntao/Real-ESRGAN/releases/download/v0.2.5.0/'
AI_ZIP = {       # size, SHA-256
    'macos': (51817124, 'e0ad05580abfeb25f8d8fb55aaf7bedf552c375b5b4d9bd3c8d59764d2cc333a'),
    'ubuntu': (46931474, 'e5aa6eb131234b87c0c51f82b89390f5e3e642b7b70f2b9bbe95b6a285a40c96'),
    'windows': (45474481, 'abc02804e17982a3be33675e4d471e91ea374e65b70167abc09e31acb412802d')}
class NoAI(Exception): pass         # pass 2 cannot run on this computer
class NoDownload(NoAI): pass        # ... for now: worth another try later
def scale2x(px, w, h, near):
    """px: row-major values; near(a, b) true when two values look the same"""
    out = [0] * (w * h * 4); W = w * 2
    for y in range(h):
        r = y * w; up = r - w if y else r; dn = r + w if y < h - 1 else r; o = y * 2 * W
        for x in range(w):
            e = px[r + x]; b = px[up + x]; k = px[dn + x]; d = px[r + x - 1] if x else e; f = px[r + x + 1] if x < w - 1 else e
            e0 = e1 = e2 = e3 = e
            if b != k and d != f and not near(b, k) and not near(d, f):
                if near(d, b): e0 = d
                if near(b, f): e1 = f
                if near(d, k): e2 = d
                if near(k, f): e3 = f
            i = o + x * 2; out[i] = e0; out[i + 1] = e1; out[i + W] = e2; out[i + W + 1] = e3
    return out

def nearness(colour, tol=3.0):
    """colour(value) -> 15 bit colour; 0 is transparent and only equal to itself"""
    memo = {}
    def lab(v): r, gg, b = v & 31, v >> 5 & 31, v >> 10 & 31; return 0.299 * r + 0.587 * gg + 0.114 * b, r - gg, b - gg
    def near(a, b):
        if a == b: return True
        k = (a, b) if a < b else (b, a); m = memo.get(k)
        if m is None:
            p, q = colour(a), colour(b)
            if (p == 0) != (q == 0): m = False
            else: p, q = lab(p), lab(q); m = abs(p[0] - q[0]) * 2 + (abs(p[1] - q[1]) + abs(p[2] - q[2])) / 2 <= tol
            memo[k] = m
        return m
    return near

def read_png(path):
    """8 bit RGB / RGBA, not interlaced -> (w, h, channels, bytes)"""
    d = open(path, 'rb').read(); p = 8; z = b''
    while p < len(d):
        n = struct.unpack_from('>I', d, p)[0]; t = d[p + 4:p + 8]
        if t == b'IHDR': w, h, bits, kind, _, _, lace = struct.unpack_from('>IIBBBBB', d, p + 8)
        elif t == b'IDAT': z += d[p + 8:p + 8 + n]
        p += 12 + n
    if bits != 8 or kind not in (2, 6) or lace: raise ValueError('unexpected PNG format: ' + path)
    c = 3 if kind == 2 else 4; s = w * c; raw = zlib.decompress(z); out = bytearray(); prev = bytearray(s)
    for y in range(h):
        f = raw[y * (s + 1)]; r = bytearray(raw[y * (s + 1) + 1:(y + 1) * (s + 1)])
        if f == 1:
            for i in range(c, s): r[i] = (r[i] + r[i - c]) & 255
        elif f == 2: r = bytearray([(a + b) & 255 for a, b in zip(r, prev)])
        elif f == 3:
            for i in range(s): r[i] = (r[i] + ((r[i - c] if i >= c else 0) + prev[i]) // 2) & 255
        elif f == 4:
            for i in range(s):
                a = r[i - c] if i >= c else 0; b = prev[i]; q = prev[i - c] if i >= c else 0
                pa = abs(b - q); pb = abs(a - q); pc = abs(a + b - 2 * q)
                r[i] = (r[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else q)) & 255
        out += r; prev = r
    return w, h, c, bytes(out)

SOFT = .8                                             # how far the outline is smoothed, in texels (sigma)
_soft = [[math.exp(-((n - (k * .25 - .375)) / SOFT) ** 2 / 2) for n in (-2, -1, 0, 1, 2)] for k in range(4)]
_blocks = {}
def block(key):
    """the 4 x 4 pixels of the middle texel of 5 x 5 (25 bits, 1 = drawn): the outline as a smooth line. None: a line or a gap of one texel is near,
    which this would wipe out"""
    on = lambda x, y: key >> (y * 5 + x) & 1
    for y in (1, 2, 3):
        for x in (1, 2, 3):
            v = on(x, y)
            if on(x - 1, y) != v != on(x + 1, y) or on(x, y - 1) != v != on(x, y + 1): return None
    out = []
    for wy in _soft:
        row = [sum(wy[y] * on(x, y) for y in range(5)) for x in range(5)]
        out.append(bytes(2 * sum(a * b for a, b in zip(wx, row)) > sum(wx) * sum(wy) for wx in _soft))
    return out
def smooth(solid, big, w, h):
    """Scale2x only rounds corners: a line that is nearly upright keeps one step for each texel. Lay a smooth outline over it, in place"""
    g = [[solid[min(max(y, 0), h - 1) * w + min(max(x, 0), w - 1)] for x in range(-2, w + 2)] for y in range(-2, h + 2)]
    bits = [[sum(r[x + i] << i for i in range(5)) for x in range(w)] for r in g]; full = (1 << 25) - 1
    for y in range(h):
        five = bits[y:y + 5]
        for x in range(w):
            key = five[0][x] | five[1][x] << 5 | five[2][x] << 10 | five[3][x] << 15 | five[4][x] << 20
            if key == 0 or key == full: continue
            if key not in _blocks: _blocks[key] = block(key)
            b = _blocks[key]
            if b:
                for r in range(4): at = (y * 4 + r) * w * 4 + x * 4; big[at:at + 4] = b[r]

def outline(col, w, h):
    """one byte for each pixel at x4: 0 empty, 1 drawn, 2 drawn over an empty texel beside a see-through colour (bit 15). The framework reads that
    bit from the original texel; an empty one has none, so the picture says it there with a transparency of 127."""
    eq = lambda m, n: m == n; solid = [c != 0 for c in col]
    if all(solid): return None
    big = bytearray(scale2x(scale2x(solid, w, h, eq), w * 2, h * 2, eq))
    smooth(solid, big, w, h)
    if any(c & 0x8000 for c in col):
        for i, c in enumerate(col):
            x, y = i % w, i // w
            if c or not any(col[r * w + q] & 0x8000 for r in range(max(y - 1, 0), min(y + 2, h)) for q in range(max(x - 1, 0), min(x + 2, w))): continue
            for r in range(y * 4, y * 4 + 4): at = r * w * 4 + x * 4; big[at:at + 4] = big[at:at + 4].replace(b'\1', b'\2')
    return big

def backdrop(col, w, h):
    """The artists smoothed some drawings on a plain background and cut that background out: the texels at the edge are mixtures of the
    drawing and that colour. Returns the background (15 bit colour), or None when no single colour explains the edge."""
    if all(col) or len(set(col)) < 3: return None
    rgb = lambda c: (c & 31, c >> 5 & 31, c >> 10 & 31); far = lambda a, b: sum((p - q) ** 2 for p, q in zip(a, b)) ** .5
    edge = {(x, y) for y in range(h) for x in range(w) if col[y * w + x] and
            any(0 <= u < w and 0 <= v < h and not col[v * w + u] for u, v in ((x - 1, y), (x + 1, y), (x, y - 1), (x, y + 1)))}
    pairs = []                                        # an edge texel, and the average of the drawing just inside it
    for x, y in sorted(edge):
        for r in (1, 2):
            near = [rgb(col[v * w + u]) for v in range(max(0, y - r), min(h, y + r + 1)) for u in range(max(0, x - r), min(w, x + r + 1))
                    if col[v * w + u] and (u, v) not in edge]
            if near: pairs.append((rgb(col[y * w + x]), [sum(c[k] for c in near) / len(near) for k in range(3)])); break
    n = len(pairs); gaps = [far(e, i) for e, i in pairs]; total = sum(gaps)
    if n < 12 or total < 1.5 * n or sum(d > 2 for d in gaps) < .55 * n: return None
    best = None
    for c in sorted({(0, 0, 0), (31, 31, 31)} | {e for e, _ in pairs}):
        left = 0                                      # what remains when each edge texel is moved to the nearest mixture of its inside and c
        for e, i in pairs:
            v = [q - p for p, q in zip(i, c)]; m = sum(a * a for a in v)
            t = min(max(sum((a - b) * q for a, b, q in zip(e, i, v)) / m, 0), 1) if m else 0
            left += far(e, [p + t * q for p, q in zip(i, v)])
        if best is None or left < best[0]: best = left, c
    if best[0] > .4 * total: return None
    return best[1][0] | best[1][1] << 5 | best[1][2] << 10 or 0x8000

def fill(col, w, h):
    """give transparent texels a colour, so that the model does not draw a dark or dashed outline: the background that the drawing was
    smoothed on, else the colour of the nearest opaque texel"""
    back = backdrop(col, w, h)
    if back: return [c or back for c in col]
    have = [c != 0 for c in col]; todo = [i for i, a in enumerate(have) if not a]
    for _ in range(2 * PAD):
        new = []; rest = []
        for i in todo:
            x, y = i % w, i // w
            for j, ok in ((i - 1, x > 0), (i + 1, x < w - 1), (i - w, y > 0), (i + w, y < h - 1)):
                if ok and have[j]: new.append((i, col[j])); break
            else: rest.append(i)
        for i, c in new: col[i] = c; have[i] = True
        todo = rest
        if not new: break
    return col

def means(ch, stride, at, w, h, cell):
    """the average colour of every cell x cell square of a w x h picture, in three planes"""
    out = {}
    for y in range(0, h, cell):
        for x in range(0, w, cell):
            cw, n = min(cell, w - x), min(cell, h - y)
            out[x // cell, y // cell] = [sum(sum(p[at + r * stride + x:at + r * stride + x + cw]) for r in range(y, y + n)) / (cw * n) for p in ch]
    return out

SHIFT = [bytes([min(max(v + d, 0), 255) for v in range(256)]) for d in range(-64, 65)]
def keep_colour(b, stride, at, w, h, want):
    """the model moves flat colours by a few levels, which shows where two tiles meet: give every 16 x 16 texel square its average
    colour back. The correction changes smoothly from one square to the next (steps of 4 texels)."""
    off = {c: [p - q for p, q in zip(want[c], m)] for c, m in means(b, stride, at, w, h, 64).items()}
    for (cx, cy), o in off.items():
        for sy in range(4):
            for sx in range(4):
                x, y = cx * 64 + sx * 16, cy * 64 + sy * 16; cw, n = min(16, w - x), min(16, h - y)
                if cw <= 0 or n <= 0: continue
                fx, fy = (sx - 1.5) / 4, (sy - 1.5) / 4; dx, dy = (1 if fx > 0 else -1), (1 if fy > 0 else -1); fx, fy = abs(fx), abs(fy)
                p, q, r = off.get((cx + dx, cy), o), off.get((cx, cy + dy), o), off.get((cx + dx, cy + dy), o)
                for k in range(3):
                    d = round((o[k] * (1 - fx) + p[k] * fx) * (1 - fy) + (q[k] * (1 - fx) + r[k] * fx) * fy)
                    if not d: continue
                    t = SHIFT[min(max(d, -64), 64) + 64]; m = b[k]
                    for i in range(at + y * stride + x, at + (y + n) * stride + x, stride): m[i:i + cw] = m[i:i + cw].translate(t)

DAMAGED = {16: 55, 8: 70}     # largest average difference (8 bit levels) in a square of so many pixels of src: 8 x 8 and 4 x 4 texels
def damaged(b, W, src, pad=2 * PAD, see=None):
    """true when the model's picture does not look like the picture it was given. Some graphics cards return noise or stripes for a part
    of a picture and report no error. Every pixel is compared with the one it was made from, by squares. Measured on the finished
    pictures of two games: good ones stay under 49 in squares of 8 x 8 texels and under 65 in squares of 4 x 4, where a few thin lines
    weigh more; noise starts at 62 in the large ones. The small squares find a damaged patch that a large one hides in its average.
    see: the source pixels that count (the others are transparent)"""
    sw, sh, sc, sb = src; large = {}
    for y0 in range(pad, sh - pad, 8):
        for x0 in range(pad, sw - pad, 8):
            err = n = 0; full = xs = range(x0, min(x0 + 8, sw - pad))
            for y in range(y0, min(y0 + 8, sh - pad)):
                q = y * sw * sc; r = y * 2 * W
                if see: xs = [x for x in full if see[y * sw + x]]
                for k in range(3):
                    p = b[k]
                    for x in xs:
                        i = r + x * 2; v = sb[q + x * sc + k]; err += abs(p[i] - v) + abs(p[i + 1] - v) + abs(p[i + W] - v) + abs(p[i + W + 1] - v)
                n += len(xs)
            if n >= 16 and err > DAMAGED[8] * 12 * n: return True
            at = (x0 - pad) // 16, (y0 - pad) // 16; e, m = large.get(at, (0, 0)); large[at] = e + err, m + n
    return any(m >= 16 and e > DAMAGED[16] * 12 * m for e, m in large.values())

class Report:
    """progress on the terminal, or one "@fraction text" line at a time for the launcher (--launcher), which closes our stdin to cancel"""
    def __init__(self, launcher):
        self.launcher, self.t0, self.last, self.stop, self.card = launcher, time.time(), 0, False, None
        if launcher:
            self.cancel_fd = 0
            if os.name == 'nt':
                # A pending read on the launcher's pipe can stall Windows workers at startup.
                # Keep the pipe for cancellation and let workers inherit NUL as stdin.
                self.cancel_fd = os.dup(0)
                with open(os.devnull, 'rb') as devnull:
                    os.dup2(devnull.fileno(), 0)
            threading.Thread(target=self.watch, daemon=True).start()
    def watch(self):
        while os.read(self.cancel_fd, 64): pass
        self.stop = True
    def check(self):
        if self.stop: raise KeyboardInterrupt
    def __call__(self, part, text, first=False):
        self.check()
        if self.launcher and (first or time.time() - self.last > .25):
            self.last = time.time(); print('@%.3f %s' % (part, text), flush=True)
        elif first: print('%4d s  %s' % (time.time() - self.t0, text), flush=True)
    def pool(self, it, n, a, b, text):
        """results of an imap, with progress from a to b"""
        self(a, text, True); out = []
        while True:
            try: out.append(it.next(timeout=.3))
            except StopIteration: return out
            except multiprocessing.TimeoutError: pass
            self(a + (b - a) * len(out) / max(n, 1), '%s: %d of %d' % (text, len(out), n))
    def run(self, cmd, state, stop=None, **kw):
        """run a program, calling state() while it works; it never outlives us, and ends at once when it prints the words stop"""
        p = subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
                             creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0), **kw)
        said = []
        def listen():
            for line in p.stderr:
                said.append(line)
                if stop and stop in line and p.poll() is None: p.kill()
        t = threading.Thread(target=listen, daemon=True); t.start()
        try:
            while p.poll() is None: state(); time.sleep(.2)
        finally:
            if p.poll() is None: p.kill(); p.wait()
        t.join(5); return p.returncode, b''.join(said).decode(errors='replace')

def find_ai(folder):
    exe = next((os.path.join(os.path.abspath(folder), n) for n in ('realesrgan-ncnn-vulkan', 'realesrgan-ncnn-vulkan.exe') if os.path.isfile(os.path.join(folder, n))), None)
    return exe if exe and all(os.path.isfile(os.path.join(folder, 'models', MODEL + '-x2' + e)) for e in ('.bin', '.param')) else None

def get_ai(cache, say):
    """Real-ESRGAN from its own release page, checked, kept in cache for the next time"""
    folder = os.path.join(cache, 'realesrgan-ncnn-vulkan-20220424'); exe = find_ai(folder)
    if exe: return exe
    kind = {'Darwin': 'macos', 'Linux': 'ubuntu', 'Windows': 'windows'}.get(platform.system())
    if kind not in AI_ZIP or (kind == 'ubuntu' and platform.machine() not in ('x86_64', 'AMD64')): raise NoAI('Real-ESRGAN has no download for this system')
    size, digest = AI_ZIP[kind]; url = AI_URL + 'realesrgan-ncnn-vulkan-20220424-%s.zip' % kind; os.makedirs(cache, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='download-', dir=cache) as tmp:
        z = os.path.join(tmp, 'ai.zip'); text = 'Downloading Real-ESRGAN (%d MB, once)' % round(size / 1e6)
        have = lambda: os.path.getsize(z) if os.path.exists(z) else 0
        say(0, text, True)
        if not shutil.which('curl'): raise NoDownload('curl is needed to download Real-ESRGAN')
        code, err = say.run(['curl', '-fsSL', '--retry', '2', '--connect-timeout', '20', '--speed-limit', '1000', '--speed-time', '30', '-o', z, url], lambda: say(.1 * have() / size, text))
        if code: raise NoDownload('Real-ESRGAN could not be downloaded: ' + err.strip())
        with open(z, 'rb') as f: ok = hashlib.sha256(f.read()).hexdigest() == digest
        if not ok: raise NoDownload('the Real-ESRGAN download is damaged')
        new = os.path.join(tmp, 'new'); os.makedirs(os.path.join(new, 'models'))
        with zipfile.ZipFile(z) as a:
            for n in a.namelist():
                b = os.path.basename(n)
                if b.startswith(MODEL + '-x2.'): to = os.path.join(new, 'models', b)
                elif b.startswith(('realesrgan-ncnn-vulkan', 'README', 'LICENSE')) or b.lower().endswith('.dll'): to = os.path.join(new, b)
                else: continue
                with open(to, 'wb') as f: f.write(a.read(n))
        exe = find_ai(new)
        if not exe: raise NoAI('unexpected content in the Real-ESRGAN download')
        os.chmod(exe, 0o755); shutil.rmtree(folder, ignore_errors=True); os.rename(new, folder)
    return find_ai(folder)

LOST = b'failed -4'          # what Real-ESRGAN prints when the graphics card stopped (VK_ERROR_DEVICE_LOST); it then returns noise and still ends with 0
SECOND = re.compile(r'Intel(?!.* Arc\(TM\) [AB]\d)|Radeon(\(TM\))?( Vega \d+| \d+M)? Graphics|llvmpipe|SwiftShader|Microsoft', re.I)     # chips that help a real card
def last(code, text): return next((v.strip()[-200:] for v in reversed(text.split('\n')) if v.strip()), 'it stopped with code %d and no message' % code)

def ask_ai(exe, card, src, dst, say, state):
    return say.run([exe, '-i', os.path.abspath(src), '-o', os.path.abspath(dst), '-n', MODEL, '-s', '2', '-f', 'png'] + (['-g', str(card)] if card is not None else []),
                   state, LOST, cwd=os.path.dirname(exe))

def cards(exe, say, tmp):
    """the graphics cards that Real-ESRGAN finds, [(number, name)], real cards first; [] when it names none. It is given nothing to do."""
    src, dst = (os.path.join(tmp, d) for d in ('none', 'none-out')); os.makedirs(src, exist_ok=True); os.makedirs(dst, exist_ok=True)
    text = ask_ai(exe, None, src, dst, say, lambda: None)[1]
    found = dict((int(n), name) for n, name in re.findall(r'^\[(\d+) (.+?)\]\s+queueC', text, re.M))
    return sorted(found.items(), key=lambda c: (bool(SECOND.search(c[1])), c[0]))

def try_card(exe, card, say, tmp):
    """one small made-up picture first: a card that fails can blank the player's screen, so it must not get thousands. -> None, or what is wrong"""
    src, dst = (os.path.join(tmp, 'try-%s' % d) for d in ('src', 'dst'))
    for d in (src, dst): shutil.rmtree(d, ignore_errors=True); os.makedirs(d)
    n = 288; b = bytearray()
    for y in range(n):
        for x in range(n):
            ring = ((x - 144) ** 2 + (y - 144) ** 2) // 1600
            b += bytes((230, 60, 40) if ring % 3 == 1 else (40 + x // 3, 170 - y // 4, 90) if ring % 3 else (30, 60, 100 + y // 3)) + b'\xff'
    png(os.path.join(src, 'test.png'), n, n, bytes(b)); out = os.path.join(dst, 'test.png')
    code, err = ask_ai(exe, card, src, dst, say, lambda: say.check())
    if LOST.decode() in err: return 'the graphics card stopped (Vulkan error -4)'
    if code or not os.path.exists(out): return 'Real-ESRGAN failed: ' + last(code, err)
    try: W, H, c, p = read_png(out)
    except (OSError, ValueError, zlib.error, struct.error): return 'the test picture cannot be read'
    return 'the test picture came back damaged' if (W, H) != (n * 2, n * 2) or damaged([p[k::c] for k in range(3)], W, (n, n, 4, bytes(b))) else None

