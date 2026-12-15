"""Música y efectos con cuerpo (reverberación, notas afinadas, ambiente). Uso: sonido.py salida.wav carpeta_voces duracion id"""
import numpy as np,sys,json,re,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
sr=48000;ID=sys.argv[4];D=float(sys.argv[3]);N=int(sr*D);r=np.random.default_rng(7);T=lambda d:np.arange(int(sr*d))/sr
V=json.loads(re.search(r'const V=(.*?),EN=',open(ID+'_datos.js').read()).group(1));v=[x[0] for x in V];f=[x[1] for x in V]
B={k:np.zeros((N,2)) for k in('fx','mus')}
def fil(x,lo,hi=None,o=2):
    return sosfilt(butter(o,[lo,hi] if hi else lo,'band' if hi else 'low',fs=sr,output='sos'),x)
def put(t,x,g=1,pan=0,bus='fx'):
    i=int(t*sr)
    if i<0 or i>=N:return
    n=min(len(x),N-i);B[bus][i:i+n,0]+=x[:n]*g*np.sqrt((1-pan)/2);B[bus][i:i+n,1]+=x[:n]*g*np.sqrt((1+pan)/2)
H=lambda n:440*2**((n-69)/12)
def kal(n,d=1.6):                       # kalimba: cálida, afinada
    t=T(d);q=H(n);return (np.sin(2*np.pi*q*t+1.1*np.sin(2*np.pi*q*2*t)*np.exp(-t*14))*np.exp(-t*4.2)+.22*np.sin(2*np.pi*q*5.4*t)*np.exp(-t*24))*np.minimum(1,t/.004)
def camp(q=98,d=5):                     # campana de iglesia
    t=T(d);return sum(a*np.sin(2*np.pi*q*m*t+i)*np.exp(-t*k) for i,(m,a,k) in enumerate(((.5,.5,.6),(1,1,.8),(1.19,.6,1.1),(1.5,.4,1.4),(2,.55,1.5),(2.74,.3,2.4),(3.76,.18,3.5))))*np.minimum(1,t/.003)
def lat():                              # latido
    t=T(.5);z=lambda g:g*np.sin(2*np.pi*(46*t+1.1*(1-np.exp(-t*30))))*np.exp(-t*11)*np.minimum(1,t/.008);x=np.zeros(int(sr*.9));x[:len(t)]+=z(1);i=int(.24*sr);x[i:i+len(t)]+=z(.7);return x
def boom(d=1.6):
    t=T(d);return np.sin(2*np.pi*(38*t+3.2*(1-np.exp(-t*9))))*np.exp(-t*2.6)*np.minimum(1,t/.006)
def aire(d,a,b):                        # viento que pasa, suave
    n=int(sr*d);x=r.normal(size=n);o=np.zeros(n);k=12
    for j in range(k):
        c=a*(b/a)**(j/(k-1));w=np.clip(1-abs(np.linspace(0,k-1,n)-j),0,1);o+=fil(x,c*.7,c*1.5)*w
    return o*np.sin(np.pi*np.linspace(0,1,n))**1.5
def gota(q=420,d=.35):                  # burbuja de mensaje
    t=T(d);return np.sin(2*np.pi*(q*t+q*.9*t*t*3))*np.exp(-t*13)*np.minimum(1,t/.006)
def sube(d=.9):
    t=T(d);e=(t/d)**2.2;return e*(fil(r.normal(size=len(t)),900,5000)*.5+.3*np.sin(2*np.pi*(180*t+260*t*t/d)))
def pad(ns,d):
    t=T(d);x=sum(np.sin(2*np.pi*H(n)*w*t+k)+.35*np.sin(4*np.pi*H(n)*w*t+k) for n in ns for k,w in enumerate((.997,1,1.004)));return x/len(ns)/3*np.minimum(1,t/.5)*np.minimum(1,(d-t)/.5)
def bombo():
    t=T(.35);return np.sin(2*np.pi*(50*t+2.4*(1-np.exp(-t*28))))*np.exp(-t*10)*np.minimum(1,t/.004)
def shk():
    t=T(.12);return fil(r.normal(size=len(t)),5000,11000)*np.sin(np.pi*np.minimum(1,t/.09))**2
