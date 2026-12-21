"""Mezcla de la tragicomedia v3: voces + ambiente + efectos (platillo, cuenta de la luz, delivery, meteorito, fuegos, scratch, silencio dramático, latidos). Uso: animo3_sonido.py salida.wav"""
import numpy as np,sys,json,re,soundfile as sf
from nivel_voz import nivel as nivel_ok
from scipy.signal import butter,sosfilt,fftconvolve
js=open('animo3_datos.js').read()
V=json.loads(re.search(r'const V=(.*?),S=',js).group(1));S=json.loads(re.search(r',S=(.*?),EN=',js).group(1))
sr=48000;D=V[-1][1]+2.0;N=int(sr*D);r=np.random.default_rng(43);T=lambda d:np.arange(int(sr*d))/sr
voz=np.zeros((N,2));fx=np.zeros((N,2))
def fil(x,lo,hi=None,o=2):return sosfilt(butter(o,[lo,hi] if hi else lo,'band' if hi else 'low',fs=sr,output='sos'),x)
ir=r.normal(size=int(sr*1.4))*np.exp(-np.arange(int(sr*1.4))/sr*4.5);ir=fil(ir,300,7000);ir/=np.abs(ir).sum()**.5*8
sala=lambda x,w=.25:x+w*fftconvolve(x,ir)[:len(x)]
def put(B,t,x,g=1,pan=0):
    i=int(max(0,t)*sr);n=max(0,min(len(x),N-i))
    B[i:i+n,0]+=x[:n]*g*np.sqrt((1-pan)/2)*1.414;B[i:i+n,1]+=x[:n]*g*np.sqrt((1+pan)/2)*1.414
I={x[3]:i for i,x in enumerate(V)};v=lambda k:V[I[k]][0];f=lambda k:V[I[k]][1];s=lambda k,j=0:(S[I[k]]+[v(k)+j]*5)[j]
PAN={'R':.1,'B':-.05,'V':-.12,'A':.15}
for a,b,q,k in V:put(voz,a,nivel_ok(f'voz/animo3_{k}.wav',-14),1,PAN[q])
def golpe(d=.9):t=T(d);return sala(np.sin(2*np.pi*(48*t+3*(1-np.exp(-t*20))))*np.exp(-t*7)*np.minimum(1,t/.003)+fil(r.normal(size=len(t)),2000,8000)*np.exp(-t*40)*.25,.35)
def barrido(d=.55,a=400,b=5000):
    n=int(sr*d);x=r.normal(size=n);o=np.zeros(n);k=10
    for j in range(k):
        c=a*(b/a)**(j/(k-1));w=np.clip(1-abs(np.linspace(0,k-1,n)-j),0,1);o+=fil(x,c*.7,c*1.4)*w
    return sala(o*np.sin(np.pi*np.linspace(0,1,n))**2,.2)
def toque(q=880,d=.22):t=T(d);return sala((np.sin(2*np.pi*q*t)+.3*np.sin(4*np.pi*q*t))*np.exp(-t*22)*np.minimum(1,t/.002),.3)
def campana(q=1200,d=1.2):t=T(d);return sala(sum(a*np.sin(2*np.pi*q*m*t)*np.exp(-t*(3+m*2)) for m,a in ((1,1),(2.76,.5),(5.4,.25),(8.93,.12)))*np.minimum(1,t/.002),.4)
def clic():t=T(.05);return fil(r.normal(size=len(t)),1500,6000)*np.exp(-t*140)
def brillo(d=1.0,q0=1500):
    n=int(sr*d);x=np.zeros(n)
    for j in range(14):
        i=int(j/14*n*.8);y=toque(q0+j*90,.25);x[i:i+len(y)]+=y[:n-i]*(1-j/20)
    return x
