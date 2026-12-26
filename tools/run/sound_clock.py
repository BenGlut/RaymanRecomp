#!/usr/bin/env python3
"""sound_clock.py <seconds> [state]: does the sound output keep up with the game? Counts gaps and dropped sound, in silence, so the real sound device can be used:
GAME_AUDIO=coreaudio tools/run/run.sh build-release tools/run/sound_clock.py 120 5
Waits on the language menu, which is silent; with a state (made by the plan silent_level1: the game's volumes at zero) it then plays random moves there.
Stops at once if any sample is not zero. The silent test device (dummy) reads too slowly and makes the game drop sound."""
import os, random, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call
from pilot import pad, value
if len(sys.argv) < 2: sys.exit(__doc__)
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
def get():
    a = call('audio_stats'); r = a['underruns'] + a['out']['underruns'], a['out']['overflow_drops'], a['taps'][2]['nonzero'], a['taps'][2]['frames'], call('frame')['frame'], a['out'], a['taps'][1]['audible']
    if r[2]: sys.exit(f'FAILED: not silent, {r[2]} samples')
    return r
for _ in range(38): get(); time.sleep(1)
if len(sys.argv) > 2:
    if not call('savestate', op='load', slot=int(sys.argv[2])).get('ok'): sys.exit('FAILED: no such state')
    time.sleep(3)
    if value('ingame') != 1: sys.exit('FAILED: the state is not in a level')
random.seed(1995); s, t = get(), time.time()
while time.time() - t < float(sys.argv[1]):
    if len(sys.argv) > 2: call('set_input', port=1, buttons=hex(pad(random.choice(['R', 'R+X', 'L', 'X', 'D'])))); time.sleep(random.uniform(.2, 1.2)); call('clear_input'); time.sleep(.1)
    else: time.sleep(1)
    get()
e, d = get(), time.time() - t
print(f'{d:.0f} s, world {value("world")} level {value("level")}: gaps {e[0] - s[0]}, dropped {e[1] - s[1]} frames ({(e[1] - s[1]) / d / 441:.2f} %), {(e[4] - s[4]) / d:.2f} pictures a second, CD music read {(e[6] - s[6]) / 44100:.0f} s; {e[5]}')
sys.exit(1 if e[0] != s[0] or e[1] != s[1] else 0)
