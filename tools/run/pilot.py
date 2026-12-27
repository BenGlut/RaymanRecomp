#!/usr/bin/env python3
"""pilot.py "<plan>": drive the game frame by frame, by a short plan. Start the game with PSX_X_DEBUG_PAUSE=1 (run.sh keeps the variable).
Words of a plan: 60 = wait 60 frames; X4 = hold Cross 4 frames, then 2 frames free; R+X20 = both; !name = picture logs/shots/name.png (!!name = as the window shows it);
save1 load1 = save state, slot 1; until:menu=1:3000:X = press X every 40 frames until the value is reached (or fail after 3000 frames);
R+X?fx>450 = hold both, frame by frame, until the feet are past 450 (any value printed by log, > < = !; etat 2 = in the air);
@start = the plan in tools/run/plans/start.txt (# starts a remark); is:level=2 = stop with an error if it is not so;
log = print the values; objects = list the level's objects; map = the level's blocks as text; on the world map go:2.5 = the first place leads to world 2, level 5; in a level level:5 = go to level 5 of this world, level:0 = to the map; vram:x = the video memory to logs/x.vram; dump:1, dump:0 = keep each picture that the game draws in the texture pack's folder dumps (needs a pack);
hd:name = the draws with an HD picture since the last hd: word;
music:300 = 300 frames, with each piece of music: track, from and to in seconds, seconds heard; password:4 = type the password that opens the map up to place 4 (Bongo Hills); fade:200 = the CD volume every 5 frames; quiet:200 = is there any sound? wav:name = the last sound (needs build.sh measure). Buttons: X O Q(square) T U D L R S(start) E(select) L1 L2 R1 R2."""
import glob, os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
BIT = dict(E=0, S=3, U=4, R=5, D=6, L=7, L2=8, R2=9, L1=10, R1=11, T=12, O=13, X=14, Q=15)
ADDR = dict(menu=(0x801FAE58, 1), ingame=(0x801CE38D, 1), world=(0x801FD360, 2), level=(0x801FC730, 2), new_level=(0x801FC6B0, 2), new_world=(0x801FD280, 2),
            video=(0x801CEAC0, 1), track=(0x801D6FA0, 1), reports=(0x801FC710, 2), finished=(0x801CE3C8, 2), pause=(0x801CE38C, 1), xmap=(0x801FB170, 2), ymap=(0x801FB178, 2),
            x=(0x801F8E6C, 2), y=(0x801F8E6E, 2), etat=(0x801F8EA6, 1), sub=(0x801F8EA8, 1), hp=(0x801F8EB0, 1), lives=(0x801E4230, 2), cmdind=(0x801FB168, 2), place=(0x801E6A30, 1))      # place = where Rayman stands on the world map
def ram(a, n): return int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(a), len=n)['hex']), 'little')
def value(k):
    if k in ('fx', 'fy'): return value('x') + 80 if k == 'fx' else value('y') + ram(0x801F8EA3, 1)      # the feet of Rayman
    a, n = ADDR[k]; v = ram(a, n)
    return int(f'{v:x}') if k == 'track' else v - 65536 if v > 32767 else v      # the game keeps the track in BCD
def state(): return {k: value(k) for k in ADDR}
def hold(keys, k, op, v, most=600):
    for _ in range(most):
        x = value(k)
        if (x > v if op == '>' else x < v if op == '<' else x == v if op == '=' else x != v): return
        step(1, keys)
    shot('stuck'); log(True); sys.exit(f'FAILED: {keys}?{k}{op}{v}')
def objects():
    base, n = ram(0x801D6FC0, 4), ram(0x801D6FC4, 1); out = []
    for i in range(n):
        d = bytes.fromhex(call('read_ram', addr=hex(base + i * 112), len=112)['hex']); g = lambda o: int.from_bytes(d[o:o + 2], 'little', signed=True)
        out.append((i, d[0x63], g(0x1C), g(0x1E), d[0x52], d[0x56], d[0x58]))
    return out