def braam(d=1.6):tt=T(d);x=sum(np.sign(np.sin(2*np.pi*q*tt))*a for q,a in ((55,1),(55.4,.8),(110,.4)));return sala(fil(x,40,900)*np.exp(-tt*1.6)*np.minimum(1,tt/.05),.4)
def latido():t=T(.5);y=np.zeros(len(t))
def latido():t=T(.6);b=lambda t0:np.sin(2*np.pi*52*(t-t0))*np.exp(-np.clip(t-t0,0,None)*16)*(t>t0);return fil(b(0)+.7*b(.22),30,180)*1.6
def sello():t=T(.5);return sala(fil(r.normal(size=len(t)),80,900)*np.exp(-t*18)+np.sin(2*np.pi*70*t)*np.exp(-t*12),.3)
def caja_reg():t=T(.6);return sala(sum(np.sin(2*np.pi*q*t)*np.exp(-t*6) for q in (1319,1568))*.4,.3)
# ambiente de noche
tt=T(D);amb=fil(r.normal(size=len(tt)),120,900)*(.6+.4*np.sin(tt*.35))*.05
gr=np.zeros(len(tt))
for j in range(int(D*1.4)):
    i=int(r.uniform(0,D-.2)*sr);c=T(.12);y=np.sin(2*np.pi*4300*c)*(np.sin(2*np.pi*28*c)>0)*np.exp(-c*12)*.02;gr[i:i+len(y)]+=y[:len(gr)-i]
A0=amb+gr
# ACTO 1: golpe de tráiler en la tarjeta, braam en «24 de diciembre», sello, cuenta, delivery
tt=T(.4);put(fx,0,sala(fil(r.normal(size=len(tt)),300,6000)*np.exp(-tt*9),.2),.35)
put(fx,v('g2')-.3,barrido(),.1);put(fx,s('g2',2),sello(),.55);put(fx,s('g2',2),golpe(.5),.25)
put(fx,v('g3')-.1,golpe(.5),.3);b3=s('g3',2);put(fx,b3,golpe(.8),.45);put(fx,b3,caja_reg(),.15)
for j in range(5):put(fx,b3+.1+j*.06,clic(),.12)
u0=v('g4')+.4;tt=T(1.8);put(fx,u0,sala(fil(r.normal(size=len(tt)),300,4000)*np.sin(np.pi*tt/1.8)**2,.2),.25,0)
for j in range(6):put(fx,u0+.3+j*.18,campana(2637,.3),.04,-.6+j*.24)
put(fx,u0+.2,toque(1760,.15),.1);put(fx,u0+.32,toque(1760,.15),.1)
# ACTO 2: platillo, chips, meteorito, Billy cálido, amanecer, *4141
p=v('g5')-1.4;t1=T(f('g6')-p+.6);hum=(np.sin(2*np.pi*(92+4*np.sin(t1*5))*t1)+.5*np.sin(2*np.pi*184*t1)+.25*np.sin(2*np.pi*(276+9*np.sin(t1*3))*t1))*np.minimum(1,t1/1.0)*np.minimum(1,(len(t1)/sr-t1)/.6)
put(fx,p,sala(hum*.08,.3),1);put(fx,p,barrido(1.4,300,3000),.18);put(fx,p+.9,brillo(.8,2200),.12)
tb=T(f('g6')-p-.9);put(fx,p+.9,sala(fil(r.normal(size=len(tb)),3000,9000)*(.5+.5*np.sin(tb*40))*np.minimum(1,tb/.3)*.04,.3),1)
d6=f('g6')-v('g6')
for k,q in ((.08,784),(.27,988),(.46,1175)):put(fx,v('g6')+d6*k,toque(q,.25),.16,r.uniform(-.4,.4))
put(fx,v('g7')-.1,golpe(.9),.45);dm=2.0;tt=T(dm);put(fx,v('g7')+.6,sala(fil(r.normal(size=len(tt)),150,1800)*np.sin(np.pi*tt/dm)**2,.3),.3,.3)
put(fx,v('g8')+.1,brillo(1.2,1800),.05);put(fx,s('g8',3),golpe(.6),.18)
put(fx,v('g9')-.3,barrido(2.2,200,2500),.12);put(fx,v('g9')+.9,golpe(.5),.12)
b=s('g10',2);put(fx,b,campana(660,1.8),.12);put(fx,b+.12,campana(990,1.8),.08)
# ACTO 3: fuegos → scratch → silencio → latidos
FW0=f('g10')+.6;SCR=f('g11')+.02
for j in range(14):
    tl=FW0-.35+j*.17;ex=tl+.45
    if tl<SCR-.05:
        tw=T(.45);wh=np.sin(2*np.pi*np.cumsum(900+1800*tw/.45)/sr)*np.minimum(1,tw/.05)*.5+fil(r.normal(size=len(tw)),2000,8000)*.4;put(fx,tl,sala(wh*.5,.3),.18,r.uniform(-.6,.6))
    if ex<SCR-.02:
        put(fx,ex,golpe(1.4),.55,r.uniform(-.5,.5))
        for k in range(30):
            c=T(.025);put(fx,ex+.1+k*.03*(1+r.random()),fil(r.normal(size=len(c)),2000,9000)*np.exp(-c*160),.07*np.exp(-k*.06),r.uniform(-.8,.8))
