"""Música y efectos con cuerpo (reverberación, notas afinadas, ambiente). Uso: sonido_noche.py salida.wav carpeta_voces duracion"""
import numpy as np,sys,json,re,soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
sr=48000;D=float(sys.argv[3]);N=int(sr*D);r=np.random.default_rng(7);T=lambda d:np.arange(int(sr*d))/sr
V=json.loads(re.search(r'const V=(.*?),EN=',open('noche_datos.js').read()).group(1));v=[x[0] for x in V];f=[x[1] for x in V]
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
put(0,pad([40,47,52],v[1]+.3),.2,0,'mus')
base(v[1]-.2,v[3]-.2,[Em,Cc],[0,None,2,None,1,None,3,None],.8,False,84)
put(v[3]-.2,pad([40,47,51],v[5]-v[3]),.2,0,'mus')
base(v[5]-.2,v[7]-.3,[Em,Gg],[0,2,1,None],.8,False,96)
base(v[7]-.25,v[9]-.3,[Gg,Cc,Em,F],[0,2,1,4,3,2,5,4],1.1)
put(v[9]-.2,pad([45,52,56],v[10]-v[9]),.16,0,'mus')
base(v[10]-.22,v[11]-.3,[Cc,Gg,Am,F],[0,2,None,4,1,None,3,2],1)
base(v[11]-.28,D-.3,[F,Gg,Cc],[0,1,2,3,4,5,4,3],1.15);put(D-1.1,kal(84),.1,0,'mus')
put(0,vibra(),.5);put(.03,aviso(),.3);put(.62,vibra(),.5);q1=v[0]+.95;put(q1,boom(),.6);put(1.7,vibra(),.3)
for k in(1,5,7,9,10,11):put(v[k]-.55,aire(.75,300,2600),.28,(-1)**k*.3)
put(v[2]-.1,aviso(),.2);put(v[2]+1.3,aviso(),.2)
for i in range(int((f[4]-f[2])/.9)):put(f[2]+.1+i*.9,lat(),.35+.08*i)
put(v[4]-.1,aviso(),.2);put(f[4]-.15,kal(52,2),.2);put(f[4]+.02,kal(51,2),.2);put(f[4]-.1,boom(),.5)
put(v[5]+.7,gota(520),.28);put(v[5]+.8,kal(84),.14);put(v[5]+1.75,kal(76),.14);put(v[5]+1.9,kal(71),.14)
put(v[6]-.35,sube(.35),.18);put(v[6]-.02,boom(.9),.4)
for j,n in enumerate((79,83,86,91)):put(v[7]+2.1+j*.06,kal(n),.15,j*.2-.3)
for k,n in((.35,79),(1.35,83),(2.85,86)):put(v[8]+k,kal(n),.17);put(v[8]+k,gota(500,.2),.12)
for j,n in enumerate((83,86,91,95)):put(v[8]+3.4+j*.05,kal(n),.12)
put(v[9]+1.4,sube(.95),.15);put(v[9]+2.35,boom(),.7);put(v[9]+2.35,kal(45,2),.2)
for k,n in((1.45,79),(2.6,84),(3.5,88)):put(v[10]+k,kal(n),.18);put(v[10]+k+.06,kal(n+7),.1)
for j,n in enumerate((72,79,84,88,91,96)):put(v[12]+.55+j*.055,kal(n),.13,j*.15-.4)
put(v[12]+1.2,gota(420),.18);put(v[12]+3.6,kal(91),.15);put(v[12]+3.68,kal(96),.15)
# sala
t=T(1.7);ir=np.stack([fil(r.normal(size=len(t))*np.exp(-t*4.2),5200) for _ in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
rev=lambda b,g:b*1.0+g*np.stack([fftconvolve(b[:,c],ir[:,c])[:N] for c in(0,1)],1)
fx=rev(B['fx'],.5);mus=rev(B['mus'],.35)
voz=np.zeros(N)
for k,q in enumerate(v):
    x,_=sf.read(f'{sys.argv[2]}/n{k:02d}.wav');i=int(q*sr);voz[i:i+len(x)]+=x[:N-i]
env=fil(abs(voz),4);env=np.clip(env/.08,0,1);duck=(1-.5*env)[:,None]
o=voz[:,None]*1.15+fx*.62*(1-.25*env)[:,None]+mus*1.0*duck;o*=np.minimum(1,np.linspace(D,0,N)/.35)[:,None]
R=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9);print('voz',R(voz[abs(voz)>.01]).round(1),'fx',R(fx*.62).round(1),'musica',R(mus*duck).round(1),'pico',abs(o).max().round(2))
sf.write(sys.argv[1],np.tanh(o*.9)*.95,sr)
