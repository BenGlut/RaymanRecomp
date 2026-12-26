#!/usr/bin/env python3
"""film.py <folder>: film level 1-1, played well: every guest picture (f0000.png and up, native size), the game's sound (sound.wav), five stills, take.txt.
Start it through run.sh with PSX_X_DEBUG_PAUSE=1. Each part of the route has several ways to play it: all are tried from a save state, the best one
(orbs, then time) is kept. Then the whole route is played once, picture by picture, with its buttons noted, and once more at a stretch for the sound."""
import os, re, shutil, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pilot
from dbg import call
from pilot import value, ram, W
OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT, exist_ok=True); STILLS = OUT + '/stills'; os.makedirs(STILLS, exist_ok=True)
class Lost(Exception): pass
film = None                                  # while filming: the buttons of each picture
START = {}
def orbs(): return ram(0x801E4236, 1)
def step(keys):
    pilot.step(1, keys)
    if film is not None:
        if not call('screenshot_file', path=f'{OUT}/f{len(film):04d}.png').get('ok'): raise SystemExit('FAILED: no picture')
        film.append(keys)
def true(k, op, v):
    x = value(k); return x > v if op == '>' else x < v if op == '<' else x == v if op == '=' else x != v
def play(plan):
    """words: R20 = hold 20 frames; R+X?fx>450 = hold until; is:fy<360 = or this way is lost"""
    n = 0
    for w in plan.split():
        if w.startswith('is:'):
            m = re.match(r'is:(\w+)([<>=!])(-?\d+)$', w)
            if not true(m[1], m[2], int(m[3])): raise Lost(f'{w} ({m[1]} is {value(m[1])})')
        elif '?' in w:
            m = re.match(r'(.*)\?(\w+)([<>=!])(-?\d+)$', w)
            last, still = None, 0
            for i in range(200):
                if true(m[2], m[3], int(m[4])): break
                step(m[1]); n += 1; now = value('fx'), value('fy'); still = still + 1 if now == last else 0; last = now
                if still > 40: raise Lost(f'{w}: never, held at {now}')     # on a plant that he climbs, or against a wall
            else: raise Lost(f'{w}: never ({value(m[2])})')
        else:
            m = re.match(r'([A-Z+]*?)(\d+)$', w)
            for _ in range(int(m[2])): step(m[1]); n += 1
        if value('hp') < START['hp'] or value('lives') < START['lives']: raise Lost(f'{w}: hurt')
        if value('fy') > 424: raise Lost(f'{w}: in the water at {value("fx")}')
    return n
up = lambda k, h: f'{k}+X?etat=2 {k}+X{h}'      # jump and keep the button for h frames
land = lambda k: f'{k}?etat!2'
def jumps(k, at, holds, goal, waits=('',)): return [f'{w}{k}?fx{">" if k == "R" else "<"}{a} {up(k, h)} {land(k)} {goal}' for w in waits for a in at for h in holds]
PARTS = [      # each way: run, jump, land where the next part starts
 ('up to the first ledge', jumps('R', (166, 174, 182, 190), (12, 18, 24), 'is:fy<350 is:fy>320')),
 ('to the arm of the tree, an orb', [f'L?fx<{a} {up("L", h)} {land("L")} is:fy<330 L?fx<{b}' for a in (212, 202) for h in (10, 18) for b in (124, 116)]),
 ('back to the right', jumps('R', (134, 144), (10, 18), '') + ['R?fx>180']),
 ('onto the red flower, an orb', jumps('R', (376, 386, 396, 406, 416, 426, 436, 445), (4, 10, 16), 'is:fx>440 is:fx<510 is:fy<372')),
 ('over the water, three orbs', jumps('R', (452, 460, 468, 476), (8, 16, 24, 32), 'is:fx>574') + [f'{w} {up("R", h)} {land("R")} is:fx>574' for w in (6, 12, 20, 30) for h in (16, 24)]),
 ('onto the second ledge', jumps('R', (610, 618, 626, 634, 642, 650), (8, 12, 16, 24), 'is:fy<370 R?fx>690') + ['R?fx>690']),
 ('over the second water, an orb', jumps('R', (795, 805, 815, 822), (8, 14, 20, 28), 'is:fx>890')),
 ('over the third water, an orb', jumps('R', (925, 935, 942, 950), (8, 14, 20, 28), 'is:fx>1020')),
 ('up: the third ledge', [f'R?fx>{a} R+X?etat=2 X16 R?fx>1185 ?etat!2 is:fy<380' for a in (1144, 1150, 1156)] + jumps('R', (1130, 1140, 1150), (16, 24), 'is:fy<380')),
 ('up: the wooden arm', ['R+X?etat=2 X16 R?fx>1215 ?etat!2 is:fy<320'] + [f'R{d} {up("R", h)} {land("R")} is:fy<320' for d in (1, 8) for h in (16, 24)]),
 ('up: the ledge on the left', [f'L{t} L+X?etat=2 L+X{h} L?fx<{x} ?etat!2 is:fy<270' for t in (1, 4) for h in (16, 20) for x in (1160, 1150)] + jumps('L', (1210, 1200), (16, 24), 'is:fy<270')),
 ('up: the next ledge', [f'L?fx<{a} L+X?etat=2 L+X{h} L?fx<{x} ?etat!2 is:fy<190' for a in (1125, 1118) for h in (18, 24) for x in (1070, 1078)]),
 ('up: the top', [f'R?fx>{a} R+X?etat=2 R+X{h} R?fx>1135 ?etat!2 is:fy<115' for a in (1078, 1074, 1068) for h in (18, 24)] + jumps('R', (1062, 1074), (18, 26), 'is:fy<115')),
 ('to the sign', ['R?fx>1205']),
]
best = []; tried = [0]; T0 = time.time()
def scout(route=()):
    """depth first: when a part has no way, the part before it takes its next best one; the longest route is kept"""
    global best
    i = len(route)
    if i > len(best): best = list(route)
    if i == len(PARTS): return True
    name, ways = PARTS[i]; slot = 2 + i % 10; tried[0] = max(tried[0], i); pilot.slot('save', slot); before = orbs(); found = []; why = []
    for w in ways:
        pilot.slot('load', slot)
        try: n = play(w); found.append((orbs() - before, -n, w))
        except Lost as e: why.append(str(e))
    found.sort(reverse=True); print(f'{name}: {len(found)} of {len(ways)} ways work', found[0] if found else sorted(set(why))[:6], flush=True)
    for g, n, w in found[:4]:
        if time.time() - T0 > 1300 or tried[0] - i >= 10: return False      # late, or this part's save state was used again
        if g < found[0][0]: break                   # never fewer orbs than the best way
        pilot.slot('load', slot); play(w)
        if scout((*route, (name, w))): return True
    return False
