#!/usr/bin/env python3
"""sound_clock.py <seconds>: does the sound output keep up with the game? Waits on the language menu, which is silent, and counts gaps and dropped sound.
Nothing is heard, so it can use the real sound device: GAME_AUDIO=coreaudio tools/run/run.sh build-release tools/run/sound_clock.py 60
Run it first without GAME_AUDIO: it says whether the menu is really silent. The silent test device (dummy) reads too slowly and drops sound by itself."""
import os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call
if len(sys.argv) < 2: sys.exit(__doc__)
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
def get(): a = call('audio_stats'); return a['underruns'] + a['out']['underruns'], a['out']['overflow_drops'], a['taps'][2]['nonzero'], a['taps'][2]['frames'], call('frame')['frame'], a['out']
time.sleep(38); s, t = get(), time.time(); time.sleep(float(sys.argv[1])); e, d = get(), time.time() - t
print(f'{d:.0f} s: gaps {e[0] - s[0]}, dropped {e[1] - s[1]} frames ({(e[1] - s[1]) / d / 441:.2f} %), {(e[4] - s[4]) / d:.2f} pictures a second, samples that are not zero since the start: {e[2]} of {e[3]}; {e[5]}')
