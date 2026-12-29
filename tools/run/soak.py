#!/usr/bin/env python3
"""soak.py <minutes>: play at normal speed, on the clock, without a pause and without help, for <minutes>. Start the game WITHOUT PSX_X_DEBUG_PAUSE and
with a window (run.sh opens a hidden one): only then does the speed count. From power-on to level 1-1, then random moves; a game that is over is started again.
Every 30 seconds: pictures a second, sound gaps, code run by the interpreter, unknown code, memory, the machine's load, draws that wait for their HD picture. Fails on a stop, a slow half minute, a gap or unknown code.
Only real play counts (rule C98): Rayman is put back at the start of level 1-1 (a save state) every HOLD seconds and walks left and right and jumps on the
flat ground there. A half minute in which a life was lost, the level was left or Rayman did not move is not counted. A gap made by a load is told apart."""
import os, random, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call
from pilot import pad, shot, value
if len(sys.argv) < 2: sys.exit(__doc__)
def press(keys, sec=0.1, rest=0.25): call('set_input', port=1, buttons=hex(pad(keys))); time.sleep(sec); call('clear_input'); time.sleep(rest)
ZERO = os.environ.get('SOAK_VOLUME') == '0'      # the program's volume is at zero (player.sh with SOAK_REAL=1): nothing may reach the speakers, the music is heard inside
def sound():
    a = call('audio_stats')
    if ZERO and a['taps'][2]['nonzero']: sys.exit('FAILED: not silent, stopped at once')
    return a['underruns'] + a['out']['underruns'], a['out']['overflow_drops'], a['taps'][0 if ZERO else 2]['audible']
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
random.seed(1995); pid = subprocess.check_output(['lsof', '-t', '-iTCP:4374', '-sTCP:LISTEN'], text=True).split()[0]
print('video:', call('vblank_rate'), 'dithering:', call('dithering').get('mode')); [(time.sleep(1), sound()) for _ in range(36)]; press('X'); T0 = time.time()
while value('ingame') != 1:
    if time.time() - T0 > 240: shot('stuck'); sys.exit(f'FAILED: no level after 4 minutes, menu {value("menu")}')
    press('X' if value('menu') else 'S', rest=1.2)
print(f'level reached {time.time() - T0:.0f} s after the language', flush=True)
time.sleep(4); print('state saved:', call('savestate', op='save', slot=2), flush=True); time.sleep(2)
spot = lambda: (value('fx'), value('fy'))
MOVES = [('R', .4, 4), ('L', .4, 4), ('R+X', .3, 2), ('L+X', .3, 2), ('X', .3, 3), ('Q', .3, 2), ('D', .4, 1), ('U', .4, 1)]
HOLD = float(os.environ.get('HOLD') or 8)
def memory(name):                       # what macOS counts, by region; it stops the game for a moment, so never inside the measure
    t = subprocess.run(['vmmap', '-summary', pid], capture_output=True, text=True).stdout; open(f'logs/memory-{name}.txt', 'w').write(t)
    print(f'memory, {name}:', *[' '.join(l.split()) for l in t.splitlines() if l.startswith(('Physical footprint', '__DATA ', 'MALLOC_', 'IOKit', 'IOAccelerator', 'TOTAL '))], sep='\n   ', flush=True)
