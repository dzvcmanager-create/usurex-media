"""Mezcla del video de ánimo (Navidad y Año Nuevo): voces + ambiente nocturno + platillo + cascabeles + fuegos artificiales + scratch. Uso: animo_sonido.py salida.wav"""
import numpy as np,sys,json,re,soundfile as sf
from nivel_voz import nivel as nivel_ok
from scipy.signal import butter,sosfilt,fftconvolve
js=open('animo_datos.js').read()
V=json.loads(re.search(r'const V=(.*?),S=',js).group(1));S=json.loads(re.search(r',S=(.*?),EN=',js).group(1))
sr=48000;D=V[-1][1]+1.8;N=int(sr*D);r=np.random.default_rng(41);T=lambda d:np.arange(int(sr*d))/sr
voz=np.zeros((N,2));fx=np.zeros((N,2))
def fil(x,lo,hi=None,o=2):return sosfilt(butter(o,[lo,hi] if hi else lo,'band' if hi else 'low',fs=sr,output='sos'),x)
ir=r.normal(size=int(sr*1.4))*np.exp(-np.arange(int(sr*1.4))/sr*4.5);ir=fil(ir,300,7000);ir/=np.abs(ir).sum()**.5*8
sala=lambda x,w=.25:x+w*fftconvolve(x,ir)[:len(x)]
def put(B,t,x,g=1,pan=0):
    i=int(max(0,t)*sr);n=max(0,min(len(x),N-i))
    B[i:i+n,0]+=x[:n]*g*np.sqrt((1-pan)/2)*1.414;B[i:i+n,1]+=x[:n]*g*np.sqrt((1+pan)/2)*1.414
I={x[3]:i for i,x in enumerate(V)};v=lambda k:V[I[k]][0];f=lambda k:V[I[k]][1];s=lambda k,j=0:(S[I[k]]+[v(k)]*5)[j]
for a,b,q,k in V:put(voz,a,nivel_ok(f'voz/animo_{k}.wav',-14),1,{'R':.1,'B':-.06}[q])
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
FIN=D
# ambiente: viento suave de noche de verano y grillos lejanos (todo el video, más bajo en el «¡Alto!»)
tt=T(D);amb=fil(r.normal(size=len(tt)),120,900)*(.6+.4*np.sin(tt*.35))*.05
gr=np.zeros(len(tt))
for j in range(int(D*1.6)):
    i=int(r.uniform(0,D-.2)*sr);c=T(.12);y=np.sin(2*np.pi*4300*c)*(np.sin(2*np.pi*28*c)>0)*np.exp(-c*12)*.02;gr[i:i+len(y)]+=y[:len(gr)-i]
put(fx,0,amb+gr,.6)
# 1 · platillo: zumbido que baja, haz de luz, llegada del extraterrestre, tres «pops» y su tristeza
a=v('g1');d=f('g1')-a;t1=T(f('g1')+.3);hum=(np.sin(2*np.pi*(92+4*np.sin(t1*5))*t1)+.5*np.sin(2*np.pi*184*t1)+.25*np.sin(2*np.pi*(276+9*np.sin(t1*3))*t1))*np.minimum(1,t1/1.2)*np.minimum(1,(len(t1)/sr-t1)/.6)
put(fx,0,sala(hum*.09,.3),1)
tb=T(f('g1')-a-.9);sh=fil(r.normal(size=len(tb)),3000,9000)*(.5+.5*np.sin(tb*40))*np.minimum(1,tb/.3)*.05;put(fx,a+.9,sala(sh,.3),1)
put(fx,0,barrido(1.6,300,3000),.18);put(fx,a+.9,brillo(.8,2200),.12)
for k,q in ((.36,784),(.5,988),(.64,1175)):put(fx,a+d*k,toque(q,.25),.16,r.uniform(-.4,.4))
for j,q in enumerate((523,494,466,440)):put(fx,a+d*.82+j*.22,toque(q,.4),.07)
put(fx,f('g1')-1.6,barrido(1.4,800,6000),.12)
# 2 · REX lo ataja: meteorito y golpe
a=v('g2');dm=2.0;tt=T(dm);ws=fil(r.normal(size=len(tt)),150,1800)*np.sin(np.pi*tt/dm)**2;put(fx,a+.2,sala(ws,.3),.3,.3)
put(fx,a-.05,golpe(.8),.4)
# 3 · Billy: luces de Navidad, brillo suave
put(fx,v('g3')+.1,brillo(1.2,1800),.06);put(fx,s('g3',3),campana(880,1.6),.06);put(fx,s('g3',3)+.9,campana(1175,1.6),.06)
# 4 · cascabeles del trineo que cruza la luna
a=v('g4')
for j in range(36):
    q=r.uniform(-.1,3.6);put(fx,a+q,campana(r.choice([2637,3136,3520]),.35)*.5,.05,np.clip(-.8+q/2.2,-.8,.8))
