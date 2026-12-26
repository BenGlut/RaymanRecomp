#!/usr/bin/env python3
"""scout.py <folder> <buttons of level 1-1, or level:9> <pictures>: find a way through the start of level 1-2 (or of 1-9), without a hit, as long as <pictures>. Each step tries runs and
jumps to the right from a save state and keeps the one that goes furthest; a step with no way goes back. Writes buttons.txt for film_hd.py. Through run.sh, PSX_X_DEBUG_PAUSE=1."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pilot
from dbg import call
from pilot import value, ram
OUT = os.path.abspath(sys.argv[1]); os.makedirs(OUT, exist_ok=True); goal = int(sys.argv[3]); T0 = time.time()
class Lost(Exception): pass
pilot.scene(sys.argv[2]); pilot.log(True); hp, lives, level = value('hp'), value('lives'), value('level'); orbs = lambda: ram(0x801E4236, 1)
def way(w):
    kind, wait, up = w; keys = []
    def go(k):
        pilot.step(1, k); keys.append(k)
        if value('hp') < hp or value('lives') < lives or value('ingame') != 1 or value('level') != level: raise Lost('hurt')
    for _ in range(wait): go(kind)
    if up:
        for i in range(200):
            if i < up: go(kind + '+X')
            else: go(kind)
            if i > 6 and value('etat') != 2: break
        else: raise Lost('never lands')
    for _ in range(4): go('')                        # he stands: a fall or a hit shows now
    if value('etat') == 2:
        for _ in range(60):
            go('')
            if value('etat') != 2: break
        else: raise Lost('falls')
    return keys
WAYS = [('R', w, u) for w in (1, 8, 16, 26, 38) for u in (8, 16, 26)] + [('R', 30, 0), ('R', 60, 0), ('L', 20, 20), ('L', 50, 20), ('L', 50, 0)]
best = []
def scout(done, depth, seen):
    global best
    if time.time() - T0 > 1500 or depth > 40: return False
    s = 2 + depth % 9; pilot.slot('save', s); found = []; x0, y0, o0 = value('fx'), value('fy'), orbs()
    for w in WAYS:
        pilot.slot('load', s)
        try: keys = way(w)
        except Lost: continue
        x, y = value('fx'), value('fy'); where = (x // 12, y // 12)
        if where not in seen: found.append((x - x0 + 60 * (orbs() - o0) + (y0 - y) // 2, w, keys, where))
    found.sort(key=lambda f: -f[0]); print(f'{len(done)} pictures, at {x0} {y0}, orbs {o0}: {len(found)} of {len(WAYS)} ways, best {found[0][:2] if found else None}', flush=True)
    if found and len(done) > len(best): best = done; pilot.write_buttons(OUT + '/buttons.txt', best)      # only a place from where he can go on: not in the water
    if len(best) >= goal: return True
    for n, (_, w, _, where) in enumerate(found[:3]):
        if n and depth_reached[0] - depth >= 9: return False          # this save state was used again
        pilot.slot('load', s); keys = way(w); seen.add(where); depth_reached[0] = max(depth_reached[0], depth + 1)
        if scout(done + ['', ''] + keys, depth + 1, seen): return True
    return False
depth_reached = [0]; ok = scout([], 0, set()); print(f'{len(best)} pictures of {goal}', flush=True)
pilot.slot('load', 1)                                  # the whole way once more, with a picture every second
for i in range(0, len(best), 50): pilot.play_buttons(best[i:i + 50]); call('screenshot_file', path=f'{OUT}/s{i // 50:02d}.png')
print('played again:', {k: value(k) for k in ('fx', 'fy', 'hp', 'lives', 'level')}, 'orbs', orbs()); sys.exit(0 if ok and value('hp') >= hp and value('lives') >= lives else 'FAILED: too short, or not the same way again')