# ---- música: terror → respiro → fiesta → silencio → salida
def base(a,b,ac,pat,g=1,ritmo=True,bpm=96):
    q=60/bpm;t=a;k=0
    while t<b-.1:
        c=ac[(k//8)%len(ac)]
        if k%8==0:put(t,pad(c,min(4*q,b-t)+.3),.11*g,0,'mus');put(t,pad([c[0]-12],min(4*q,b-t)+.2),.10*g,0,'mus')
        p=pat[k%len(pat)]
        if p is not None:put(t,kal(c[p%len(c)]+12*(p//len(c))+12),.085*g,.35*(-1)**k,'mus')
        if ritmo:
            if k%4==0:put(t,bombo(),.26*g,0,'mus')
            if k%2:put(t,shk(),.05*g,.2,'mus')
        t+=q/2;k+=1
Am=[57,60,64];F=[53,57,60];Cc=[60,64,67];Gg=[55,59,62]
Em=[52,55,59]
def vibra(d=.42):                       # teléfono vibrando sobre el velador
    t=T(d);return fil(np.sign(np.sin(2*np.pi*158*t))*(.6+.4*np.sin(2*np.pi*24*t)),420)*np.minimum(1,np.minimum(t/.02,(d-t)/.04))
def aviso():                            # aviso propio de tres notas
    x=np.zeros(int(sr*1.6))
    for k,n in enumerate((83,88,95)):
        y=kal(n,1.1);i=int(k*.09*sr);x[i:i+len(y)]+=y
    return x

arp=lambda t,ns,g=.14,p=.06:[put(t+j*p,kal(n),g,j*.15-.3) for j,n in enumerate(ns)]
caida=lambda t:(put(t,kal(57,2),.17),put(t+.16,kal(56,2),.17),put(t+.34,kal(52,2.4),.2))
golpe=lambda t,g=.6:(put(t,boom(),g),put(t,kal(45,2),.14))
def caja():                              # caja registradora: dos campanitas y cajón
    x=np.zeros(int(sr*1.3));y=kal(91,1.1)+kal(98,1.1)*.8;x[:len(y)]+=y[:len(x)];n=fil(r.normal(size=5000)*np.exp(-np.arange(5000)/900),500,2600);x[2500:7500]+=n*.8;return x
def mordida():
    t=T(.22);return (fil(r.normal(size=len(t)),350,1900)*(np.exp(-t*30)+.8*np.exp(-np.maximum(0,t-.09)*40)*(t>.09)))*1.6
def reloj():
    return fil(r.normal(size=1800)*np.exp(-np.arange(1800)/220),900,2600)+.25*kal(86,.2)[:1800]
paso=lambda i:put(v[i]-.55,aire(.75,300,2600),.28,(-1)**i*.3)
alegre=[[0,2,1,4,3,2,5,4],[0,1,2,3,4,5,4,3],[0,2,None,4,1,None,3,2]]
if ID=='likes':
    base(0,v[3]-.3,[Cc,F],[0,None,2,1,None,2,4,None],1,True,104)
    base(v[3]-.25,v[5]-.25,[Am,F],[0,None,2,None,1,None,2,None],.85,False);base(v[5]-.2,v[6]-.25,[Em],[0,None,None,2,None,None,1,None],.8,False)
    base(v[6]-.25,v[9]-.3,[Cc,Gg,Am,F],alegre[0],1.05);base(v[9]-.25,D-.3,[F,Gg,Cc],alegre[1],1.15)
    put(0,caja(),.3);put(v[0]+.6,gota(500),.16);put(v[1]+1.0,gota(380),.2)
    for i in range(9):put(v[1]+1.05+i*.16,kal(84+[0,2,4,7,9][i%5]+i//5*12,.6),.09,(-1)**i*.4)
    put(v[2]+.1,kal(52,1.4),.2);put(v[2]+.3,kal(51,1.6),.2)
    for k in(3,5,6,7,8,9):paso(k)
    for i in range(14):put(v[3]+1.2+i*.17,gota(480+i*18,.2),.07,(-1)**i*.5)
    caida(v[3]+4.1)
    for k in(2.6,3.5,4.5):put(v[5]+k,kal(50,1.2),.2);put(v[5]+k+.02,boom(.6),.25)
    for k,n in((6,72),(7,76),(8,79)):arp(v[k]-.05,[n,n+7,n+12],.16)
    for k in range(3):put(v[6]+2.6+k*.35,kal(79+k*4,.8),.12)
    put(v[7]+1.5,gota(),.18);put(v[8]+2.7,gota(),.2);put(v[8]+3.3,kal(86),.14);put(v[8]+4,caja(),.3)
    golpe(v[9]+.9);arp(v[10]+.95,[72,79,84,88,91,96],.13);put(v[10]+2.1,gota(420),.18)
elif ID=='desc':
    put(0,pad([38,45,50],v[1]+.2),.2,0,'mus');base(0,v[1]-.2,[[50,53,57]],[0,None,0,2,None,1,0,None],.9,True,112)
    base(v[1]-.25,v[3]-.25,[Cc,F],[0,None,2,None,1,None,4,None],.9,False,100);base(v[3]-.25,v[4]+2,[Cc,Gg],alegre[2],.9)
    put(v[4]+2,pad([45,51,57],v[6]-v[4]-2),.18,0,'mus');base(v[6]-.25,v[10]-.25,[F,Gg,Cc,Am],alegre[0],1.05);base(v[10]-.25,D-.3,[F,Gg,Cc],alegre[1],1.15)
    for i in range(5):put(.1+i*.55,mordida(),.42,(-1)**i*.2)
    put(0,boom(),.5)
    for k in(1,3,6,7,9,10):paso(k)
    put(v[1]+.6,gota(560),.2)
    for i in range(10):put(v[3]-.05+i*.06,kal(60+[0,2,4,7,9][i%5]+i//5*12,.6),.1)
    put(v[3]+1.9,kal(64),.16);put(v[3]+3.6,caja(),.28);put(v[4]+1.2,kal(59),.16);put(v[4]+2.2,mordida(),.6);caida(v[4]+2.6);golpe(v[5]-.05,.5)
    golpe(v[6]+1.5,.5);arp(v[6]+3,[72,76,79,84],.16)
    for k,n in((-.1,76),(1.9,79),(3.7,84)):put(v[7]+k,kal(n),.17)
    put(v[8]+.2,kal(62),.14);put(v[8]+2,caja(),.3);arp(v[8]+2.2,[79,84,88],.12)
    put(v[9]+.4,kal(76),.15);put(v[9]+1.8,kal(83),.15);arp(v[10]+.95,[72,79,84,88,91,96],.13);put(v[11],gota(420),.18)
elif ID=='billy':
    base(0,v[1]-.2,[Am,F],[0,None,2,1,None,2,4,None],1,True,110);base(v[1]-.2,D-.3,[Cc,Gg,Am,F],alegre[0],1.1,True,110)
    golpe(0,.6);put(0,camp(196,3),.1);arp(v[1]-.05,[72,76,79,84],.15);golpe(v[2]-.1,.5);put(v[2]+1.4,kal(84),.15);arp(v[2]+2.3,[79,84,88],.12)
elif ID=='cierre':base(0,D-.3,[Cc],[0,1,2,3,4,5,4,3],1.1)
else:
    base(0,v[1]-.2,[Am],[0,1,2,1,0,1,2,4],1.1,True,132)
    for i in range(int((v[4]-.2)/.5)):put(i*.5,reloj(),.22 if i%2 else .3,(-1)**i*.35)
    base(v[1]-.2,v[4]-.25,[Am,Em],[0,None,2,None,1,None,2,None],.85,False,120);base(v[4]-.25,v[8]-.25,[Cc,Gg,Am,F],alegre[0],1.05,True,104);base(v[8]-.25,D-.3,[F,Gg,Cc],alegre[1],1.15,True,104)
    golpe(0,.7);put(0,camp(196,3),.12)
    for k in(1,4,5,6,7,8):paso(k)
    put(v[2]-.05,aviso(),.2);put(v[3]+3.3,aire(.8,2200,300),.3);caida(v[3]+3.3)
    golpe(v[4]+.1,.5);arp(v[4]+.3,[72,76,79,84],.15)
    put(v[5]+1.1,kal(76),.17);put(v[5]+2.1,kal(79),.17);arp(v[5]+3,[84,88,91],.13)
    for k,n in((2.55,74),(3.65,79),(4.75,83)):put(v[6]+k,kal(n),.18);put(v[6]+k+.05,gota(460,.2),.12)
    arp(v[7]+.4,[79,84,88,91,96],.13);put(v[7]+3,aviso(),.16);put(v[7]+4.7,kal(88),.15)
    put(v[8]+.6,caja(),.3);put(v[9]+.6,kal(84),.15);arp(v[10]+.5,[72,79,84,88,91,96],.13);put(v[10]+1.1,gota(420),.18)
if ID not in('likes','desc','billy'):           # cierre: el lápiz vuela y golpea la cámara
    k=len(v)-1;golpe(v[k]-.1,.5);put(v[k]+.7,aire(.6,500,3200),.5);put(v[k]+1.28,boom(.9),.8);arp(v[k]+1.34,[72,79,84],.12)
put(D-1.1,kal(84),.1,0,'mus')
# sala
t=T(1.7);ir=np.stack([fil(r.normal(size=len(t))*np.exp(-t*4.2),5200) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
rev=lambda b,g:b*1.0+g*np.stack([fftconvolve(b[:,c],ir[:,c])[:N] for c in(0,1)],1)
fx=rev(B['fx'],.5);mus=rev(B['mus'],.35)
voz=np.zeros(N)
for k,q in enumerate(v):
    x,_=sf.read(f'{sys.argv[2]}/{ID}{k:02d}.wav');i=int(q*sr);voz[i:i+len(x)]+=x[:N-i]
env=fil(abs(voz),4);env=np.clip(env/.08,0,1);duck=(1-.5*env)[:,None]
o=voz[:,None]*1.15+fx*.62*(1-.25*env)[:,None]+mus*1.0*duck;o*=np.minimum(1,np.linspace(D,0,N)/.35)[:,None]
R=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);print('voz',R(voz[abs(voz)>.01]).round(1),'fx',R(fx*.62).round(1),'musica',R(mus*duck).round(1),'pico',abs(o).max().round(2))
sf.write(sys.argv[1],np.tanh(o*.9)*.95,sr)
