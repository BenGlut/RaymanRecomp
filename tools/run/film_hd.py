#!/usr/bin/env python3
"""film_hd.py <folder> <buttons.txt> [first picture] [pictures]: the buttons of a take of film.py played again from power-on, and every picture kept as the window
shows it (f0000.png and up). FILM_BEFORE=<buttons of level 1-1>: the take is of level 1-2 (scout.py); FILM_BEFORE=level:9: of 1-9. Run it twice through run.sh with PSX_X_DEBUG_PAUSE=1 and GAME_RES=4x, once with GAME_HD=<pack>: same buttons, same guest frames.
Both with GAME_HD=<pack> and FILM_HD_OFF=1 for the original: a program that loads no pack boots faster and reaches the level on another frame.
places.txt has the guest frame and where Rayman is at each picture: the two files must be equal (cmp). sound.wav is the game's sound of the same pictures.
FILM_SOUND=no: no sound, for a player's program (since 0.2.2 it keeps no history of it). FILM_SOUND=only: the sound and places.txt, no picture, from a program built from the same
sources with -DPSX_DEBUG_TOOLS=ON: an equal places.txt says it is the same play."""
import os, struct, sys, time, zlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pilot
from dbg import call
from pilot import value, ram, W
OUT = os.path.abspath(sys.argv[1]); first = int(sys.argv[3]) if len(sys.argv) > 3 else 0; most = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 6; os.makedirs(OUT, exist_ok=True)
keys = pilot.read_buttons(sys.argv[2]); last = min(len(keys), first + most)
def smaller(path):
    """the game writes its pictures almost without compression, 8 MB each: the same dots again, packed"""
    d = open(path, 'rb').read(); at = 8; head = b''; body = b''
    while at < len(d):
        n = struct.unpack('>I', d[at:at + 4])[0]; kind = d[at + 4:at + 8]
        if kind == b'IDAT': body += d[at + 8:at + 8 + n]
        elif kind != b'IEND': head += d[at:at + 12 + n]
        at += 12 + n
    raw = zlib.decompress(body); body = zlib.compress(raw, 4)
    chunk = lambda k, b: struct.pack('>I', len(b)) + k + b + struct.pack('>I', zlib.crc32(k + b))
    with open(path + '.new', 'wb') as f: f.write(d[:8] + head + chunk(b'IDAT', body) + chunk(b'IEND', b''))
    os.replace(path + '.new', path)
SOUND = os.environ.get('FILM_SOUND', 'yes'); packer = ThreadPoolExecutor(3); jobs = []
tap = lambda: call('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)['tap_total']
pilot.scene(os.environ.get('FILM_BEFORE')); places = []
if os.environ.get('FILM_HD_OFF'):        # the original pictures from a run that started as the HD one did: the pack is loaded, its pictures are not used
    r = call('hd_textures', replacements=0)
    if not r.get('ok'): sys.exit(f'FAILED: {r}')
if os.environ.get('FILM_WINDOW'):        # a window taller than the screen: macOS refuses it at the start, not afterwards
    w, h = map(int, os.environ['FILM_WINDOW'].split('x')); print('window:', call('window_size', w=w, h=h)); pilot.step(2)
time.sleep(3)                       # the program writes "Loaded slot 2" over the picture for 2 seconds of the clock; the game itself is paused
for i, k in enumerate(keys[:last]):
    if i >= first and SOUND != 'only':
        a = call('present_shot_seq')['seq']; r = call('present_shot', path=f'{OUT}/f{i - first:04d}.png')
        if not r.get('ok'): sys.exit(f'FAILED: {r}')
    pilot.step(1, k)
    if i >= first and SOUND != 'only':
        if call('present_shot_seq')['seq'] == a: sys.exit(f'FAILED: picture {i} did not come in its own frame')
        jobs.append(packer.submit(smaller, f'{OUT}/f{i - first:04d}.png'))
        if len(jobs) > 20: jobs[-20].result()          # never more than 20 big ones on the disk
    if i >= first:
        places.append(f"{call('frame')['frame']} {k or '-'} {value('fx')} {value('fy')} {value('hp')} {ram(0x801E4236, 1)}\n")
for j in jobs: j.result()
open(OUT + '/places.txt', 'w').writelines(places); print(f'{len(places)} pictures, first and last:', places[0].strip(), '|', places[-1].strip(), flush=True)
if SOUND == 'no': r = dict(ok=True, frames=0); a = b = 0
else:
    pilot.slot('load', 1); pilot.play_buttons(keys[:first]); a = tap(); pilot.play_buttons(keys[first:last]); b = tap()
    r = call('audio_wav', path=OUT + '/sound.wav', tap=0, start=str(a), count=str(b - a)); print('sound:', r)
print('HD:', {k: v for k, v in call('hd_textures').items() if k in ('replacement_count', 'draw_queries', 'applied_draws')})
sys.exit(0 if r.get('ok') and r['frames'] == b - a else 'FAILED: the sound is not whole')
