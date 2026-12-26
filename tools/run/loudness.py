#!/usr/bin/env python3
"""loudness.py: is the CD music as loud as the console plays it? In level 1-1 (after the plans start and load_game, with PSX_X_DEBUG_PAUSE=1), 6 seconds of sound:
 1. what the drive gives the sound chip, compared with the disc's own track, sample by sample;
 2. what the sound chip gives, compared with that music: the measured gain must be the one the game sets in the chip (CD volume x main volume)."""
import array, glob, os, re, sys, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pilot
from dbg import call
W = pilot.W; pilot.connect(); pilot.run('@start @load_game 300'); g = pilot.value('track'); N = 6 * 44100
def tap(t):
    p = f'{W}/logs/tap{t}.wav'; end = call('audio_wav', tap=t, path=p, start=-1, count=1)['tap_total']   # start=-1 is the OLDEST sound kept, so ask from the end
    r = call('audio_wav', tap=t, path=p, start=str(end - N), count=N); assert r['ok'], r
    w = wave.open(p); return w.readframes(w.getnframes())
cd, out, st = tap(1), tap(0), call('spu_status'); names = re.findall(r'FILE "(.+?)"', open(glob.glob(f'{W}/ISO/*.cue')[0]).read()); disc = open(f'{W}/ISO/{names[g - 1]}', 'rb').read()
at = disc.find(cd[:4096]); print(f'track {g}: {len(cd) // 4} samples from the drive, found on the disc at {at / 176400:.2f} s')
same = at >= 0 and disc[at:at + len(cd)] == cd; print('  1. the same as the disc, sample by sample:', same)
a = lambda b: array.array('h', b[:len(b) // 4 * 4])
o, m = a(out)[0::2][-3 * 44100:], a(cd)[0::2]; best = (0, 0, 0)
def fit(lag, step):                       # gain and likeness of the sound that comes out and the music given <lag> samples before
    x = m[len(m) - len(o) - lag:len(m) - lag][::step]; y = o[::step]; xx = sum(v * v for v in x); yy = sum(v * v for v in y); xy = sum(p * q for p, q in zip(x, y))
    return (xy / (xx * yy) ** .5 if xx and yy else 0), xy / (xx or 1), lag
best = max(fit(l, 97) for l in range(0, 44100)); best = max(fit(l, 1) for l in range(max(0, best[2] - 2), best[2] + 3))
want = st['cd_l'] / 32768 * st['main_l'] / 16383; print(f'  2. gain measured {best[1]:.4f}, set by the game {want:.4f} (CD {st["cd_l"]}, main {st["main_l"]}), likeness {best[0]:.3f}, delay {best[2]} samples')
sys.exit(0 if same and best[0] > .9 and abs(best[1] / want - 1) < .1 else 'FAILED: the music is not as the disc and the game ask')
