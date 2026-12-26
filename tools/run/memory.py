#!/usr/bin/env python3
"""memory.py <pictures>: does the game's memory grow without end? Random play as fast as possible (GAME_WINDOW=--headless, no pause), counted in pictures;
eight times on the way: resident memory and what macOS counts for the program (footprint), then the regions that grew (vmmap)."""
import os, random, re, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call
from pilot import pad, value
if len(sys.argv) < 2: sys.exit(__doc__)
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
pid = subprocess.check_output(['lsof', '-t', '-iTCP:4374', '-sTCP:LISTEN'], text=True).split()[0]; F = lambda: call('frame')['frame']
def press(k, s=.05, r=.03): call('set_input', port=1, buttons=hex(pad(k))); time.sleep(s); call('clear_input'); time.sleep(r)
def size(t): n = re.match(r'([\d.]+)([KMG]?)', t); return float(n[1]) * {'K': 1 / 1024, 'M': 1, 'G': 1024, '': 1 / 1048576}[n[2]]
def regions():
    p = subprocess.run(['vmmap', '-summary', pid], capture_output=True, text=True); d = {}
    for l in p.stdout.splitlines():
        m = re.match(r'(\S.*?)\s{2,}([\d.]+[KMG]?)\s+([\d.]+[KMG]?)\s+([\d.]+[KMG]?)\s+([\d.]+[KMG]?)\s', l)
        if m: d[m[1]] = size(m[4]) + size(m[5])       # touched + swapped or compressed
    f = re.search(r'Physical footprint:\s+(\S+)', p.stdout); return d, f and f[1], p.stderr.strip()[:200]
random.seed(1995); total = int(sys.argv[1])
while F() < 1750: time.sleep(.1)
press('X', .1, .2); t = time.time()                    # the language
while value('ingame') != 1:
    if time.time() - t > 60: sys.exit(f'FAILED: no level after a minute, menu {value("menu")}')
    press('X' if value('menu') else 'S', r=.2)
f0, t0 = F(), time.time(); first = None
for k in range(9):
    while F() - f0 < total * k // 8: press(random.choice(['R', 'R', 'R+X', 'R+X', 'L', 'X', 'Q', 'D']), random.uniform(.03, .2)) if value('ingame') == 1 else press('X', r=.1)
    d, foot, err = regions(); first = first or d; rss = int(subprocess.check_output(['ps', '-o', 'rss=', '-p', pid], text=True)) // 1024
    print(f'{F() - f0:7d} pictures = {(F() - f0) / 49.75 / 60:5.1f} min of play, {time.time() - t0:4.0f} s: resident {rss} MB, footprint {foot} {err}', flush=True)
for n in sorted(d, key=lambda n: first.get(n, 0) - d[n])[:8]: print(f'  {n}: {first.get(n, 0):.1f} -> {d[n]:.1f} MB')
print('rewind:', call('rewind_status'))
if os.environ.get('MallocStackLogging'):          # who asked for the large blocks: start the game with MallocStackLogging=lite
    t = subprocess.run(['malloc_history', pid, '-allBySize'], capture_output=True, text=True); open('logs/memory-blocks.txt', 'w').write(t.stdout + t.stderr)
    for l in [l for l in t.stdout.splitlines() if ' bytes' in l][:16]: print(' ', re.sub(r'0x[0-9a-f]+ \(in [^)]*\)|0x[0-9a-f]+', '', l)[:60], '|', ' < '.join(x.strip() for x in l.split('|')[::-1][:7])[:330])
