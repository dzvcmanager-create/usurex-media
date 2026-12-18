"""Mezcla de la prueba de voces (18-12): voces + efectos, sin música. Uso: sonido_anuncio_prueba.py salida.wav"""
import numpy as np,sys,json,re,soundfile as sf
from scipy.signal import butter,sosfilt
sr=48000;D=13.97;N=int(sr*D);r=np.random.default_rng(7);T=lambda d:np.arange(int(sr*d))/sr
V=json.loads(re.search(r'const V=(.*?),EN=',open('anuncio_prueba_datos.js').read()).group(1))
out=np.zeros((N,2))
def fil(x,lo,hi=None,o=2):return sosfilt(butter(o,[lo,hi] if hi else lo,'band' if hi else 'low',fs=sr,output='sos'),x)
def put(t,x,g=1,pan=0):
    i=int(t*sr);n=min(len(x),N-i);out[i:i+n,0]+=x[:n]*g*np.sqrt((1-pan)/2);out[i:i+n,1]+=x[:n]*g*np.sqrt((1+pan)/2)
def boom(d=1.6):t=T(d);return np.sin(2*np.pi*(38*t+3.2*(1-np.exp(-t*9))))*np.exp(-t*2.6)*np.minimum(1,t/.006)
def aire(d,a,b):
    n=int(sr*d);x=r.normal(size=n);o=np.zeros(n);k=12
    for j in range(k):
        c=a*(b/a)**(j/(k-1));w=np.clip(1-abs(np.linspace(0,k-1,n)-j),0,1);o+=fil(x,c*.7,c*1.5)*w
    return o*np.sin(np.pi*np.linspace(0,1,n))**1.5
def gota(q=420,d=.35):t=T(d);return np.sin(2*np.pi*(q*t+q*.9*t*t*3))*np.exp(-t*13)*np.minimum(1,t/.006)
def golpe():t=T(.5);return (np.sin(2*np.pi*(70*t+4*(1-np.exp(-t*25))))*np.exp(-t*9)+fil(r.normal(size=len(t)),1500,6000)*np.exp(-t*30)*.5)*np.minimum(1,t/.002)
files=['voz/billy_voz_f2_eq.wav','voz/billy_voz_f4_eq.wav','voz/cierre_marcado.wav']
for (a,b,q),f in zip(V,files):
    y,_=sf.read(f);y=y if y.ndim==1 else y.mean(1);put(a,y/np.abs(y).max()*.7,1.0)
B2=V[1][0];RX=B2+1.78;CI=V[2][0]
put(.15,boom(),.55)                       # golpe grave al abrir
put(B2+.3,gota(520),.22,-.3)              # aparece el comentario
put(B2+1.9,gota(700,.25),.16,-.3)         # comentario enviado
put(RX-.45,aire(.7,600,3500),.22,.4)      # REX entra
put(RX+.2,boom(.9),.3)
put(CI-.45,aire(.6,500,4000),.25)         # cambio de escena
put(CI+1.37+.45,boom(.7),.35)                # golpe en CAGARLA
put(CI+1.37+1.5,golpe(),.45)                 # lápiz a la cámara
out=out/np.abs(out).max()*.89;sf.write(sys.argv[1],out,sr,subtype='PCM_16');print('ok',D)
