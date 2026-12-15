#!/usr/bin/env python3
"""Uso: render.py pagina.html salida.mp4 dur | render.py pagina.html --foto t1,t2 carpeta"""
import sys,subprocess,pathlib
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=__import__('os').environ.get('CHROME') or None);g=b.new_page(viewport={'width':1080,'height':1920});g.goto('file://'+str(pathlib.Path(sys.argv[1]).resolve()));g.wait_for_load_state('load')
    g.evaluate("()=>Promise.all(['A','U'].map(f=>document.fonts.load('60px '+f)).concat(['600','800'].map(w=>document.fonts.load(w+' 40px I'))))")
    if sys.argv[2]=='--foto':
        for t in sys.argv[3].split(','): g.evaluate(f'draw({t})');g.screenshot(path=f'{sys.argv[4]}/f{t}.jpg',type='jpeg',quality=85)
    else:
        o=sys.argv[2];tmp=o[:-4]+'.part.mp4'
        f=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','image2pipe','-framerate','30','-c:v','mjpeg','-i','-','-c:v','libx264','-crf','18','-preset','veryfast','-pix_fmt','yuv420p',tmp],stdin=subprocess.PIPE)
        for i in range(int(float(sys.argv[3])*30)): g.evaluate(f'draw({i/30})');f.stdin.write(g.screenshot(type='jpeg',quality=92))
        f.stdin.close();assert f.wait()==0;pathlib.Path(tmp).rename(o)
    b.close()
