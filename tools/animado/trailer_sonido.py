"""Mezcla del video «Diferenciador de marca»: voces (Billy, REX, emprendedora) + efectos con cola de sala. Uso: marca_sonido.py salida.wav"""
import numpy as np,sys,json,re,soundfile as sf,subprocess
from nivel_voz import nivel as nivel_ok
from scipy.signal import butter,sosfilt,fftconvolve
js=open('trailer_datos.js').read()
V=json.loads(re.search(r'const V=(.*?),S=',js).group(1));S=json.loads(re.search(r',S=(.*?),EN=',js).group(1))
sr=48000;D=V[-1][1]+1.3;N=int(sr*D);r=np.random.default_rng(31);T=lambda d:np.arange(int(sr*d))/sr
voz=np.zeros((N,2));fx=np.zeros((N,2))
def fil(x,lo,hi=None,o=2):return sosfilt(butter(o,[lo,hi] if hi else lo,'band' if hi else 'low',fs=sr,output='sos'),x)
ir=r.normal(size=int(sr*1.1))*np.exp(-np.arange(int(sr*1.1))/sr*5.5);ir=fil(ir,300,7000);ir/=np.abs(ir).sum()**.5*8
sala=lambda x,w=.25:x+w*fftconvolve(x,ir)[:len(x)]
def put(B,t,x,g=1,pan=0):
    i=int(max(0,t)*sr);n=max(0,min(len(x),N-i))
    B[i:i+n,0]+=x[:n]*g*np.sqrt((1-pan)/2)*1.414;B[i:i+n,1]+=x[:n]*g*np.sqrt((1+pan)/2)*1.414
def nivel(f,lufs):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af',f'loudnorm=I={lufs}:TP=-2:LRA=7','-ar','48000','-ac','1','/tmp/_v.wav'],check=True);return sf.read('/tmp/_v.wav')[0]
for a,b,q,k in V:put(voz,a,nivel_ok(f'voz/trailer_{k}.wav',-14+{'ci':2.8}.get(k,0)),1,{'R':.12,'B':-.08,'E':-.12}[q])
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
# tráiler: golpes graves de tráiler, braams, explosión, cascada de transiciones
def braam(d=1.6):tt=np.arange(int(sr*d))/sr;x=sum(np.sign(np.sin(2*np.pi*f*tt))*a for f,a in ((55,1),(55.4,.8),(110,.4)));return sala(fil(x,40,900)*np.exp(-tt*1.6)*np.minimum(1,tt/.05),.4)
put(fx,v('g0')+.1,golpe(1.0),.25)
TI=v('g0')+2.15  # meteorito: silbido que crece, impacto grave, crujido de escombros y vidrio trizado
d=1.7;tt=T(d);ws=fil(r.normal(size=len(tt)),150,1800)*(tt/d)**2.2+fil(r.normal(size=len(tt)),1800,6000)*(tt/d)**3*.5;put(fx,TI-d,sala(ws,.3),.5,.3)
put(fx,TI,golpe(1.8),.9);tt=T(2.5);put(fx,TI,sala(fil(r.normal(size=len(tt)),30,400)*np.exp(-tt*2.2),.5),.7)
for j in range(26):tt=T(.03);put(fx,TI+.05+j*.06*(1+r.random()),fil(r.normal(size=len(tt)),1500,7000)*np.exp(-tt*120),.12*np.exp(-j*.08),r.uniform(-.6,.6))
tt=T(.35);put(fx,TI+.04,fil(r.normal(size=len(tt)),3500,11000)*np.exp(-tt*14),.25)
put(fx,v('g0b'),golpe(.8),.35)
for k in ('g1','g2','g3','g4'):put(fx,v(k)-.15,braam(),.18)
EX=v('g4')+1.45;put(fx,EX,golpe(1.8),.75);tt=T(2.2);put(fx,EX,sala(fil(r.normal(size=len(tt)),40,2500)*np.exp(-tt*2.4),.5),.6)
for j in range(18):tt=T(.03);put(fx,EX+.06+j*.07*(1+r.random()),fil(r.normal(size=len(tt)),1500,7000)*np.exp(-tt*120),.1*np.exp(-j*.1),r.uniform(-.7,.7))
for q in (v('g4')+.15,v('g4')+.62):tt=T(1.3);put(fx,q,sala(fil(r.normal(size=len(tt)),60,5000)*np.exp(-tt*4)*(1+np.sin(tt*90)*.3),.6),.32,r.uniform(-.4,.4))
a1=v('g1')
for q,f0 in ((a1+.35,880),(a1+1.55,1175),(a1+2.6,660)):put(fx,q,toque(f0,.22),.12)
for j in range(8):put(fx,a1+.6+j*.11,clic(),.05)
tt=T(V[I['g2']][1]-v('g2'));put(fx,v('g2'),(np.sin(2*np.pi*60*tt)+.4*np.sin(2*np.pi*120*tt))*.05+fil(r.normal(size=len(tt)),6000,12000)*.02,.5)
for j in range(9):put(fx,v('g3')+.3+j*.28,toque(2600+j*120,.12),.04,r.uniform(-.6,.6))
put(fx,S[I['g5']][1]+.1,golpe(.6),.2)
put(fx,v('g6')+1.0,brillo(.6),.12);put(fx,v('g7'),toque(523,.2),.08)
dd=V[I['g8']][1]-V[I['g8']][0]
for j in range(4):put(fx,v('g8')+j*dd*.68/4,golpe(.4),.22);put(fx,v('g8')+j*dd*.68/4-.2,barrido(.3,800,6000),.08)
put(fx,v('g8')+dd*.68,braam(2.2),.25);put(fx,v('g8')+dd*.68+.35,brillo(.8),.08)
put(fx,v('g9')+.45,clic(),.3);put(fx,v('g9')+.5,toque(1175,.2),.1)
for k in ('g1','g5','g6','g8','g9','ci','g10'):put(fx,v(k)-.38,barrido(),.1)
put(fx,s('ci',1)+.45,golpe(.7),.35);put(fx,s('ci',1)+1.5,golpe(.5),.3)
put(fx,v('g12')+.2,sello(),.5);put(fx,v('g12')+.2,golpe(.4),.2)
mix=voz+fx
sf.write(sys.argv[1],mix/max(1,np.abs(mix).max()/.95),sr,subtype='PCM_16');print('ok',round(D,2))
