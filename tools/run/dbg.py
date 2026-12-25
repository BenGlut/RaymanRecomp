import json, socket, sys
def call(cmd, tcp_port=4374, **kw):  # 'port' is a server field (pad port), not the TCP port
    kw['cmd'] = cmd
    import time
    for attempt in range(20):  # the server is pumped by the game loop: retry a refused connect
        try:
            s = socket.create_connection(('127.0.0.1', tcp_port), timeout=30); break
        except ConnectionRefusedError:
            if attempt == 19: raise
            time.sleep(0.25)
    s.sendall((json.dumps(kw) + '\n').encode()); buf = b''
    while not buf.endswith(b'\n'):
        c = s.recv(1 << 20)
        if not c: break
        buf += c
    s.close(); return json.loads(buf)
if __name__ == '__main__':
    kw = {}
    for a in sys.argv[2:]:
        k, v = a.split('=', 1)
        try: v = int(v, 0)
        except ValueError: pass
        kw[k] = v
    print(json.dumps(call(sys.argv[1], **kw)))
