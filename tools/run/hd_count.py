#!/usr/bin/env python3
"""hd_count.py <direct | order> <worlds, e.g. 1,2>: in every level of these worlds, how many of the draws with a texture found an HD picture.
Start the game first, with the HD pack and PSX_X_DEBUG_PAUSE=1 (run.sh keeps the variable). Two ways to come into a level, never mixed in one figure:
  direct   each level from the map of a new game, by a save state that is loaded again before each level. No level was played before it, so a loss
           here belongs to the level itself.
  order    the levels of a world one after the other, as a player meets them, from the first to the last. This is the public figure: it also shows
           what a level loses because of those played before it.
In both, the same moves are made in the level, chosen by a fixed draw, and the count starts 40 frames after its first picture.
A line for each level, and the memory every five levels: LEVEL <way> <world> <level> <found> <draws>. A level that was not reached is named, and is never counted as good."""
import random, re, subprocess, sys
from pilot import *
LEVELS = {1: 21, 2: 18, 3: 13, 4: 13, 5: 12, 6: 4}
def wait(ok, most, key=''):
    for _ in range(most // 20):
        if ok(): return True
        step(4, key); step(16)
    return ok()
def count(): r = call('hd_textures'); return r['matched_draws'], r['draw_queries']
def memory():                               # what macOS counts for the game, after the last level of a stretch of five
    pid = subprocess.run(['lsof', '-t', '-iTCP:4374', '-sTCP:LISTEN'], capture_output=True, text=True).stdout.split()[0]
    m = re.search(r'Physical footprint:\s+(\S+)', subprocess.run(['vmmap', '-summary', pid], capture_output=True, text=True).stdout); return m[1] if m else '?'
playing = lambda w, n: value('ingame') == 1 and value('new_level') == 0 and value('world') == w and value('level') == n
def play(way, w, n):
    call('write_ram', addr='0x801E4230', val='0x9'); step(40); a = count(); random.seed(w * 100 + n); step(100)      # nine lives, so that the moves never end the game
    for k in range(14):
        step(random.randint(20, 60), random.choice(['R', 'R', 'R+X', 'R+X', 'L', 'L+X', 'Q', 'D', 'U', 'X'])); step(4)
        if k == 3: shot(f'{way}-{w}-{n:02d}')
    b = count(); here = value('world'), value('level')
    print('LEVEL', way, w, n, b[0] - a[0], b[1] - a[1], '' if here == (w, n) else f'(the moves led to {here[0]}-{here[1]})', flush=True)
def main(way, worlds):
    connect(); run('@start @new_game'); lost = []; slot('save', 1)
    for w in worlds:
        for n in range(1, LEVELS[w] + 1):
            if way == 'direct' or n == 1: slot('load', 1); go_to(w, n); ok = wait(lambda: playing(w, n), 4000, 'X')
            else: wait(lambda: value('ingame') == 1 and value('new_level') == 0, 2400); level_now(n); step(20); ok = wait(lambda: playing(w, n), 2400)
            if ok: play(way, w, n)
            else: shot(f'{way}-{w}-{n:02d}-lost'); print('NOT REACHED', way, w, n, state(), flush=True); lost.append((w, n))
            if ok and (n % 5 == 0 or n == LEVELS[w]): print('MEMORY', w, n, memory(), flush=True)
    print('done; not reached:', lost, 'unknown code:', call('dispatch_stats').get('miss_total'))
if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('direct', 'order'): sys.exit(__doc__)
    main(sys.argv[1], [int(w) for w in sys.argv[2].split(',')])
