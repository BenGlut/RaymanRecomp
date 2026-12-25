#!/usr/bin/env python3
"""route.py [seconds]: drive the running game (port 4374) to the title screen, then into the first level, by what its memory says.
Prints every change of state, takes a picture at each, and fails loudly at the time limit. Exit 0 = level reached and its music plays.
Addresses of the European program: names from RayCarrot/rayman-ps1-modding (MIT), symbols/addrs-e.txt."""
import array, os, sys, time, wave
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from dbg import call
W = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..')); LIMIT = float(sys.argv[1]) if len(sys.argv) > 1 else 420
ADDR = dict(menu=(0x801FAE58, 1), ingame=(0x801CE38D, 1), world=(0x801FD360, 2), level=(0x801FC730, 2), new_level=(0x801FC6B0, 2),
            video=(0x801CEAC0, 1), track=(0x801D6FA0, 1), reports=(0x801FC710, 2), timer=(0x801D6FD0, 4))
START, CROSS, RIGHT = 0xFFF7, 0xBFFF, 0xFFDF
def ram(name):
    a, n = ADDR[name]; h = call('read_ram', addr=hex(a), len=n)
    return int.from_bytes(bytes.fromhex(h.get('hex') or h.get('data')), 'little')
def state(): return {k: ram(k) for k in ADDR}
def press(b, hold=0.12): call('set_input', buttons=hex(b)); time.sleep(hold); call('clear_input')
def shot(n): call('present_shot', path=f'{W}/logs/shots/{n}.png')
def rate(s=5.0):
    f, t, g = call('frame')['frame'], time.time(), ram('timer'); time.sleep(s)
    d = time.time() - t; return (call('frame')['frame'] - f) / d, (ram('timer') - g) / d
for _ in range(120):
    try: call('frame'); break
    except (OSError, ValueError): time.sleep(0.5)
t0 = time.time(); old = None; n = 0; title = False; k = 0
while time.time() - t0 < LIMIT:
    s = state(); key = tuple(s[x] for x in ('menu', 'ingame', 'world', 'level', 'video', 'track'))
    if key != old:
        n += 1; print(f'{time.time() - t0:6.1f}s frame={call("frame")["frame"]} {s}', flush=True); time.sleep(0.6); shot(f'route-{n:02d}'); old = key
    if s['menu'] in (1, 2) and not title:
        title = True; time.sleep(2); shot('title'); print('TITLE MENU reached (look at logs/shots/title.png)', flush=True)
    if s['ingame'] == 1 and s['world'] == 1 and s['level'] == 1:
        print('FIRST LEVEL reached', flush=True); break
    press(CROSS if k % 3 == 2 else START); k += 1; time.sleep(1.2)
else:
    shot('route-stuck'); print('FAILED: first level not reached', state()); sys.exit(1)
time.sleep(4); shot('level-1a'); a = ram('reports'); press(RIGHT, 2.0); shot('level-1b'); r = rate(); b = ram('reports')
print(f'game frames a second {r[0]:.1f}, steps of the game a second {r[1]:.1f}; music position reports {a} -> {b}, track (BCD) {ram("track"):02x}')
print('sound:', call('audio_wav', path=f'{W}/logs/level-1.wav'))
print('CD sound alone:', call('audio_wav', path=f'{W}/logs/level-1-cd.wav', tap=1))
def loudest(p):
    with wave.open(p) as w: w.setpos(max(0, w.getnframes() - 3 * w.getframerate())); d = w.readframes(3 * w.getframerate())
    a = array.array('h', d); return max(map(abs, a), default=0)
peak = loudest(f'{W}/logs/level-1-cd.wav'); print('loudest CD sample in the last 3 s:', peak)
print('CD:', call('cdrom_state')); print('code run by the interpreter:', call('dirty_ram_stats')); print('native code:', call('overlay_loader_status'))
if b == a: print('FAILED: no music position report'); sys.exit(1)
if peak < 200: print('FAILED: the music track is silent'); sys.exit(1)
print('ROUTE OK')
