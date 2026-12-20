"""Nivel de voz parejo: mide la sonoridad integrada (EBU R128) de cada archivo, le aplica una ganancia fija hasta el objetivo y un limitador de picos (así una voz con picos altos, como el cierre real, no queda más baja)."""
import subprocess,re,soundfile as sf
def lufs(f):
    # apad: R128 necesita bloques de 400 ms; sin relleno, una palabra corta («No.») mide -70 y queda muda
    o=subprocess.run(['ffmpeg','-hide_banner','-i',f,'-af','apad=pad_dur=1,ebur128','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1])
def nivel(f,obj=-14):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-ar','48000','-ac','1','/tmp/_n.wav'],check=True)
    for _ in range(2):   # dos vueltas: el limitador baja un poco la sonoridad
        g=obj-lufs('/tmp/_n.wav')
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/_n.wav','-af',f'volume={g}dB,alimiter=limit=0.89:attack=2:release=50:level=false','-ar','48000','/tmp/_n2.wav'],check=True)
        subprocess.run(['cp','/tmp/_n2.wav','/tmp/_n.wav'])
    return sf.read('/tmp/_n.wav')[0]