cpu = lambda: sum(float(x) * 60 ** i for i, x in enumerate(reversed(subprocess.check_output(['ps', '-o', 'time=', '-p', pid], text=True).strip().split(':')))); memory('start'); time.sleep(5)      # vmmap froze the game (0.8 s on a Mac mini M4): the sound fills again before the count starts
waiting = lambda: (lambda r: r.get('matched_draws', 0) - r.get('applied_draws', 0))(call('hd_textures')); h1 = waiting()      # draws whose HD picture was not loaded yet
lives, played, total, frames, deaths, heard, xs, dead, held, loads, load_gaps, done, off, busy = value('lives'), 0.0, 0.0, 0, 0, 0, [], False, time.time(), 0, 0, 0, 0.0, 0.0; c0 = cpu(); t0 = last = time.time(); f1 = call('frame')['frame']; s0 = s1 = sound(); interp = lambda: {k: v for k, v in call('dirty_ram_stats').items() if isinstance(v, int) and k != 'id'}; print('interpreter at the start:', interp()); bad = []; n = 0; slow = 99; seen = {}
def put_back():                     # the state of the start of the level again; the sound of the load itself is counted apart
    global held, loads, load_gaps, s1, lives, f1, done, off          # a load may turn the frame counter back: its time is left out of the speed
    t = time.time(); done += call('frame')['frame'] - f1; u = sound(); call('savestate', op='load', slot=2); time.sleep(.7); w = sound()
    f1 = call('frame')['frame']; held = time.time(); off += held - t; loads += 1; load_gaps += w[0] - u[0]
    s1 = (s1[0] + w[0] - u[0], s1[1] + w[1] - u[1], s1[2]); lives = value('lives')
while time.time() - t0 < float(sys.argv[1]) * 60:
    if value('lives') < lives: deaths += lives - value('lives'); dead = True; put_back()
    elif value('ingame') != 1 or time.time() - held >= HOLD: put_back()
    else:
        keys, sec, _ = random.choices(MOVES, [m[2] for m in MOVES])[0]; press(keys, sec * random.uniform(.6, 1.4), .1); xs.append(spot()); lives = max(lives, value('lives'))
    now = time.time(); k = (value('world'), value('level')); seen[k] = seen.get(k, 0) + 1
    if now - last < 30: continue
    f, s, d = call('frame')['frame'], sound(), call('dispatch_stats'); got = done + f - f1; v = got / (now - last - off); slow = min(slow, v); n += 1
    rss = int(subprocess.check_output(['ps', '-o', 'rss=', '-p', pid], text=True)) // 1024
    print(f'{time.strftime("%F %T")} {now - t0:6.0f} s  {v:5.2f} a second  gaps {s[0] - s1[0]}  dropped {s[1] - s1[1]}  heard {(s[2] - s1[2]) / 44100:4.1f} s  unknown {d["miss_total"]}  {rss} MB  world {k[0]} level {k[1]} track {value("track")} lives {value("lives")}  load {os.getloadavg()[0]:.1f}  waiting for HD {(h := waiting()) - h1}', flush=True)
    if v < 49: bad.append(f'{v:.1f} pictures a second at {now - t0:.0f} s')
    if s[0] != s1[0]: bad.append(f'{s[0] - s1[0]} sound gaps before {now - t0:.0f} s')
    if s[2] == s1[2]: bad.append(f'silence before {now - t0:.0f} s')
    if d['miss_total']: bad.append('unknown code')
    heard += s[2] - s1[2]; total += now - last; frames += got; busy += now - last - off; done, off = 0, 0.0
    moved = len(xs) > 1 and max(max(q[i] for q in xs) - min(q[i] for q in xs) for i in (0, 1)) >= 24
    if n % 4 == 0: shot(f'soak-{n // 4:02d}')
    if moved and not dead: played += now - last
    else: print(f'       not counted ({"a life lost" if dead else "Rayman did not move"})', flush=True)
    xs, dead = [], False
    last, f1, s1, h1 = now, f, s, h
d = time.time() - t0; print(f'{d / 60:.1f} minutes, {frames / max(busy, 1):.2f} pictures a second, slowest half minute {slow:.2f}, processor {(cpu() - c0) / d * 100:.0f} % of one core, places {seen}')
print(f'played {played / 60:.1f} of {total / 60:.1f} minutes, {deaths} deaths, sound heard {heard / 44100:.0f} s; put back {loads} times, {load_gaps} gaps at those loads')
print('interpreter at the end:', interp()); print('calls of translated code:', call('dispatch_stats'))
memory('end'); print('HD:', {k: v for k, v in call('hd_textures').items() if k in ('replacement_count', 'draw_queries', 'matched_draws', 'applied_draws')})
sys.exit('FAILED: ' + '; '.join(bad[:10]) if bad else 0)
