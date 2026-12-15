#!/usr/bin/env python3
"""Capas transparentes (texto + degradado + logo) para el sistema foto realista aprobado 14-12-2026.
Uso: python3 tools/foto/capas.py tools/foto/AAAA-MM-DD.json img/foto/AAAA-MM-DD/
Se montan en Canva sobre la foto: IG 1080x1350 (foto a sangre), TikTok 1080x1920 (foto 1080x1350 desde y=570)."""
import sys,json,html,pathlib
from playwright.sync_api import sync_playwright
R=pathlib.Path(__file__).resolve().parents[2];F=R/'tools/afv/fonts';L=R/'img/marca/usurex_logo_rex_lima.png'
css=f"""@font-face{{font-family:A;src:url(file://{F}/anton-latin-400-normal.woff2)}}
@font-face{{font-family:U;src:url(file://{F}/unbounded-latin-800-normal.woff2)}}
@font-face{{font-family:I;font-weight:400;src:url(file://{F}/inter-tight-latin-400-normal.woff2)}}
@font-face{{font-family:I;font-weight:700;src:url(file://{F}/inter-tight-latin-700-normal.woff2)}}
*{{margin:0;box-sizing:border-box}}html,body{{background:transparent}}
body{{width:1080px;color:#F3F0E9;position:relative;overflow:hidden}}
.g{{position:absolute;inset:0}}.w{{position:absolute;left:80px;width:860px}}
.k{{font:700 30px I;letter-spacing:.14em;color:#C6EA12}}
.u{{font:800 60px/1.08 U;margin-top:18px}}
.a{{font:400 210px/1.02 A;color:#ED0A84;margin-top:6px}}
.s{{font:400 42px/1.28 I;margin-top:14px;text-shadow:0 2px 14px #000}}.s b{{font-weight:700;color:#C6EA12}}
.l{{height:58px;margin-top:26px;display:block}}"""
out=pathlib.Path(sys.argv[2]).resolve();out.mkdir(parents=True,exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch()
    for i,s in enumerate(json.load(open(sys.argv[1])),1):
        for k,H,top,g in (('ig',1350,70,'rgba(13,13,12,.93) 0,rgba(13,13,12,.86) 38%,rgba(13,13,12,.45) 54%,rgba(13,13,12,0) 68%'),('tt',1920,230,'#0d0d0c 0,#0d0d0c 30%,rgba(13,13,12,.88) 42%,rgba(13,13,12,.4) 54%,rgba(13,13,12,0) 64%')):
            pg=b.new_page(viewport={'width':1080,'height':H})
            sub=html.escape(s['s']).replace('[[','<b>').replace(']]','</b>')
            f=out/'_.html';f.write_text(f"<meta charset=utf-8><style>{css}body{{height:{H}px}}</style><div class=g style='background:linear-gradient({g})'></div><div class=w style='top:{top}px'><div class=k>{s['k']}</div><div class=u>{s['u']}</div><div class=a>{s['a']}</div><div class=s>{sub}</div><img class=l src='file://{L}'></div>")
            pg.goto(f'file://{f}');pg.wait_for_timeout(400)
            print(i,k,pg.evaluate("()=>[Math.max(...[...document.querySelectorAll('.u,.a')].map(e=>e.scrollWidth)),document.querySelector('.l').getBoundingClientRect().bottom]"))
            pg.screenshot(path=str(out/f'capa_{k}_{i:02d}.png'),omit_background=True);pg.close();f.unlink()
    b.close()
