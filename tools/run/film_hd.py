#!/usr/bin/env python3
"""film_hd.py <folder> <buttons.txt> [first picture] [pictures]: the buttons of a take of film.py played again from power-on, and every picture kept as the window
shows it (f0000.png and up). Run it twice through run.sh with PSX_X_DEBUG_PAUSE=1 and GAME_RES=4x, once with GAME_HD=<pack>: same buttons, same guest frames.
places.txt has the guest frame and where Rayman is at each picture: the two files must be equal (cmp). sound.wav is the game's sound of the same pictures."""
import os, struct, sys, zlib
from concurrent.futures import ThreadPoolExecutor
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pilot
from dbg import call
from pilot import value, ram, W
OUT = os.path.abspath(sys.argv[1]); first = int(sys.argv[3]) if len(sys.argv) > 3 else 0; most = int(sys.argv[4]) if len(sys.argv) > 4 else 10 ** 6; os.makedirs(OUT, exist_ok=True)
runs = [(int(n), '' if k == '-' else k) for n, k in (l.split() for l in open(sys.argv[2]))]; keys = [k for n, k in runs for _ in range(n)]; last = min(len(keys), first + most)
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
packer = ThreadPoolExecutor(3); jobs = []
tap = lambda: call('audio_wav', path=f'{W}/logs/one.wav', tap=0, start=-1, count=1)['tap_total']
pilot.connect(); pilot.run('@start'); pilot.run('@new_game'); pilot.run('until:ingame=1:3000:X is:world=1 is:level=1 is:track=3 200')
pilot.slot('save', 1); pilot.slot('load', 1); places = []
for i, k in enumerate(keys[:last]):
    if i >= first:
        a = call('present_shot_seq')['seq']; r = call('present_shot', path=f'{OUT}/f{i - first:04d}.png')
        if not r.get('ok'): sys.exit(f'FAILED: {r}')
    pilot.step(1, k)
    if i >= first:
        if call('present_shot_seq')['seq'] == a: sys.exit(f'FAILED: picture {i} did not come in its own frame')
        jobs.append(packer.submit(smaller, f'{OUT}/f{i - first:04d}.png'))
        if len(jobs) > 20: jobs[-20].result()          # never more than 20 big ones on the disk
        places.append(f"{call('frame')['frame']} {k or '-'} {value('fx')} {value('fy')} {value('hp')} {ram(0x801E4236, 1)}\n")
for j in jobs: j.result()
open(OUT + '/places.txt', 'w').writelines(places); print(f'{len(places)} pictures, first and last:', places[0].strip(), '|', places[-1].strip(), flush=True)
def hold(part):                                      # the same buttons at a stretch
    j = 0
    while j < len(part):
        n = 1
        while j + n < len(part) and part[j + n] == part[j]: n += 1
        pilot.step(n, part[j]); j += n
pilot.slot('load', 1); hold(keys[:first]); a = tap(); hold(keys[first:last]); b = tap()
r = call('audio_wav', path=OUT + '/sound.wav', tap=0, start=str(a), count=str(b - a)); print('sound:', r)
print('HD:', {k: v for k, v in call('hd_textures').items() if k in ('replacement_count', 'draw_queries', 'applied_draws')})
sys.exit(0 if r.get('ok') and r['frames'] == b - a else 'FAILED: the sound is not whole')
