"""Renders pictures of an episode with plain Google Chrome. Nothing to install: Python, Chrome, that's all.
render(episode, items, out, size=(1080,1920), workers=None) - items are dicts: {"id": "000012.jpg", "t": 0.4, "fast": 1} or {"id": "hero.jpg", "cover": "hero"}"""
import http.server, json, os, platform, shutil, subprocess, sys, tempfile, threading, time, urllib.parse
from pathlib import Path
TPL = Path(__file__).resolve().parent.parent
MAC = platform.system() == 'Darwin'


def chrome():
    for c in ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium',
              shutil.which('google-chrome'), shutil.which('google-chrome-stable'), shutil.which('chromium'), shutil.which('chrome')]:
        if c and os.path.exists(c): return c
    sys.exit('Google Chrome was not found')


def render(episode, items, out, size=(1080, 1920), workers=None, quiet=False):
    ep, out = Path(episode).resolve(), Path(out).resolve(); out.mkdir(parents=True, exist_ok=True)
    # a Mac: one browser on the graphics chip (RENDER RULES: never in parallel). Cloud: one per processor core
    workers = 1 if MAC else min(workers or os.cpu_count() or 4, max(1, len(items)))
    todo, busy, meta, errs, lock, dead = list(items)[::-1], {}, {}, [], threading.Lock(), []
    left = {i['id'] for i in items}

    class H(http.server.BaseHTTPRequestHandler):
        protocol_version = 'HTTP/1.1'
        def log_message(self, *a): pass
        def send(self, b=b'', typ='text/plain', code=200):
            self.send_response(code); self.send_header('Content-Type', typ); self.send_header('Content-Length', str(len(b))); self.send_header('Cache-Control', 'no-store'); self.end_headers(); self.wfile.write(b)
        def do_GET(self):
            u = urllib.parse.urlparse(self.path); p = urllib.parse.unquote(u.path)
            if p == '/': return self.send((TPL / 'engine/page.html').read_bytes(), 'text/html')
            if p == '/next':
                k = urllib.parse.parse_qs(u.query).get('k', ['0'])[0]
                with lock:
                    it = todo.pop() if todo else {'stop': 1}
                    if 'id' in it: busy[it['id']] = (time.time(), it, k)
                return self.send(json.dumps(it).encode(), 'application/json')
            root, rel = (TPL, p[3:]) if p.startswith('/t/') else (ep, p[1:]); f = (root / rel).resolve()
            if root not in f.parents or not f.is_file(): return self.send(b'not found', code=404)
            self.send(f.read_bytes(), {'.js': 'text/javascript', '.json': 'application/json', '.jpg': 'image/jpeg', '.png': 'image/png', '.otf': 'font/otf', '.html': 'text/html'}.get(f.suffix, 'application/octet-stream'))
        def do_POST(self):
            b = self.rfile.read(int(self.headers.get('Content-Length', 0))); u = urllib.parse.urlparse(self.path); a, _, n = u.path[1:].partition('/')
            if a == 'log':
                m = b.decode('utf8', 'replace')[:900].replace(f'http://127.0.0.1:{srv.server_port}', '')
                if m not in errs: errs.append(m); print(m, flush=True)
            elif a == 'dead': dead.append(1)
            elif a in ('save', 'fail'):
                n = os.path.basename(urllib.parse.unquote(n))
                if a == 'save' and len(b) > 500:
                    (out / (n + '.part')).write_bytes(b); os.replace(out / (n + '.part'), out / n)
                    q = urllib.parse.parse_qs(u.query).get('meta')
                    if q: meta[n] = json.loads(q[0])
                with lock: busy.pop(n, None); left.discard(n)
            self.send()

    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), H); srv.daemon_threads = True; srv.handle_error = lambda *a: None; threading.Thread(target=srv.serve_forever, daemon=True).start()
    tmp, procs = [], {}

    def launch(k):
        d = tempfile.mkdtemp(prefix='fast3d_'); tmp.append(d)
        fl = ['--headless=new', f'--user-data-dir={d}', '--no-first-run', '--no-default-browser-check', '--no-proxy-server', '--mute-audio', '--hide-scrollbars', '--disable-extensions', '--disable-background-timer-throttling', '--disable-renderer-backgrounding', '--disable-backgrounding-occluded-windows']
        fl += ['--use-angle=metal'] if MAC else ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--disable-dev-shm-usage']
        procs[k] = subprocess.Popen([chrome(), *fl, f'http://127.0.0.1:{srv.server_port}/?k={k}&w={size[0]}&h={size[1]}'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    t0 = last = time.time(); n = len(left)
    try:
        for k in range(workers): launch(k)
        while left:
            time.sleep(.15); now = time.time()
            if dead: raise SystemExit('the episode did not load, see ERR above')
            if not quiet and now - last > 20: last = now; d = n - len(left); print(f'  {d}/{n} pictures, {now - t0:.0f} s, about {(now - t0) / max(1, d) * len(left):.0f} s left', flush=True)
            for i, (ts, it, k) in list(busy.items()):
                if now - ts > 120 or procs[int(k)].poll() is not None:      # a browser got stuck or closed: give its picture to a fresh one
                    with lock: busy.pop(i, None); todo.append(it)
                    procs[int(k)].kill(); launch(int(k))
    finally:
        for p in procs.values(): p.terminate()
        for p in procs.values():
            try: p.wait(5)
            except Exception: p.kill()
        srv.shutdown()
        for d in tmp: shutil.rmtree(d, ignore_errors=True)
    if not quiet: print(f'{n} pictures in {time.time() - t0:.0f} s' + (f', {len(errs)} error(s)' if errs else ''), flush=True)
    return meta
