"""Música y efectos con cuerpo (reverberación, notas afinadas, ambiente). Uso: sonido_enero.py salida.wav carpeta_voces duracion"""
import numpy as np,sys,json,re,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
sr=48000;D=float(sys.argv[3]);N=int(sr*D);r=np.random.default_rng(7);T=lambda d:np.arange(int(sr*d))/sr
V=json.loads(re.search(r'const V=(.*?),EN=',open('enero_datos.js').read()).group(1));v=[x[0] for x in V];f=[x[1] for x in V]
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
put(0,pad([33,45,48,51],v[1]+.3),.22,0,'mus')
base(v[1]-.2,v[2]-.3,[F,Gg],[0,1,2,4,2,1,2,None],.8,False)
base(v[2]-.25,v[4]-.25,[Cc,Gg],[0,2,1,4,3,2,5,4],1.1)
base(v[7]-.2,v[9]-.3,[Am,F],[0,None,2,None,1,None,2,None],.75,False)
base(v[9]-.3,v[12]-.3,[Cc,Gg,Am,F],[0,2,None,4,1,None,3,2],.95)
base(v[12]-.28,D-.3,[F,Gg,Cc],[0,1,2,3,4,5,4,3],1.15);put(D-1.1,kal(84),.1,0,'mus')
# ---- efectos
put(0,lat(),.8);put(.95,lat(),.8);put(0,camp(),.16);m=v[0]+1.55;put(m,boom(),.9);put(m,camp(82),.26);put(m,fil(r.normal(size=int(sr*2.4)),170)*np.exp(-T(2.4)*1.6),1.1)
for k in(1,2,4,7,9,10,11,12):put(v[k]-.55,aire(.75,300,2600),.3,(-1)**k*.3)
for j,n in enumerate((72,76,79,84)):put(v[1]+2.85+j*.075,kal(n),.17,j*.2-.3)
for i in range(6):                      # entra gente: campanita de puerta y monedas
    t=v[2]+.5+i*.62
    if t<v[4]-.4:put(t,kal(88 if i%2 else 91,.9),.10,-.5);put(t+.5,kal(96,.7),.06,.5);put(t+.56,kal(100,.7),.06,.5)
w=f[6]-v[4]+.2;n=int(sr*w);x=fil(r.normal(size=n),260,700);put(v[4]-.2,x*(.5+.5*np.sin(2*np.pi*.28*T(w)[:n]))*np.minimum(1,np.minimum(np.linspace(0,w,n)/.4,np.linspace(w,0,n)/.4)),.16)
put(v[5]-.1,kal(64,1.8),.16);put(v[5]+.3,kal(63,1.8),.16);put(v[5]+.75,kal(57,2.2),.18)
put(v[6]-.35,boom(1),.5)
for i in range(3):put(v[7]+1.7+i*.16,gota(300-i*50),.16,(i-1)*.5)
put(v[8]+.45,sube(.88),.2);put(v[8]+1.35,boom(),.75);put(v[8]+1.35,camp(110),.12)
for k,n in((9,72),(10,76),(11,79)):put(v[k]-.1,kal(n),.2);put(v[k]-.02,kal(n+7),.12)
put(v[9]+2.5,gota(),.22);put(f[9]-.45,kal(84),.15);put(f[9]-.37,kal(88),.15)
for i in range(24):put(v[10]+.9+i*.07,fil(r.normal(size=900)*np.exp(-np.arange(900)/160),700,2400),.10,.2)
for j,n in enumerate((79,84,88)):put(v[10]+2.5+j*.08,kal(n),.15)
put(v[11]+1.4,gota(380),.26);put(v[11]+3,gota(240),.18);put(v[11]+3.55,kal(52,.9),.2);put(v[11]+3.67,kal(51,1.1),.2)
for j,n in enumerate((72,79,84,88,91,96)):put(v[12]+.95+j*.055,kal(n),.14,j*.15-.4)
put(v[13]-.1,gota(420),.2)
# sala
t=T(1.7);ir=np.stack([fil(r.normal(size=len(t))*np.exp(-t*4.2),5200) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
rev=lambda b,g:b*1.0+g*np.stack([fftconvolve(b[:,c],ir[:,c])[:N] for c in(0,1)],1)
fx=rev(B['fx'],.5);mus=rev(B['mus'],.35)
voz=np.zeros(N)
for k,q in enumerate(v):
    x,_=sf.read(f'{sys.argv[2]}/e{k:02d}.wav');i=int(q*sr);voz[i:i+len(x)]+=x[:N-i]
env=fil(abs(voz),4);env=np.clip(env/.08,0,1);duck=(1-.5*env)[:,None]
o=voz[:,None]*1.15+fx*.62*(1-.25*env)[:,None]+mus*1.0*duck;o*=np.minimum(1,np.linspace(D,0,N)/.35)[:,None]
R=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);print('voz',R(voz[abs(voz)>.01]).round(1),'fx',R(fx*.62).round(1),'musica',R(mus*duck).round(1),'pico',abs(o).max().round(2))
sf.write(sys.argv[1],np.tanh(o*.9)*.95,sr)
