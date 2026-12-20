"""Mezcla del video «Diferenciador de marca»: voces (Billy, REX, emprendedora) + efectos con cola de sala. Uso: marca_sonido.py salida.wav"""
import numpy as np,sys,json,re,soundfile as sf,subprocess
from nivel_voz import nivel as nivel_ok
from scipy.signal import butter,sosfilt,fftconvolve
js=open('duo_datos.js').read()
V=json.loads(re.search(r'const V=(.*?),S=',js).group(1));S=json.loads(re.search(r',S=(.*?),EN=',js).group(1))
sr=48000;D=V[-1][1]+.8;N=int(sr*D);r=np.random.default_rng(31);T=lambda d:np.arange(int(sr*d))/sr
voz=np.zeros((N,2));fx=np.zeros((N,2))
def fil(x,lo,hi=None,o=2):return sosfilt(butter(o,[lo,hi] if hi else lo,'band' if hi else 'low',fs=sr,output='sos'),x)
ir=r.normal(size=int(sr*1.1))*np.exp(-np.arange(int(sr*1.1))/sr*5.5);ir=fil(ir,300,7000);ir/=np.abs(ir).sum()**.5*8
sala=lambda x,w=.25:x+w*fftconvolve(x,ir)[:len(x)]
def put(B,t,x,g=1,pan=0):
    i=int(max(0,t)*sr);n=max(0,min(len(x),N-i))
    B[i:i+n,0]+=x[:n]*g*np.sqrt((1-pan)/2)*1.414;B[i:i+n,1]+=x[:n]*g*np.sqrt((1+pan)/2)*1.414
def nivel(f,lufs):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af',f'loudnorm=I={lufs}:TP=-2:LRA=7','-ar','48000','-ac','1','/tmp/_v.wav'],check=True);return sf.read('/tmp/_v.wav')[0]
for a,b,q,k in V:put(voz,a,nivel_ok(f'voz/duo_{k}.wav',-14+{'ci':2.8}.get(k,0)),1,{'R':.12,'B':-.08,'E':-.12}[q])
I={x[3]:i for i,x in enumerate(V)};s=lambda k,j=0:S[I[k]][j];v=lambda k:V[I[k]][0]
def golpe(d=.9):t=T(d);return sala(np.sin(2*np.pi*(48*t+3*(1-np.exp(-t*20))))*np.exp(-t*7)*np.minimum(1,t/.003)+fil(r.normal(size=len(t)),2000,8000)*np.exp(-t*40)*.25,.35)
def barrido(d=.55,a=400,b=5000):
    n=int(sr*d);x=r.normal(size=n);o=np.zeros(n);k=10
    for j in range(k):
        c=a*(b/a)**(j/(k-1));w=np.clip(1-abs(np.linspace(0,k-1,n)-j),0,1);o+=fil(x,c*.7,c*1.4)*w
    return sala(o*np.sin(np.pi*np.linspace(0,1,n))**2,.2)
def toque(q=880,d=.22):t=T(d);return sala((np.sin(2*np.pi*q*t)+.3*np.sin(4*np.pi*q*t))*np.exp(-t*22)*np.minimum(1,t/.002),.3)
def clic():t=T(.05);return fil(r.normal(size=len(t)),1500,6000)*np.exp(-t*140)
def sello():t=T(.5);return sala(fil(r.normal(size=len(t)),80,900)*np.exp(-t*18)+np.sin(2*np.pi*70*t)*np.exp(-t*12),.3)
def error():x=np.zeros(int(sr*.7));y=toque(660,.3);x[:len(y)]+=y;y=toque(440,.4);i=int(sr*.2);x[i:i+len(y)]+=y[:len(x)-i];return x
def aviso():x=np.zeros(int(sr*.5));y=toque(988,.25);x[:len(y)]+=y;y=toque(1319,.3);i=int(sr*.11);x[i:i+len(y)]+=y[:len(x)-i];return x
def brillo(d=1.0):
    n=int(sr*d);x=np.zeros(n)
    for j in range(14):
        i=int(j/14*n*.8);y=toque(1500+j*90,.25);x[i:i+len(y)]+=y[:n-i]*(1-j/20)
    return x
def caida(d=1.2):t=T(d);return sala(np.sin(2*np.pi*(900*t-350*t*t))*np.exp(-t*2.5)*.6,.3)
# brillito galán, golpe cuando entra REX, papeles, fuego, globo que revienta, meteorito, CTA
put(fx,v('g1')+.5,brillo(.6),.12);put(fx,v('g2')-.05,golpe(.7),.3);put(fx,v('g2'),barrido(.6,300,5000),.12)
for j in range(9):put(fx,S[I['g4']][0]+j*.12,barrido(.2,1500,7000),.05,(-1)**j*.4)
put(fx,S[I['g6']][0],barrido(1.0,200,3000),.12);put(fx,vv:=v('g5'),toque(1046,.3),.1)
e8=V[I['g8']][1];put(fx,e8+.05,golpe(.5),.3);put(fx,e8+.05,fil(r.normal(size=int(sr*.3)),1000,8000)*np.exp(-np.arange(int(sr*.3))/sr*25),.4);put(fx,e8+.1,sello(),.45)
g10=S[I['g10']];e10=V[I['g10']][1];put(fx,g10[0],barrido(e10-g10[0]+.2,3000,300),.12);put(fx,e10+.25,golpe(1.2),.5);put(fx,e10+.25,fil(r.normal(size=int(sr*1.2)),60,2000)*np.exp(-np.arange(int(sr*1.2))/sr*4),.5)
g11=S[I['g11']];put(fx,g11[0]+.3,clic(),.3);put(fx,g11[0]+.35,toque(1175,.2),.1)
for k in ('g3','g5','g7','g9','g11','ci'):put(fx,v(k)-.38,barrido(),.12)
put(fx,s('ci',1)+.45,golpe(.7),.35);put(fx,s('ci',1)+1.5,golpe(.5),.3)
mix=voz+fx
sf.write(sys.argv[1],mix/max(1,np.abs(mix).max()/.95),sr,subtype='PCM_16');print('ok',round(D,2))
