"""Mezcla del creativo corto 2 «¿Y si mañana te hackean la cuenta?»: voces (Billy + REX) niveladas + efectos suaves con cola de sala. Uso: corto2_sonido.py salida.wav"""
import numpy as np,sys,json,re,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,fftconvolve
js=open('corto2_datos.js').read()
V=json.loads(re.search(r'const V=(.*?),S=',js).group(1));S=json.loads(re.search(r',S=(.*?),EN=',js).group(1))
sr=48000;D=V[-1][1]+.8;N=int(sr*D);r=np.random.default_rng(5);T=lambda d:np.arange(int(sr*d))/sr
voz=np.zeros((N,2));fx=np.zeros((N,2))
def fil(x,lo,hi=None,o=2):return sosfilt(butter(o,[lo,hi] if hi else lo,'band' if hi else 'low',fs=sr,output='sos'),x)
ir=r.normal(size=int(sr*1.1))*np.exp(-np.arange(int(sr*1.1))/sr*5.5);ir=fil(ir,300,7000);ir/=np.abs(ir).sum()**.5*8
sala=lambda x,w=.25:x+w*fftconvolve(x,ir)[:len(x)]
def put(B,t,x,g=1,pan=0):
    i=int(max(0,t)*sr);n=max(0,min(len(x),N-i))
    B[i:i+n,0]+=x[:n]*g*np.sqrt((1-pan)/2)*1.414;B[i:i+n,1]+=x[:n]*g*np.sqrt((1+pan)/2)*1.414
def nivel(f,lufs=-16):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af',f'loudnorm=I={lufs}:TP=-2:LRA=7','-ar','48000','-ac','1','/tmp/_v.wav'],check=True);return sf.read('/tmp/_v.wav')[0]
ARCH={'d1':'voz/corto2_billy_d1.wav','d2':'voz/corto2_billy_d2.wav','d3':'voz/corto2_billy_d3.wav','d4':'voz/corto2_billy_d4.wav','c5':'voz/corto1_billy_c5.wav','g8':'voz/anuncio_billy_g8.wav','ci':'voz/anuncio_rex_cierre.wav'}
for a,b,q,k in V:put(voz,a,nivel(ARCH[k],-15 if q=='R' else -16))
def golpe(d=.9):t=T(d);return sala(np.sin(2*np.pi*(48*t+3*(1-np.exp(-t*20))))*np.exp(-t*7)*np.minimum(1,t/.003)+fil(r.normal(size=len(t)),2000,8000)*np.exp(-t*40)*.25,.35)
def barrido(d=.55,a=400,b=5000):
    n=int(sr*d);x=r.normal(size=n);o=np.zeros(n);k=10
    for j in range(k):
        c=a*(b/a)**(j/(k-1));w=np.clip(1-abs(np.linspace(0,k-1,n)-j),0,1);o+=fil(x,c*.7,c*1.4)*w
    return sala(o*np.sin(np.pi*np.linspace(0,1,n))**2,.2)
def toque(q=880,d=.22):t=T(d);return sala((np.sin(2*np.pi*q*t)+.3*np.sin(4*np.pi*q*t))*np.exp(-t*22)*np.minimum(1,t/.002),.3)
def clic():t=T(.06);return sala(fil(r.normal(size=len(t)),1500,6000)*np.exp(-t*120)+.5*np.sin(2*np.pi*1800*t)*np.exp(-t*90),.15)
def sello():t=T(.5);return sala(fil(r.normal(size=len(t)),80,900)*np.exp(-t*18)+np.sin(2*np.pi*70*t)*np.exp(-t*12),.3)
def aviso():x=np.zeros(int(sr*.5));y=toque(988,.25);x[:len(y)]+=y;y=toque(1319,.3);i=int(sr*.11);x[i:i+len(y)]+=y[:len(x)-i];return x
I={x[3]:i for i,x in enumerate(V)};s=lambda k,j=0:S[I[k]][j];v=lambda k:V[I[k]][0]
def glitch(d=.4):
    n=int(sr*d);x=np.zeros(n);i=0
    while i<n:
        L=int(sr*r.uniform(.012,.05));q=r.uniform(300,2400);t=np.arange(min(L,n-i))/sr
        x[i:i+len(t)]=np.sign(np.sin(2*np.pi*q*t))*r.uniform(.3,1)*(r.random()>.25);i+=L
    return sala(fil(x,200,7000)*np.minimum(1,np.linspace(4,0,n)),.15)
def error():x=np.zeros(int(sr*.7));y=toque(660,.3);x[:len(y)]+=y;y=toque(440,.4);i=int(sr*.2);x[i:i+len(y)]+=y[:len(x)-i];return x
a=v('d1');put(fx,.02,golpe(),.5)
for i in range(4):
    st=-.45+i*.22
    if st>=0:put(fx,st,toque(1046,.16),.09,.35)
put(fx,a+.8,glitch(),.22,.2);put(fx,a+1.1,error(),.16);put(fx,a+1.1,golpe(.6),.35)
s0,s1,s3=s('d2',0),s('d2',1),s('d2',2)
for m in (s0+.3,s1+.1,s1+.75):put(fx,m,barrido(.55,4000,300),.08,.25);put(fx,m+.55,golpe(.5),.22);put(fx,m+.55,toque(196,.4),.1)
put(fx,s3,golpe(.7),.3)
for k in ('d3','d4','c5','g8','ci'):put(fx,v(k)-.42,barrido(),.13)
a3,b3,c3=s('d3',0),s('d3',1),s('d3',2)
put(fx,a3+.2,barrido(.5,600,4000),.07,-.2);put(fx,b3,barrido(.35,500,6000),.11,.3);put(fx,c3-.15,barrido(.35,500,6000),.11,-.3)
put(fx,c3+.3,clic(),.3);put(fx,c3+.7,aviso(),.17)
a4,b4=s('d4',0),s('d4',1)
for j,m in enumerate((a4+.3,b4+.1,b4+.6)):put(fx,m,toque(660+j*110,.3),.13,.25)
put(fx,b4-.05,golpe(.7),.3)
put(fx,v('c5')-.25,golpe(.7),.3);put(fx,v('c5'),toque(988,.2),.1);put(fx,v('c5')+.35,toque(1175,.2),.1)
put(fx,v('g8')+.5,toque(784,.25),.12)
put(fx,s('ci',1)+.45,golpe(.7),.35);put(fx,s('ci',1)+1.5,golpe(.5),.3)
mix=voz+fx
sf.write(sys.argv[1],mix/max(1,np.abs(mix).max()/.95),sr,subtype='PCM_16');print('ok',round(D,2))
