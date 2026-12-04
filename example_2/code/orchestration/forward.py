"""Runs INSIDE the lab sandbox (no network namespace): 127.0.0.1:3128 -> /run/lab/proxy/proxy.sock (the organiser's proxy)."""
import asyncio
async def pipe(r, w):
    try:
        while (d := await r.read(65536)): w.write(d); await w.drain()
    except Exception: pass
    finally:
        try: w.close()
        except Exception: pass
async def handle(r, w):
    try:
        ur, uw = await asyncio.open_unix_connection("/run/lab/proxy/proxy.sock"); await asyncio.gather(pipe(r, uw), pipe(ur, w))
    except Exception:
        w.close()
async def main():
    srv = await asyncio.start_server(handle, "127.0.0.1", 3128)
    async with srv: await srv.serve_forever()
asyncio.run(main())
