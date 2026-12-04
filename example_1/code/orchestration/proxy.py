"""Organiser-side filtering proxy on a Unix socket. CONNECT and plain HTTP; blocks hosts by suffix; logs every request.
python3 proxy.py <unix_socket> <blocklist.txt> <log.jsonl>"""
import asyncio, json, sys, time
SOCK, BL, LOG = sys.argv[1:4]
BLOCK = [l.strip().lower() for l in open(BL) if l.strip() and not l.startswith("#")]
def is_ip(h):
    import ipaddress
    try: ipaddress.ip_address(h.strip("[]")); return True
    except ValueError: return False
def blocked(h): h = h.lower().rstrip("."); return is_ip(h) or any(h == b or h.endswith("." + b) for b in BLOCK)   # bare addresses too
def log(**k): open(LOG, "a").write(json.dumps(dict(time=time.strftime("%Y-%m-%dT%H:%M:%S"), **k)) + "\n")
async def pipe(r, w):
    try:
        while (d := await r.read(65536)): w.write(d); await w.drain()
    except Exception: pass
    finally:
        try: w.close()
        except Exception: pass
async def handle(cr, cw):
    try:
        head = await cr.readuntil(b"\r\n\r\n"); line = head.split(b"\r\n")[0].decode(errors="replace"); method, target, _ = line.split(" ", 2)
        if method == "CONNECT": host, port = target.rsplit(":", 1); port = int(port)
        else:
            from urllib.parse import urlsplit; u = urlsplit(target); host, port = u.hostname, u.port or 80
        if blocked(host):
            log(method=method, host=host, allowed=False); cw.write(b"HTTP/1.1 403 Forbidden\r\nContent-Length: 0\r\n\r\n"); await cw.drain(); cw.close(); return
        log(method=method, host=host, allowed=True, url=None if method == "CONNECT" else target[:300])
        ur, uw = await asyncio.open_connection(host, port)
        if method == "CONNECT": cw.write(b"HTTP/1.1 200 Connection Established\r\n\r\n"); await cw.drain()
        else:
            from urllib.parse import urlsplit; u = urlsplit(target); path = (u.path or "/") + (("?" + u.query) if u.query else "")
            uw.write(head.replace(target.encode(), path.encode(), 1)); await uw.drain()
        await asyncio.gather(pipe(cr, uw), pipe(ur, cw))
    except Exception as e:
        try: cw.close()
        except Exception: pass
async def main():
    import os
    if os.path.exists(SOCK): os.remove(SOCK)
    srv = await asyncio.start_unix_server(handle, SOCK); os.chmod(SOCK, 0o600); print("proxy on", SOCK, "blocking", BLOCK, flush=True)
    async with srv: await srv.serve_forever()
asyncio.run(main())
