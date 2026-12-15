#!/usr/bin/env python3
"""AFV express de 1 pagina (imagen 1080x1500) con el sistema visual USUREX aprobado (14-12-2026).

Uso:  python3 tools/afv/afv.py tools/afv/2026-12-15.json img/afv/2026-12-15/
El JSON es una lista de negocios:
  {"slug","nombre","meta","gancho","fugas":[{"t","d","fix","tipo"?}],"oferta":{"titulo","detalle"},"fuente"}
Solo hallazgos VISIBLES y verificables (con fuente). Nada inventado.
"""
import html, json, sys, os, pathlib
from playwright.sync_api import sync_playwright
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent
FONTS = ROOT / "fonts"
LOGO = ROOT.parent.parent / "img" / "marca" / "usurex_logo_rex_lima.png"
W, H = 1080, 2400  # alto real se ajusta al contenido (min 1350)

def ff(name, file, weight=400, style="normal"):
    return f"@font-face{{font-family:{name};font-weight:{weight};font-style:{style};src:url(file://{FONTS/file})}}"

CSS = "".join([
    ff("Anton", "anton-latin-400-normal.woff2"),
    ff("Unb", "unbounded-latin-800-normal.woff2", 800),
    ff("Unb", "unbounded-latin-700-normal.woff2", 700),
    ff("IT", "inter-tight-latin-400-normal.woff2", 400),
    ff("IT", "inter-tight-latin-600-normal.woff2", 600),
    ff("IT", "inter-tight-latin-700-normal.woff2", 700),
    ff("IT", "inter-tight-latin-800-normal.woff2", 800),
    ff("IS", "instrument-serif-latin-400-italic.woff2", 400, "italic"),
]) + """
*{margin:0;padding:0;box-sizing:border-box}
html{background:#0d0d0c}
body{width:1080px;background:#0d0d0c;color:#F3F0E9;font-family:IT;overflow:hidden;position:relative}
.bg{position:absolute;inset:0;min-height:100%;background:
  radial-gradient(900px 600px at 95% -5%, rgba(237,10,132,.20), transparent 60%),
  radial-gradient(700px 500px at -10% 105%, rgba(198,234,18,.10), transparent 60%);}
.grain{position:absolute;inset:0;opacity:.10;background-image:url("data:image/svg+xml;utf8,<svg xmlns='http://www.w3.org/2000/svg' width='200' height='200'><filter id='n'><feTurbulence type='fractalNoise' baseFrequency='.9' numOctaves='2'/></filter><rect width='200' height='200' filter='url(%23n)'/></svg>")}
.wrap{position:relative;padding:70px 72px 0 72px;display:flex;flex-direction:column}
.top{display:flex;justify-content:space-between;align-items:center}
.kick{font:700 27px IT;letter-spacing:.16em;color:#C6EA12;text-transform:uppercase}
.logo{height:52px}
.name{font:800 62px/1.04 Unb;text-transform:uppercase;letter-spacing:-.01em;margin-top:34px}
.meta{font:600 30px IT;color:#bdb8ad;margin-top:14px}
.hook{font:italic 400 44px/1.15 IS;color:#F3F0E9;margin-top:28px}
.hook b{font-style:italic;color:#ED0A84;font-weight:400}
.fugas{margin-top:30px;display:flex;flex-direction:column;gap:24px}
.f{display:flex;gap:26px;padding-top:22px;border-top:1px solid rgba(243,240,233,.14)}
.n{font:400 92px/0.86 Anton;color:#ED0A84;min-width:96px}
.f.opo .n{color:#C6EA12}
.ft{font:800 35px/1.15 IT;color:#F3F0E9}
.fd{font:400 30px/1.32 IT;color:#e2ded5;margin-top:8px}
.fx{font:700 29px/1.3 IT;color:#C6EA12;margin-top:10px}
.fx:before{content:"→ "}
.offer{margin-top:36px;margin-bottom:26px;border:2px solid #C6EA12;border-radius:22px;padding:28px 32px;background:rgba(198,234,18,.05)}
.ol{font:700 24px IT;letter-spacing:.16em;color:#C6EA12;text-transform:uppercase}
.ot{font:700 38px/1.15 Unb;text-transform:uppercase;margin-top:10px}
.op{font:400 66px/1 Anton;color:#C6EA12;margin-top:10px;letter-spacing:.01em;text-transform:uppercase}
.od{font:400 29px/1.32 IT;color:#e2ded5;margin-top:10px}
.cta{font:700 31px IT;margin-top:16px}
.cta span{color:#C6EA12}
.src{font:400 24px/1.3 IT;color:#8f8a80;margin-bottom:46px}
"""

def page(b):
    e = html.escape
    fug = []
    for i, f in enumerate(b["fugas"], 1):
        op = f.get("tipo") == "oportunidad"
        fug.append(f"""<div class="f{' opo' if op else ''}"><div class="n">{i:02d}</div><div>
<div class="ft">{e(f['t'])}</div><div class="fd">{e(f['d'])}</div><div class="fx">{e(f['fix'])}</div></div></div>""")
    hook = e(b["gancho"]).replace("[[", "<b>").replace("]]", "</b>")
    return f"""<html><head><meta charset="utf-8"><style>{CSS}</style></head><body>
<div class="bg"></div><div class="grain"></div>
<div class="wrap">
 <div class="top"><div class="kick">Análisis de fugas · gratis</div><img class="logo" src="file://{LOGO}"></div>
 <div class="name">{e(b['nombre'])}</div>
 <div class="meta">{e(b['meta'])}</div>
 <div class="hook">{hook}</div>
 <div class="fugas">{''.join(fug)}</div>
 <div class="offer"><div class="ol">Lo dejamos resuelto con</div>
  <div class="ot">{e(b['oferta']['titulo'])}</div><div class="op">{e(b['oferta']['precio'])}</div>
  <div class="od">{e(b['oferta']['detalle'])}</div>
  <div class="cta">Responde este mensaje o escríbeme: <span>+56 9 3561 3004</span></div></div>
 <div class="src">{e(b['fuente'])} · USUREX, unidad de intervención comercial digital.</div>
</div></body></html>"""

def main(spec, outdir):
    data = json.load(open(spec, encoding="utf-8"))
    os.makedirs(outdir, exist_ok=True)
    with sync_playwright() as p:
        br = p.chromium.launch()
        for b in data:
            pg = br.new_page(viewport={"width": W, "height": H}, device_scale_factor=2)
            hp = pathlib.Path(outdir) / f"{b['slug']}.html"
            hp.write_text(page(b), encoding="utf-8")
            pg.goto(f"file://{hp.resolve()}"); pg.wait_for_timeout(700)
            # control de desborde: el bloque de oferta no puede chocar con las fugas
            hh = pg.evaluate("()=>Math.ceil(document.querySelector('.src').getBoundingClientRect().bottom)+46")
            hh = max(1350, hh)
            png = pathlib.Path(outdir) / f"{b['slug']}.png"
            pg.screenshot(path=str(png), clip={"x":0,"y":0,"width":W,"height":hh}); pg.close()
            im = Image.open(png).convert("RGB").resize((W, hh), Image.LANCZOS)
            jpg = pathlib.Path(outdir) / f"{b['slug']}.jpg"
            im.save(jpg, quality=92); png.unlink(); hp.unlink()
            print(b["slug"], f"{W}x{hh}")
        br.close()

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