put(fx,a-.1,barrido(1.2,500,4000),.12)
# 5 · amanecer: subida luminosa
put(fx,v('g5')-.2,barrido(2.4,200,2500),.12);put(fx,v('g5')+1.25,golpe(.6),.12)
# 6 · *4141: campanita cálida al aparecer la tarjeta
b=s('g6',2);put(fx,b,campana(660,1.8),.12);put(fx,b+.12,campana(990,1.8),.08)
# 7 · fuegos artificiales → SCRATCH → silencio → «¡Alto!»
FW0=f('g6')+.5;SCR=v('g7')-.85
for j in range(14):
    tl=FW0-.35+j*.17;ex=tl+.45
    if tl<SCR-.05:
        tw=T(.45);wh=np.sin(2*np.pi*np.cumsum(900+1800*tw/.45)/sr)*np.minimum(1,tw/.05)*.5+fil(r.normal(size=len(tw)),2000,8000)*.4;put(fx,tl,sala(wh*.5,.3),.18,r.uniform(-.6,.6))
    if ex<SCR-.02:
        put(fx,ex,golpe(1.4),.55,r.uniform(-.5,.5))
        for k in range(30):
            c=T(.025);put(fx,ex+.1+k*.03*(1+r.random()),fil(r.normal(size=len(c)),2000,9000)*np.exp(-c*160),.07*np.exp(-k*.06),r.uniform(-.8,.8))
# corta en seco todo el ambiente y los fuegos desde el scratch
i0=int(SCR*sr);fx[i0:,:]*=0
tt=T(.62);fc=1800*np.exp(-tt*4)+250+700*np.abs(np.sin(tt*9))
x=r.normal(size=len(tt));o=np.zeros(len(tt))
for j in range(0,len(tt),240):
    seg=x[j:j+240];c=fc[j];o[j:j+240]=fil(seg,max(80,c*.6),min(c*1.6,20000))
sc=o*np.minimum(1,tt/.01)*np.exp(-tt*2.2)*1.6+np.sin(2*np.pi*np.cumsum(220*np.exp(-tt*5)+40)/sr)*np.exp(-tt*4)*.5
put(fx,SCR,sala(sc,.1),.55)
a=v('g7');put(fx,a,golpe(1.0),.5);bq=s('g7',2)
put(fx,bq,toque(988,.22),.12);put(fx,bq+.9,toque(1175,.22),.12);put(fx,s('g7',3),toque(1319,.22),.12)
# ambiente vuelve suave después del «¡Alto!»
i1=int(f('g7')*sr);put(fx,f('g7'),(amb+gr)[i1:],.5)
# 8 · show de luces: casi en silencio, un brillo
put(fx,v('g8')+.2,brillo(1.6,2600),.07);put(fx,v('g8')+1.9,campana(1568,1.5),.05)
# 9 · Feliz Navidad: campanas
a=v('g9');put(fx,a,campana(784,2),.1);put(fx,a+.6,campana(1046,2),.08);put(fx,s('g9',2),golpe(.6),.18)
# 10 · CTA
a=v('g10');put(fx,a+.8,clic(),.3);put(fx,a+.85,toque(1175,.2),.1);put(fx,a+1.95,clic(),.3);put(fx,a+2,toque(1568,.2),.1)
for k in ('g2','g3','g4','g8','g9','g10'):put(fx,v(k)-.38,barrido(),.08)
mix=voz+fx
sf.write(sys.argv[1],mix/max(1,np.abs(mix).max()/.95),sr,subtype='PCM_16');print('ok',round(D,2))