def level_map():
    w, h, p = ram(0x801F5FC8, 2), ram(0x801F5FCA, 2), ram(0x801F5FD0, 4); d = b''
    while len(d) < w * h * 2: d += bytes.fromhex(call('read_ram', addr=hex(p + len(d)), len=min(1024, w * h * 2 - len(d)))['hex'])
    print(f'map {w} x {h} blocks of 16; Rayman stands at x + 80, y + {ram(0x801F8EA3, 1)}; one letter = the kind of block, . = air')
    for y in range(h): print(f'{y * 16:5d} ' + ''.join('.r/\\1234HB~cL?-#ghijklmnXCpqrst'[(d[2 * (y * w + x) + 1] >> 2) & 31] for x in range(w)))
    sys.stdout.flush()
bcd = lambda v: (v >> 4) * 10 + (v & 15)
def position():                             # seconds in the track, from the drive's last report to the game (None: the report gave the place on the disc)
    m, s, f = (ram(a, 1) for a in (0x801E5860, 0x801E5558, 0x801E5F60))
    return bcd(m) * 60 + bcd(s & 127) + bcd(f & 127) / 75 if s & 128 else None
def music(n, every=5):                      # each piece of music: from where to where in its track, in seconds, and how much of it was heard
    length = {i + 1: (os.path.getsize(f'{W}/ISO/{f}') // 2352 - 150) / 75 for i, f in enumerate(re.findall(r'FILE "(.+?)"', open(glob.glob(f'{W}/ISO/*.cue')[0]).read()))}
    cur = None
    def end():
        if cur: print(f"  frames {cur['f']}-{call('frame')['frame']}: track {cur['g']} from {cur['a']} s to {cur['z']} s of {length.get(cur['g'], 0):.1f}, heard {(cd_sound()['audible'] - cur['h']) / 44100:.1f} s", flush=True)
    for i in range(0, n, every):
        step(every); g = value('track'); sec = position() if value('reports') else None
        if not cur or g != cur['g'] or sec is not None and cur['z'] is not None and not -0.5 < sec - cur['z'] < 3: end(); cur = dict(f=call('frame')['frame'], g=g, a=None, z=None, h=cd_sound()['audible'])
        if sec is not None:
            if cur['a'] is None: cur['a'] = round(sec, 1)
            cur['z'] = round(sec, 1)
    end()
def fade(n):                                # the CD volume that the game sets, every 5 frames
    v = []
    for i in range(0, n, 5): step(5); v.append(call('spu_status')['cd_l'])
    print('  CD volume:', *v, flush=True)
def cd_sound():
    a = call('audio_stats'); return next((x for x in a.get('taps', []) if x.get('name') == 'cd_in'), str(a)[:200])
def pad(keys):
    b = 0xFFFF
    for k in filter(None, keys.split('+')): b &= ~(1 << BIT[k])
    return b
def step(n, keys=''):
    while n > 0:                         # 5 seconds of play at most in one call: at normal speed the server gives up on a longer one
        k = min(n, 250); r = call('step', frames=k, buttons=f'0x{pad(keys):04X}', wait=True); n -= k
        if not r.get('ok'): sys.exit(f'FAILED: step: {r}')
    return r
def shot(name):
    if call('screenshot_file', path=f'{W}/logs/shots/{name}.png').get('ok') or call('present_shot', path=f'{W}/logs/shots/{name}.png').get('ok'): return
    print(f'{name}: the screen is off', flush=True)
def password(level, lives=9):               # the letters (places in the game's list) of a password that opens the map up to this place; 4 = Bongo Hills, the first
    c = [0] * 10                            # level of the second world. The bits and the check sum are in other places than in the American program (NOTES.md)
    for i, (n, b) in enumerate(((3, 4), (1, 3), (7, 1), (0, 4), (4, 2))): c[n] |= (level >> i & 1) << b
    for i, (n, b) in enumerate(((0, 2), (1, 1), (2, 3), (3, 1), (6, 4), (5, 2), (6, 2))): c[n] |= (lives >> i & 1) << b
    if level > 3: c[3] |= 8                 # Moskito's Nest is open too
    table = bytes.fromhex(call('read_ram', addr='0x801C06B4', len=84)['hex']); xor, weight, order = table[:10], table[10:20], list(table[52:84])
    c = [a ^ b for a, b in zip(c, xor)]; total = sum((a >> 1) * w for a, w in zip(c, weight))
    return [order.index(a & 30 | total >> 9 - i & 1) for i, a in enumerate(c)]
def type_password(level):                   # on the password screen, as a player types it: up or down to the letter, right to the next, Start
    want = password(level)
    for i, w in enumerate(want):
        for _ in range(40):
            if (now := ram(0x801FAB38 + i, 1)) == w: break
            step(4, 'U' if (w - now) % 32 <= 16 else 'D'); step(4)
        else: shot('password_stuck'); sys.exit(f'FAILED: letter {i} of the password stays {now}, wanted {w}')
        if i < 9: step(4, 'R'); step(4)
    print('  typed:', [ram(0x801FAB38 + i, 1) for i in range(10)], 'wanted:', want, flush=True)
def read_buttons(path): return [('' if k == '-' else k) for n, k in (l.split() for l in open(path)) for _ in range(int(n))]
def write_buttons(path, keys):                 # one line for each stretch: pictures, buttons
    runs = []
    for k in keys:
        if runs and runs[-1][1] == k: runs[-1][0] += 1
        else: runs.append([1, k])
    open(path, 'w').write(''.join(f'{n} {k or "-"}\n' for n, k in runs))
def play_buttons(keys):                      # the same buttons at a stretch
    j = 0
    while j < len(keys):
        n = 1
        while j + n < len(keys) and keys[j + n] == keys[j]: n += 1
        step(n, keys[j]); j += n
def scene(before=None):                      # from power-on to the start of level 1-1, kept in slot 1; with the buttons of a take of 1-1, on to the start of level 1-2; with "level:9", to 1-9 (the game is told to go there)
    connect(); run('@start'); run('@new_game'); run('until:ingame=1:3000:X is:world=1 is:level=1 is:track=3 200'); slot('save', 1); slot('load', 1)
    if before and before.startswith('level:'): run(before + ' 20 until:new_level=0:2400: until:ingame=1:2400: 100 is:' + before.replace(':', '=')); slot('save', 1); slot('load', 1)
    elif before: play_buttons(read_buttons(before)); run('R?etat=3 is:sub=23 until:level=2:900: until:ingame=1:900: 100 is:level=2'); slot('save', 1); slot('load', 1)
def big_shot(name):                         # the picture as the window shows it, with HD textures: needs a window (GAME_RES=960 or more), not --headless
    a = call('present_shot_seq')['seq']; r = call('present_shot', path=f'{W}/logs/shots/{name}.png')
    if not r.get('ok'): sys.exit(f'FAILED: {r}')
    for _ in range(100):
        if call('present_shot_seq')['seq'] != a: return
        step(1)
    sys.exit(f'FAILED: no picture {name}')
def slot(op, n):
    r = call('savestate', op=op, slot=n)
    if not r.get('ok'): return r
    step(2); return call('savestate_status')
def connect():
    for _ in range(120):
        try: call('frame'); break
        except (OSError, ValueError): time.sleep(0.5)
    r = call('pause')
    if not r.get('ok'): sys.exit(f'FAILED: {r} (PSX_X_DEBUG_PAUSE=1 is missing)')
old = {}; counted = 0, 0
def go_to(world, level):                    # the first place of the map leads to this level: write it on the map, then press X
    for o, v in ((10, world), (11, level)): call('write_ram', addr=hex(0x801C281C + o), val=hex(v))
def level_now(n):                           # in a level: the game goes to level n of this world; 0 = back to the map
    call('write_ram', addr='0x801E6070', val=hex(n)) if n else None; call('write_ram', addr='0x801FC6B0' if n else '0x801FD280', val='1')
def video_memory(name):                          # the video memory, 1024 x 512, 2 bytes a dot
    b = bytearray(1024 * 512 * 2)
    for y in range(0, 512, 128):
        for x in range(0, 1024, 128):
            d = bytes.fromhex(call('vram_peek', x=x, y=y, w=128, h=128)['hex'])      # high byte first
            for r in range(128): at = ((y + r) * 1024 + x) * 2; q = d[r * 256:r * 256 + 256]; b[at:at + 256:2] = q[1::2]; b[at + 1:at + 257:2] = q[::2]
    open(f'{W}/logs/{name}.vram', 'wb').write(b)
def log(always=False):
    global old
    s = state(); d = {k: v for k, v in s.items() if v != old.get(k) and k not in ('reports', 'xmap', 'ymap', 'x', 'y', 'etat', 'sub', 'cmdind')}
    if d or always: print(call('frame')['frame'], s if always else d, flush=True)
    old = s; return s
def run(plan):
    for w in plan.split():
        if w[0] == '@': print(w, flush=True); run(' '.join(l.split('#')[0] for l in open(f'{W}/tools/run/plans/{w[1:]}.txt'))); continue
        if w.startswith('is:'):
            k, v = w[3:].split('='); got = value(k)
            if got != int(v): shot('wrong'); log(True); sys.exit(f'FAILED: {k} is {got}, not {v}')
            print(f'  ok: {k} is {v}', flush=True); continue
        if w.isdigit(): step(int(w))
        elif w[:2] == '!!': big_shot(w[2:])
        elif w[0] == '!': shot(w[1:])
        elif w == 'log': log(True)
        elif w.startswith('dump:'): call('hd_textures', dump=int(w[5:])); step(2); r = call('hd_textures'); print('  HD:', {k: r.get(k) for k in ('dump', 'replacement_count', 'draw_queries', 'matched_draws', 'applied_draws', 'dumped_textures', 'diagnostic')}, flush=True)
        elif w.startswith('hd:'):              # since the last hd: word, the draws really made in HD, of all the draws with a texture (matched_draws only says that the pack has a picture)
            global counted
            r = call('hd_textures'); now = r['applied_draws'], r['draw_queries']; print('COUNT', w[3:].replace('_', ' '), '|', now[0] - counted[0], now[1] - counted[1], flush=True); counted = now
        elif w.startswith('password:'): type_password(int(w[9:]))
        elif w.startswith('music:'): music(int(w[6:]))
        elif w.startswith('fade:'): fade(int(w[5:]))
        elif w.startswith('quiet:'):
            t = lambda: call('audio_stats')['taps'][2]; a = t(); step(int(w[6:])); b = t(); print(f"  sound samples that are not zero: {b['nonzero'] - a['nonzero']} of {b['frames'] - a['frames']}", flush=True)
        elif w == 'map': level_map()
        elif w.startswith('go:'): go_to(*map(int, w[3:].split('.')))
        elif w.startswith('level:'): level_now(int(w[6:]))
        elif w.startswith('vram:'): video_memory(w[5:])
        elif w == 'objects': print('number type x y bx state sub:', *objects(), sep='\n  ', flush=True)      # type 42 = the sign at the end of a level
        elif w.startswith(('save', 'load')): print(w, slot(w[:4], int(w[4:])), flush=True)
        elif w.startswith('wav:'): print(call('audio_wav', path=f'{W}/logs/{w[4:]}.wav', tap=1))
        elif '?' in w:
            m = re.match(r'(.*)\?(\w+)([<>=!])(-?\d+)$', w); hold(m[1], m[2], m[3], int(m[4]))
        elif w.startswith('until:'):
            _, c, n, key = w.split(':'); k, v = c.split('='); n = int(n)
            while state()[k] != int(v):
                if n <= 0: shot('stuck'); log(True); sys.exit(f'FAILED: {w}')
                step(4, key); step(36); n -= 40; log()
        else:
            i = len(w)
            while w[i - 1].isdigit(): i -= 1
            if w[i - 1] in 'LR' and i < len(w) and w[i:] in ('1', '2'): keys, n = w, 4       # L1, R2: a button, not a time
            else: keys, n = w[:i], int(w[i:] or 4)
            step(n, keys); step(2)
        log()
if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    connect(); t = time.time(); f = call('frame')['frame']; run(sys.argv[1]); d = call('frame')['frame'] - f
    print(f'{d} frames in {time.time() - t:.0f} s; unknown dispatches: {call("dispatch_stats").get("miss_total")}')
    if call('dispatch_stats').get('miss_total'): sys.exit('FAILED: unknown code was called')