def still(name):
    if not call('screenshot_file', path=f'{STILLS}/{name}.png').get('ok'): raise SystemExit(f'FAILED: still {name}')
tap = lambda: call('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)['tap_total']
def dump(a, b, path):
    r = call('audio_wav', path=path, tap=0, start=str(a), count=str(b - a)); print('sound:', r, flush=True)
    if not r.get('ok') or r['frames'] != b - a: raise SystemExit('FAILED: the sound is not whole')
def place(): return {k: value(k) for k in ('fx', 'fy', 'hp', 'lives')} | {'orbs': orbs()}
pilot.connect(); pilot.run('@start'); still('title')
pilot.run('@new_game'); still('map')
pilot.run('until:ingame=1:3000:X is:world=1 is:level=1 is:track=3 200'); pilot.log(True); START.update(hp=value('hp'), lives=value('lives'))
pilot.slot('save', 1); print('the whole route:', scout(), flush=True); route = best
for name, w in route: print('ROUTE', name, '|', w)
pilot.slot('load', 1); f0 = call('frame')['frame']; a = tap(); film = []
try:
    for name, w in route: film_at = len(film); play(w); print(f'picture {film_at}: {name}, orbs {orbs()}', flush=True)
except Lost as e: print(f'LOST while filming, the pictures up to {film_at} are good: {e}', flush=True)
keys, film = film, None; b = tap(); f1 = call('frame')['frame']; end = place(); n = len(keys); print(f'{n} pictures, guest frames {f0 + 1} to {f1}', end, flush=True)
if f1 - f0 != n: raise SystemExit('FAILED: pictures and guest frames differ')
open(OUT + '/pictures-done', 'w').write(f'{n}\n')
dump(a, b, OUT + '/sound-same-run.wav')
runs = []
for k in keys:
    if runs and runs[-1][0] == k: runs[-1][1] += 1
    else: runs.append([k, 1])
pilot.slot('load', 1); g0 = call('frame')['frame']; a = tap()
for k, c in runs: pilot.step(c, k)
b = tap(); again = place(); same = again == end and call('frame')['frame'] - g0 == n; print('played again:', again, 'the same' if same else 'NOT THE SAME', flush=True)
if same: dump(a, b, OUT + '/sound.wav')
with open(OUT + '/buttons.txt', 'w') as f: f.write(''.join(f'{c} {k or "-"}\n' for k, c in runs))
NAMES = dict(E='SELECT', S='START', U='UP', R='RIGHT', D='DOWN', L='LEFT', L2='L2', R2='R2', L1='L1', R1='R1', T='TRIANGLE', O='CIRCLE', X='CROSS', Q='SQUARE'); at = 0
with open(OUT + '/input-script.txt', 'w') as f:      # the same buttons for the framework's own recorder (--input-script), from the same save state
    for k, c in runs + [['', 1]]: f.write(f"{at} {'+'.join(NAMES[i] for i in k.split('+')) if k else '-'}\n"); at += c
with open(OUT + '/take.txt', 'w') as f: f.write(f'''version: public macOS kit 0.1.0 (tag v0.1.0), installed from GitHub on an Apple M1 MacBook Pro
options: the kit's own, no mod, original textures, 4:3, native resolution
plan: level 1-1 of a new game, {end['orbs']} orbs, no hit, no life lost; buttons.txt has the buttons (pictures, buttons)
save state: slot 1
first guest frame: {f0 + 1}
last guest frame: {f1}
pictures: {n}, one per guest frame, f0000.png to f{n - 1:04d}.png
sound: {'sound.wav, the same buttons played again at a stretch from the same save state' if same else 'sound-same-run.wav, recorded with the pictures'}
sound samples: {a} to {b}
''')
print('unknown dispatches:', call('dispatch_stats').get('miss_total'))
pilot.run('R?etat=3 is:sub=23 until:level=2:900: until:ingame=1:900: 100 is:level=2'); still('level-1-2')      # last: it needs the whole route
