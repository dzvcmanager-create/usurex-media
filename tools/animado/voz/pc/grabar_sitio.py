# -*- coding: utf-8 -*-
"""Graba un sitio REAL en tamaño celular (430x932 a 2x) con el Edge del PC, sin instalar nada (Python del venv + websockets).
Uso: .venv\\Scripts\\python grabar_sitio.py ethovinea
Salida: grab/<sitio>/f0001.jpg ... + grab/<sitio>/meta.json (dónde quedó el botón para el toque del dedo)."""
import asyncio, json, subprocess, sys, time, os, shutil, urllib.request, base64, tempfile
from pathlib import Path
import websockets

SITIOS = {
    # nombre: (url, texto donde se detiene, texto del botón que se toca)
    "ethovinea":   ("https://ethovinea.cl/", "$25.000", "Reservar"),
    "intotherock": ("https://intotherock.cl/", "Las mejores", "VER CARTA"),
    "rockyblues":  ("https://rocky-blues.pages.dev/", "Elige tu Prenda", "WhatsApp"),
}
UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Mobile/15E148 Safari/604.1"
PORT = 9333
BASE = Path(__file__).parent
EDGES = [r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe", r"C:\Program Files\Microsoft\Edge\Application\msedge.exe"]

class CDP:
    def __init__(s, ws): s.ws, s.i, s.pend = ws, 0, {}
    async def loop(s):
        async for m in s.ws:
            d = json.loads(m)
            f = s.pend.pop(d.get("id"), None)
            if f and not f.done(): f.set_result(d)
    async def call(s, method, **p):
        s.i += 1; f = asyncio.get_running_loop().create_future(); s.pend[s.i] = f
        await s.ws.send(json.dumps({"id": s.i, "method": method, "params": p}))
        d = await asyncio.wait_for(f, 60)
        if "error" in d: raise RuntimeError(f"{method}: {d['error']}")
        return d.get("result", {})
    async def js(s, expr):
        r = await s.call("Runtime.evaluate", expression=expr, returnByValue=True, awaitPromise=True)
        return r.get("result", {}).get("value")

def io(x): return 0.5 - 0.5 * __import__("math").cos(__import__("math").pi * max(0, min(1, x)))

async def grabar(nombre):
    url, alto_txt, boton_txt = SITIOS[nombre]
    out = BASE / "grab" / nombre
    if out.exists(): shutil.rmtree(out)
    out.mkdir(parents=True)
    edge = next(p for p in EDGES if os.path.exists(p))
    perfil = tempfile.mkdtemp(prefix="edgegrab_")
    pr = subprocess.Popen([edge, "--headless=new", f"--remote-debugging-port={PORT}", "--remote-allow-origins=*", f"--user-data-dir={perfil}",
                           "--hide-scrollbars", "--disable-gpu", "--window-size=430,932", "about:blank"])
    try:
        for _ in range(60):
            try:
                pags = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT}/json/list", timeout=2)); break
            except Exception: time.sleep(0.5)
        ws_url = next(p["webSocketDebuggerUrl"] for p in pags if p.get("type") == "page")
        async with websockets.connect(ws_url, max_size=None) as ws:
            c = CDP(ws); tarea = asyncio.create_task(c.loop())
            await c.call("Page.enable")
            await c.call("Emulation.setDeviceMetricsOverride", width=430, height=932, deviceScaleFactor=2, mobile=True)
            await c.call("Emulation.setUserAgentOverride", userAgent=UA)
            await c.call("Emulation.setTouchEmulationEnabled", enabled=True, maxTouchPoints=1)
            await c.call("Page.navigate", url=url)
            for _ in range(60):
                await asyncio.sleep(0.5)
                if await c.js("document.readyState") == "complete": break
            await asyncio.sleep(3)
            await c.js("document.documentElement.style.scrollBehavior='auto';document.body.style.scrollBehavior='auto';")
            alto = await c.js("document.documentElement.scrollHeight")
            # recorrido previo: carga imágenes diferidas y animaciones de entrada, y vuelve arriba
            for y in range(0, int(alto), 300):
                await c.js(f"window.scrollTo(0,{y})"); await asyncio.sleep(0.12)
            await c.js("window.scrollTo(0,0)"); await asyncio.sleep(2.5)
            destino = await c.js(f"""(()=>{{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
                while(n=w.nextNode()){{if(n.textContent.includes({json.dumps(alto_txt)})){{const r=n.parentElement.getBoundingClientRect();return r.top+scrollY;}}}}return -1}})()""")
            destino = max(0, (destino if destino and destino > 0 else alto * 0.4) - 330)
            plan = [0.0] * 26 + [destino * io(k / 58) for k in range(1, 59)] + [destino] * 34
            for k, y in enumerate(plan, 1):
                await c.js(f"window.scrollTo(0,{y:.1f})"); await asyncio.sleep(0.03)
                shot = await c.call("Page.captureScreenshot", format="jpeg", quality=88)
                (out / f"f{k:04d}.jpg").write_bytes(base64.b64decode(shot["data"]))
            boton = await c.js(f"""(()=>{{const els=[...document.querySelectorAll('a,button')].filter(e=>e.textContent.includes({json.dumps(boton_txt)}));
                for(const e of els){{const r=e.getBoundingClientRect();if(r.top>0&&r.bottom<innerHeight)return {{x:r.x,y:r.y,w:r.width,h:r.height,t:e.textContent.trim().slice(0,60)}};}}return null}})()""")
            (out / "meta.json").write_text(json.dumps({"url": url, "frames": len(plan), "fps": 30, "destino": destino, "alto": alto, "boton": boton}, ensure_ascii=False), encoding="utf-8")
            print("OK", nombre, len(plan), "cuadros | botón:", boton, flush=True)
            tarea.cancel()
    finally:
        pr.terminate()
        try: pr.wait(5)
        except Exception: pr.kill()
        shutil.rmtree(perfil, ignore_errors=True)