put(fx,0,A0[:int(SCR*sr)],.6)
tt=T(.62);fc=1800*np.exp(-tt*4)+250+700*np.abs(np.sin(tt*9));x=r.normal(size=len(tt));o=np.zeros(len(tt))
for j in range(0,len(tt),240):o[j:j+240]=fil(x[j:j+240],max(80,fc[j]*.6),min(fc[j]*1.6,20000))
put(fx,SCR,sala(o*np.minimum(1,tt/.01)*np.exp(-tt*2.2)*1.6+np.sin(2*np.pi*np.cumsum(220*np.exp(-tt*5)+40)/sr)*np.exp(-tt*4)*.5,.1),.6)
put(fx,v('g12'),golpe(1.0),.55)
# momento de conciencia: latido lento, viento frío, petardos lejanos ahogados
z0=v('g13')-.3;z1=f('g15')+.4;tt=T(z1-z0);put(fx,z0,fil(r.normal(size=len(tt)),80,500)*.06*np.minimum(1,tt/.8),1)
k=z0
while k<z1:put(fx,k,latido(),.45);k+=.95
for q in np.arange(z0+.4,z1,.7):tt=T(.5);put(fx,q+r.uniform(0,.3),fil(r.normal(size=len(tt)),40,300)*np.exp(-tt*9),.18,r.uniform(-.8,.8))
put(fx,v('g14')+2.0,sala(fil(r.normal(size=int(sr*.25)),1500,7000)*np.exp(-T(.25)*30),.4),.35)
# vuelve la vida: chiste del extraterrestre, luces, abrazo, final
put(fx,v('g16')-.25,toque(523,.25),.12);put(fx,f('g16')+.05,toque(392,.35),.1)
put(fx,f('g16'),A0[:int((D-f('g16'))*sr)],.5)
put(fx,v('g17')+.2,brillo(1.6,2600),.07);put(fx,s('g17',2),campana(1568,1.5),.05)
put(fx,s('g18',2),brillo(1.4,1200),.1);put(fx,s('g18',2),campana(784,2),.08)
a=v('g19');put(fx,a,campana(784,2),.1);put(fx,a+.6,campana(1046,2),.08);put(fx,s('g19',2),golpe(.6),.18)
a=v('g20');put(fx,a+.7,clic(),.3);put(fx,a+.75,toque(1175,.2),.1);put(fx,a+1.5,clic(),.3);put(fx,a+1.55,toque(1568,.2),.1)
for kk in ('g2','g3','g4','g7','g8','g9','g10','g16','g17','g18','g19'):put(fx,v(kk)-.3,barrido(.4,500,6000),.07)
# música (orquesta real CC0) con ducking: baja ~9 dB cuando hay voz
import subprocess
mus,_=sf.read('/tmp/musica3.wav');mus=mus[:N] if len(mus)>=N else np.pad(mus,((0,N-len(mus)),(0,0)))
sf.write('/tmp/_m.wav',mus,sr);o=subprocess.run(['ffmpeg','-hide_banner','-i','/tmp/_m.wav','-af','ebur128','-f','null','-'],capture_output=True,text=True).stderr
lm=float(re.findall(r'I:\s+(-?[\d.]+) LUFS',o)[-1]);mus*=10**((-20-lm)/20)
mono=voz.mean(1);fr=int(sr*.02);nf=len(mono)//fr;e=np.sqrt((mono[:nf*fr].reshape(nf,fr)**2).mean(1))+1e-9;ed=20*np.log10(e)
gd=-9.5*np.clip((ed+48)/14,0,1)
sm=np.zeros(nf);c=0
for i in range(nf):
    k=.55 if gd[i]<c else .06
    c=c+(gd[i]-c)*k;sm[i]=c
gl=np.repeat(10**(sm/20),fr);gl=np.pad(gl,(0,N-len(gl)),constant_values=gl[-1])
mix=voz+fx+mus*gl[:,None]
sf.write(sys.argv[1],mix/max(1,np.abs(mix).max()/.95),sr,subtype='PCM_16');print('ok',round(D,2))
