"""Mezcla del video «Diferenciador de marca»: voces (Billy, REX, emprendedora) + efectos con cola de sala. Uso: marca_sonido.py salida.wav"""
import numpy as np,sys,json,re,soundfile as sf,subprocess
from nivel_voz import nivel as nivel_ok
from scipy.signal import butter,sosfilt,fftconvolve
js=open('marca_datos.js').read()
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
for a,b,q,k in V:put(voz,a,nivel_ok(f'voz/marca_{k}.wav',-14+{'ci':2.8,'e2':-1.5}.get(k,0)),1,{'R':.12,'B':-.08,'E':-.12}[q])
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
# 1 gancho: bullicio de feria suave + golpe en «competencia»
murmullo=fil(r.normal(size=int(sr*3.8)),250,1800)*.25*np.sin(np.pi*np.linspace(0,1,int(sr*3.8)));put(fx,0,murmullo,.35)
put(fx,s('e1',1)+.2,golpe(.7),.3)
# 2 REX
put(fx,s('r1',0)+.3,toque(523,.2),.08);put(fx,s('r1',1),aviso(),.1)
for k in ('r1','b1','b2','b3','b4','e2','b5','ci'):put(fx,v(k)-.38,barrido(),.12)
put(fx,S[I['b1']][1] if len(S[I['b1']])>1 else v('b1')+2,golpe(.6),.25)
# pregunta 1
b2=S[I['b2']];put(fx,b2[1],barrido(.35,500,6000),.1,-.3);put(fx,b2[1]+.45,error(),.12);put(fx,b2[2] if len(b2)>2 else b2[1]+2.3,barrido(.35,500,6000),.1,.3);put(fx,(b2[2] if len(b2)>2 else b2[1]+2.3)+.3,toque(1175,.3),.14)
# pregunta 2 y 3
put(fx,v('b3')+2.0,clic(),.3);put(fx,v('b3')+2.0,toque(988,.2),.1)
for j,m in enumerate((1.6,2.4,3.0)):put(fx,v('b4')+m,toque(784+j*110,.22),.11)
# REX: precio que cae + sello
rr=S[I['r3']];put(fx,rr[1]+.2,caida(),.12);put(fx,rr[2],sello(),.5);put(fx,rr[2]+.05,golpe(.6),.28)
# ella entiende: brillo
put(fx,s('e2',1),brillo(),.13)
# CTA
b5=S[I['b5']];put(fx,b5[0]+1.7,aviso(),.17);c=b5[1] if len(b5)>1 else b5[0]+3;put(fx,c+.55,clic(),.3);put(fx,c+.6,toque(1175,.2),.1)
put(fx,s('ci',1)+.45,golpe(.7),.35);put(fx,s('ci',1)+1.5,golpe(.5),.3)
mix=voz+fx
sf.write(sys.argv[1],mix/max(1,np.abs(mix).max()/.95),sr,subtype='PCM_16');print('ok',round(D,2))
