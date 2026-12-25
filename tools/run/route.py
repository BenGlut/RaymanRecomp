#!/usr/bin/env python3
"""route.py title|level [seconds]: drive the running game (port 4374) by what its memory says. Pictures: logs/shots. Exit 0 = every question answered yes.
title: does the free OpenBIOS start the game; does CD track 2 play and end (the jingle of the first screen: the game waits for its end); title menu.
level: the same, then the first level with its own music.
Addresses of the European program: names from RayCarrot/rayman-ps1-modding (MIT), symbols/addrs-e.txt. Track numbers are BCD, as the drive gives them."""
import os, re, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call, frames, picture
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
if len(sys.argv) < 2 or sys.argv[1] not in ('title', 'level'): sys.exit(__doc__)
GOAL = sys.argv[1]; LIMIT = float(sys.argv[2]) if len(sys.argv) > 2 else 420
ADDR = dict(menu=(0x801FAE58, 1), ingame=(0x801CE38D, 1), world=(0x801FD360, 2), level=(0x801FC730, 2), video=(0x801CEAC0, 1),
            track=(0x801D6FA0, 1), reports=(0x801FC710, 2), finished=(0x801CE3C8, 2))
START, CROSS = 0xFFF7, 0xBFFF                                            # active low
def state():
    return {k: int.from_bytes(bytes.fromhex(call('read_ram', addr=hex(a), len=n)['hex']), 'little') for k, (a, n) in ADDR.items()}
def cd():                                                                # sound that came from the disc since the start
    t = next(t for t in call('audio_stats')['taps'] if 'cd' in t['name'].lower()); return t['frames'], t['audible'], t['peak']
def shot(n): picture(f'{W}/logs/shots/{n}.png')
def fail(why):
    try: shot('route-stuck'); print(state(), call('cdrom_state'))
    except (OSError, ValueError, SystemExit) as e: print('no answer from the game:', e)
    sys.exit(f'FAILED: {why}')
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
else: sys.exit('FAILED: the debug server never answered')
t0 = time.time(); f0 = call('frame')['frame']; left = lambda: LIMIT - (time.time() - t0)
bios = re.findall(r'loading BIOS from (.*)', open(f'{W}/logs/game.log', errors='replace').read())
print('BIOS:', bios or 'not said in logs/game.log', '| video:', call('vblank_rate'), flush=True)
if not bios or 'openbios' not in bios[-1].lower(): fail('the program does not say that it runs on OpenBIOS')

# 1. The game's own code runs, and track 2 plays to its end. No button is pressed before that.
a = cd(); s = state()
while not (s['track'] == 0x02 and s['reports'] > 0):
    if left() < 0: fail('CD track 2 never reported a position (the game did not get to its first screen)')
    time.sleep(0.05); s = state()                                        # each question is a connection: no faster, or the Mac runs out of them
print(f'{time.time() - t0:6.1f}s frame {call("frame")["frame"]}: OpenBIOS started the game; track 2 reports its position', flush=True); shot('track-2')
end = call('frame')['frame'] + 1500                                       # the track lasts about 11 s = 550 frames
while not state()['finished']:
    if call('frame')['frame'] > end or left() < 0: fail('the end of track 2 never came: the game waits for it for ever')
    time.sleep(0.05)
b = cd(); print(f'track 2 ended at frame {call("frame")["frame"]}: {(b[0] - a[0]) / 44100:.1f} s of disc sound, {(b[1] - a[1]) / 44100:.1f} s audible, loudest {b[2]}', flush=True)
print('sound file (only with build.sh measure):', call('audio_wav', path=f'{W}/logs/track-2.wav', tap=1))
if b[1] - a[1] < 44100: fail('track 2 is silent')
print('TRACK 2 PLAYED', flush=True)

# 2. START, START, CROSS... until the goal is reached.
old = None; n = k = 0; title = False
while left() > 0:
    s = state(); key = tuple(s[x] for x in ('menu', 'ingame', 'world', 'level', 'video', 'track'))
    if key != old: n += 1; old = key; print(f'{time.time() - t0:6.1f}s frame {call("frame")["frame"]} {s}', flush=True); frames(25); shot(f'route-{n:02d}')
    if s['menu'] in (1, 2) and not title:
        title = True; frames(100); shot('title'); print('TITLE MENU reached: look at logs/shots/title.png', flush=True)
        if GOAL == 'title': break
    if title and s['ingame'] == 1 and s['world'] == 1 and s['level'] == 1:
        frames(200); shot('level-a'); a = cd(); r = state(); call('set_input', port=1, buttons=hex(0xFFDF)); frames(100); call('clear_input'); shot('level-b'); frames(200)
        b = cd(); e = state(); print(f'FIRST LEVEL reached; track {e["track"]:02x}, reports {r["reports"]} -> {e["reports"]}, {(b[1] - a[1]) / 44100:.1f} s audible in 300 frames', flush=True)
        if e['reports'] == r['reports'] or b[1] - a[1] < 44100: fail('the music of the level is not heard')
        break
    call('set_input', port=1, buttons=hex(CROSS if k % 3 == 2 else START)); frames(6); call('clear_input'); k += 1; frames(60)
else: fail('the title menu was not reached' if not title else 'the first level was not reached')
d = time.time() - t0; print(f'{(call("frame")["frame"] - f0) / d:.1f} VBlanks a second (means nothing if the game ran without a window)')
miss = call('dispatch_stats'); print('unknown dispatches:', miss); print('code run by the interpreter:', call('dirty_ram_stats'))
if miss.get('miss_total') != 0: fail('code was called that nobody translated')
print(f'ROUTE OK: {GOAL}')
