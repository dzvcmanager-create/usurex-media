#!/usr/bin/env python3
"""Capas de venta 1080x1350 para grupos (problema + incluye + precio + WhatsApp). Foto debajo, montada en Canva.
Uso: python3 tools/foto/venta.py tools/foto/venta.json img/foto/venta/"""
import sys,json,pathlib
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[2];F=R/'tools/afv/fonts';L=R/'img/marca/usurex_logo_rex_lima.png'
css=f"""@font-face{{font-family:A;src:url(file://{F}/anton-latin-400-normal.woff2)}}@font-face{{font-family:U;src:url(file://{F}/unbounded-latin-800-normal.woff2)}}
@font-face{{font-family:I;font-weight:600;src:url(file://{F}/inter-tight-latin-600-normal.woff2)}}@font-face{{font-family:I;font-weight:800;src:url(file://{F}/inter-tight-latin-800-normal.woff2)}}
*{{margin:0;box-sizing:border-box}}html,body{{background:transparent}}body{{width:1080px;height:1350px;color:#F3F0E9;position:relative;overflow:hidden}}
.g{{position:absolute;inset:0;background:linear-gradient(rgba(13,13,12,.96) 0,rgba(13,13,12,.88) 24%,rgba(13,13,12,.35) 33%,rgba(13,13,12,0) 39%,rgba(13,13,12,0) 55%,rgba(13,13,12,.78) 64%,#0d0d0c 71%)}}
.t{{position:absolute;left:64px;right:64px;top:52px}}.r{{display:flex;justify-content:space-between;align-items:center}}
.k{{font:800 30px I;letter-spacing:.07em;color:#C6EA12}}.l{{height:50px}}
.u{{font:800 56px/1.08 U;margin-top:22px}}.a{{font:400 190px/1.12 A;color:#ED0A84;margin-top:6px;text-shadow:0 4px 30px rgba(0,0,0,.6)}}
.b{{position:absolute;left:64px;right:64px;bottom:48px}}
.i{{display:grid;grid-template-columns:1fr;gap:9px}}.i div{{font:600 37px/1.15 I;padding-left:50px;position:relative;text-shadow:0 2px 12px #000}}
.i div:before{{content:"";position:absolute;left:3px;top:6px;width:15px;height:25px;border:solid #C6EA12;border-width:0 7px 7px 0;transform:rotate(42deg)}}
.pl{{font:800 28px I;letter-spacing:.07em;color:#C6EA12;line-height:1.25}}.p{{font:400 104px/1.1 A;white-space:nowrap}}.q{{display:flex;align-items:center;gap:30px;margin-top:12px}}
.v1 .a{{color:#C6EA12}}.v1 .k{{color:#ff4fae}}.v1 .c{{background:#ED0A84;color:#fff}}
.c{{margin-top:12px;background:#C6EA12;color:#0d0d0c;border-radius:20px;height:92px;display:flex;align-items:center;justify-content:center;font:800 41px I}}"""
out=pathlib.Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch()
    for n,s in enumerate(json.load(open(sys.argv[1])),1):
        pg=b.new_page(viewport={'width':1080,'height':1350});f=out/'_.html'
        f.write_text(f"<meta charset=utf-8><style>{css}</style><body class=v{s['v']}><div class=g></div><div class=t><div class=r><div class=k>{s['k']}</div><img class=l src='file://{L}'></div><div class=u>{s['u']}</div><div class=a>{s['a']}</div></div><div class=b><div class=i>{''.join('<div>'+x+'</div>' for x in s['i'])}</div><div class=q><div class=p>{s['p']}</div><div class=pl>{s['pl']}</div></div><div class=c>Escribe {s['w']} al +56 9 3561 3004</div></div>")
        pg.goto(f'file://{f}');pg.wait_for_timeout(400)
        print(n,pg.evaluate("()=>[document.querySelector('.t').getBoundingClientRect().bottom,document.querySelector('.b').getBoundingClientRect().top,Math.max(...[...document.querySelectorAll('.u,.a,.k,.p')].map(e=>e.scrollWidth)),document.querySelector('.r').scrollWidth]"))
        pg.screenshot(path=str(out/f'venta_{n:02d}.png'),omit_background=True);pg.close();f.unlink()
    b.close()
