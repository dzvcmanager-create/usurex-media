"""Mezcla del Anuncio Ganador: voces (Billy + REX) niveladas + efectos suaves por debajo. Uso: anuncio_sonido.py salida.wav [corto]
La música real de librería se suma después (bus 'mus' vacío por ahora)."""
import numpy as np,sys,json,re,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
corto='corto' in sys.argv;js=open('anuncio_corto_datos.js' if corto else 'anuncio_datos.js').read()
V=json.loads(re.search(r'const V=(.*?),S=',js).group(1));S=json.loads(re.search(r',S=(.*?),EN=',js).group(1))
sr=48000;D=V[-1][1]+.8;N=int(sr*D);r=np.random.default_rng(3);T=lambda d:np.arange(int(sr*d))/sr
voz=np.zeros((N,2));fx=np.zeros((N,2))
def fil(x,lo,hi=None,o=2):return sosfilt(butter(o,[lo,hi] if hi else lo,'band' if hi else 'low',fs=sr,output='sos'),x)
ir=r.normal(size=int(sr*1.1))*np.exp(-np.arange(int(sr*1.1))/sr*5.5);ir=fil(ir,300,7000);ir/=np.abs(ir).sum()**.5*8
sala=lambda x,w=.25:x+w*fftconvolve(x,ir)[:len(x)]          # cola de sala para que no suene seco
def put(B,t,x,g=1,pan=0):
    i=int(t*sr);n=max(0,min(len(x),N-i))
    B[i:i+n,0]+=x[:n]*g*np.sqrt((1-pan)/2)*1.414;B[i:i+n,1]+=x[:n]*g*np.sqrt((1+pan)/2)*1.414
def nivel(f,lufs=-16):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af',f'loudnorm=I={lufs}:TP=-2:LRA=7','-ar','48000','-ac','1','/tmp/_v.wav'],check=True);return sf.read('/tmp/_v.wav')[0]
ARCH={'rx':'voz/anuncio_rex_agita.wav','rm':'voz/anuncio_rex_mira.wav','ci':'voz/anuncio_rex_cierre.wav'}
for a,b,q,k in V:put(voz,a,nivel(ARCH.get(k,f'voz/anuncio_billy_{k}.wav'),-15 if q=='R' else -16))
def golpe(d=.9):t=T(d);return sala(np.sin(2*np.pi*(48*t+3*(1-np.exp(-t*20))))*np.exp(-t*7)*np.minimum(1,t/.003)+fil(r.normal(size=len(t)),2000,8000)*np.exp(-t*40)*.25,.35)
def barrido(d=.55,a=400,b=5000):
    n=int(sr*d);x=r.normal(size=n);o=np.zeros(n);k=10
    for j in range(k):
        c=a*(b/a)**(j/(k-1));w=np.clip(1-abs(np.linspace(0,k-1,n)-j),0,1);o+=fil(x,c*.7,c*1.4)*w
    return sala(o*np.sin(np.pi*np.linspace(0,1,n))**2,.2)
def toque(q=880,d=.22):t=T(d);return sala((np.sin(2*np.pi*q*t)+.3*np.sin(4*np.pi*q*t))*np.exp(-t*22)*np.minimum(1,t/.002),.3)
def sello():t=T(.5);return sala(fil(r.normal(size=len(t)),80,900)*np.exp(-t*18)+np.sin(2*np.pi*70*t)*np.exp(-t*12),.3)
I={x[3]:i for i,x in enumerate(V)};s=lambda k,j=0:S[I[k]][j];v=lambda k:V[I[k]][0]
put(fx,.05,golpe(),.5)
if 'g2' in I:
    put(fx,s('g1',2),sello(),.45)
    for j in range(3):put(fx,s('g2',0)+.35+j*.62,toque(520-j*40),.12,-.2)
    put(fx,s('g2',1),golpe(.7),.35)
if 'rx' in I:put(fx,v('rx')-.4,barrido(.6,300,3500),.18,.4)
for k in ('g4','g5a','g6','g7','g8','ci'):
    if k in I:put(fx,v(k)-.42,barrido(),.14)
if 'rm' in I:
    for j in range(1,6):put(fx,v('rm')+j*1.0-.05,barrido(.4,500,6000),.15,(-1)**j*.3)
if 'g5a' in I:
    for j in (1,2,3):put(fx,s('g5a',j),toque(330,.3),.12,-.4)
if 'g5b' in I:
    for j in range(5):put(fx,s('g5b',j),toque(660+j*60),.12,.4)
if 'g6' in I:
    put(fx,s('g6',1)-.3,golpe(.8),.3)
    for j in range(12):put(fx,s('g6',0)+.1+j*.26,toque(700+j*25,.18),.07,.3)
if 'g6b' in I:put(fx,v('g6b')-.1,golpe(.6),.3)
if 'g7' in I:put(fx,s('g7',1)+.3,golpe(.7),.32)
if 'ci' in I:put(fx,s('ci',1)+.45,golpe(.7),.35);put(fx,s('ci',1)+1.5,golpe(.5),.3)
mix=voz+fx
sf.write(sys.argv[1],mix/max(1,np.abs(mix).max()/.95),sr,subtype='PCM_16');print('ok',round(D,2))