FOTOS = {
    # nombre: [(texto al que se baja o None para arriba, cuánto aire arriba en px css), ...]
    "ethovinea": [(None, 0), ("Cachorro feliz", 140), ("$25.000", 260)],
    "rockyblues": [(None, 0), ("Sitio Seguro SSL", 120), ("Enviar mi dise", 420)],
}
async def fotos(nombre):
    url, _, boton_txt = SITIOS[nombre]
    out = BASE / "grab" / nombre
    if out.exists(): shutil.rmtree(out, ignore_errors=True)
    out.mkdir(parents=True, exist_ok=True)
    edge = next(p for p in EDGES if os.path.exists(p))
    perfil = tempfile.mkdtemp(prefix="edgegrab_")
    pr = subprocess.Popen([edge, "--headless=new", f"--remote-debugging-port={PORT+1}", "--remote-allow-origins=*", f"--user-data-dir={perfil}",
                           "--hide-scrollbars", "--window-size=430,932", "about:blank"])
    meta = {"url": url, "fotos": []}
    try:
        for _ in range(60):
            try:
                pags = json.load(urllib.request.urlopen(f"http://127.0.0.1:{PORT+1}/json/list", timeout=2)); break
            except Exception: time.sleep(0.5)
        ws_url = next(p["webSocketDebuggerUrl"] for p in pags if p.get("type") == "page")
        async with websockets.connect(ws_url, max_size=None) as ws:
            c = CDP(ws); tarea = asyncio.create_task(c.loop())
            await c.call("Page.enable")
            await c.call("Emulation.setDeviceMetricsOverride", width=430, height=932, deviceScaleFactor=2, mobile=True)
            await c.call("Emulation.setUserAgentOverride", userAgent=UA)
            await c.call("Page.navigate", url=url)
            for _ in range(60):
                await asyncio.sleep(0.5)
                if await c.js("document.readyState") == "complete": break
            await asyncio.sleep(3)
            await c.js("document.documentElement.style.scrollBehavior='auto';document.body.style.scrollBehavior='auto';")
            alto = await c.js("document.documentElement.scrollHeight")
            for y in range(0, int(alto), 400):
                await c.js(f"window.scrollTo(0,{y})"); await asyncio.sleep(0.15)
            for k, (txt, aire) in enumerate(FOTOS[nombre], 1):
                y = 0
                if txt:
                    y = await c.js(f"""(()=>{{const w=document.createTreeWalker(document.body,NodeFilter.SHOW_TEXT);let n;
                        while(n=w.nextNode()){{if(n.textContent.includes({json.dumps(txt)})){{const r=n.parentElement.getBoundingClientRect();return r.top+scrollY;}}}}return 0}})()""") or 0
                    y = max(0, y - aire)
                await c.js(f"window.scrollTo(0,{y})"); await asyncio.sleep(2.0)
                shot = await asyncio.wait_for(c.call("Page.captureScreenshot", format="jpeg", quality=92), 90)
                (out / f"foto{k}.jpg").write_bytes(base64.b64decode(shot["data"]))
                boton = await c.js(f"""(()=>{{const els=[...document.querySelectorAll('a,button')].filter(e=>e.textContent.includes({json.dumps(boton_txt)}));
                    for(const e of els){{const r=e.getBoundingClientRect();if(r.top>0&&r.bottom<innerHeight)return {{x:r.x,y:r.y,w:r.width,h:r.height,t:e.textContent.trim().slice(0,60)}};}}return null}})()""")
                meta["fotos"].append({"archivo": f"foto{k}.jpg", "texto": txt, "y": y, "boton": boton})
                print("OK foto", k, txt, "| botón:", boton, flush=True)
            (out / "meta.json").write_text(json.dumps(meta, ensure_ascii=False), encoding="utf-8")
            tarea.cancel()
    finally:
        pr.terminate()
        try: pr.wait(5)
        except Exception: pr.kill()
        shutil.rmtree(perfil, ignore_errors=True)

modo = fotos if "--fotos" in sys.argv else grabar
for n in [a for a in sys.argv[1:] if not a.startswith('--')] or ["ethovinea"]:
    try: asyncio.run(modo(n))
    except Exception as e: print("ERROR", n, repr(e), flush=True)
print("TERMINADO", flush=True)
