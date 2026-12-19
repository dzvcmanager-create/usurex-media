"""Mezcla del video sábado «Tú carreteando»: voz de REX (diablo) + efectos con cola de sala. Uso: v24_sonido.py salida.wav"""
import numpy as np,sys,json,re,soundfile as sf,subprocess
from nivel_voz import nivel as nivel_ok
from scipy.signal import butter,sosfilt,fftconvolve
js=open('sab_datos.js').read()
V=json.loads(re.search(r'const V=(.*?),S=',js).group(1));S=json.loads(re.search(r',S=(.*?),EN=',js).group(1))
sr=48000;D=V[-1][1]+.8;N=int(sr*D);r=np.random.default_rng(24);T=lambda d:np.arange(int(sr*d))/sr
voz=np.zeros((N,2));fx=np.zeros((N,2))
def fil(x,lo,hi=None,o=2):return sosfilt(butter(o,[lo,hi] if hi else lo,'band' if hi else 'low',fs=sr,output='sos'),x)
ir=r.normal(size=int(sr*1.1))*np.exp(-np.arange(int(sr*1.1))/sr*5.5);ir=fil(ir,300,7000);ir/=np.abs(ir).sum()**.5*8
sala=lambda x,w=.25:x+w*fftconvolve(x,ir)[:len(x)]
def put(B,t,x,g=1,pan=0):
    i=int(max(0,t)*sr);n=max(0,min(len(x),N-i))
    B[i:i+n,0]+=x[:n]*g*np.sqrt((1-pan)/2)*1.414;B[i:i+n,1]+=x[:n]*g*np.sqrt((1+pan)/2)*1.414
def nivel(f,lufs=-15):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af',f'loudnorm=I={lufs}:TP=-2:LRA=7','-ar','48000','-ac','1','/tmp/_v.wav'],check=True);return sf.read('/tmp/_v.wav')[0]
for a,b,q,k in V:put(voz,a,nivel_ok(f'voz/sab_{k}.wav',-14+{'ci':2.8}.get(k,0)))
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
def cascabeles(d=1.6,dens=26):   # sonajas de trineo: muchos golpecitos metálicos
    n=int(sr*d);x=np.zeros(n)
    for _ in range(int(d*dens)):
        i=int(r.uniform(0,n-sr*.25));tt=np.arange(int(sr*.25))/sr;f0=r.uniform(2600,4200)
        y=sum(np.sin(2*np.pi*f0*m*tt+r.uniform(0,6))*a for m,a in ((1,1),(1.52,.6),(2.36,.35)))*np.exp(-tt*r.uniform(18,30))*r.uniform(.3,1)
        x[i:i+len(y)]+=y
    return sala(x*np.minimum(1,np.linspace(0,6,n))*np.minimum(1,np.linspace(5,0,n)),.35)
def aviso():x=np.zeros(int(sr*.5));y=toque(988,.25);x[:len(y)]+=y;y=toque(1319,.3);i=int(sr*.11);x[i:i+len(y)]+=y[:len(x)-i];return x
# 1 gancho: bajo de carrete (pulso) + notificaciones + error
d=v('g2')-.1;bt=np.zeros(int(sr*d))
for j in range(int(d/.5)):
    i=int(j*.5*sr);y=np.sin(2*np.pi*(55*T(.35)+20*(1-np.exp(-T(.35)*30))))*np.exp(-T(.35)*9);bt[i:i+len(y)]+=y[:len(bt)-i]
put(fx,0,fil(bt,30,400),.22)
g1=S[I['g1']]
for m in (g1[2]-.1,g1[2]+.5,g1[3]-.2):put(fx,m,aviso(),.12,.3)
put(fx,g1[3]+.4,golpe(.6),.3);put(fx,g1[3]+.45,toque(440,.4),.12)
# 2 reloj y sello
for j in range(10):put(fx,v('g2')+j*.25,clic(),.1)
put(fx,s('g2',0)+.3,aviso(),.1);put(fx,s('g2',1)+.1,sello(),.48);put(fx,s('g2',1)+.15,golpe(.6),.25)
# 3 pasos
g3=S[I['g3']]
for j,k in enumerate((2,4,6)):put(fx,g3[k]+.45,toque([784,988,1175][j],.3),.14);put(fx,g3[k],barrido(.35,500,6000),.1,-.3)
# 4 CTA
g4=S[I['g4']];put(fx,g4[1]+.4,aviso(),.17);put(fx,g4[2]+.55,clic(),.3);put(fx,g4[2]+.6,toque(1175,.2),.1)
for k in ('g2','g3','g4','ci'):put(fx,v(k)-.4,barrido(),.12)
put(fx,s('ci',1)+.45,golpe(.7),.35);put(fx,s('ci',1)+1.5,golpe(.5),.3)
mix=voz+fx
sf.write(sys.argv[1],mix/max(1,np.abs(mix).max()/.95),sr,subtype='PCM_16');print('ok',round(D,2))
