import numpy as np,wave,sys
sr=48000;D=float(sys.argv[3]);a=np.zeros(int(sr*D));r=np.random.default_rng(5);T=lambda d:np.arange(int(sr*d))/sr
def add(t,x):
    i=int(t*sr);n=min(len(x),len(a)-i);a[i:i+n]+=x[:n]
def golpe(g):
    t=T(.5);return g*np.sin(2*np.pi*(42*t+26*(1-np.exp(-t*16))/16*4))*np.exp(-t*8)+g*.4*r.normal(size=len(t))*np.exp(-t*55)
def wh(d,g):
    n=int(sr*d);e=np.sin(np.pi*(np.arange(n)/n)**1.6);return g*np.convolve(r.normal(size=n),np.ones(16)/16,'same')*2.4*e
def pop(f=560,g=.34):
    t=T(.11);return g*np.sin(2*np.pi*(f*t+1500*t*t))*np.exp(-t*36)
def aviso(g=.26):
    t=T(.5);x=np.sin(2*np.pi*880*t)*np.exp(-t*13);u=T(.4);y=np.sin(2*np.pi*1318*u)*np.exp(-u*12);z=np.zeros(int(sr*.6));z[:len(x)]+=x;i=int(.09*sr);z[i:i+len(y)]+=y;return g*z
def mal(g=.3):
    t=T(.55);return g*np.sign(np.sin(2*np.pi*(150*t-70*t*t)))*np.exp(-t*5)*.6
def bien(g=.22):
    z=np.zeros(int(sr*.9))
    for k,f in enumerate((523,659,784,1046)):
        t=T(.5);x=np.sin(2*np.pi*f*t)*np.exp(-t*8);i=int(k*.075*sr);z[i:i+len(x)]+=x
    return g*z
# Efectos amarrados a las voces. Uso: sonido_edu_carla.py salida.wav carpeta_voces
import json,re,soundfile as sf
V=json.loads(re.search(r'const V=(.*?),EN=',open('carla_datos.js').read()).group(1));v=[x[0] for x in V];f=[x[1] for x in V]
def gota(g=.3):
    t=T(.3);return g*np.sin(2*np.pi*(300*t+900*t*t))*np.exp(-t*14)
add(0,golpe(.9));add(.02,wh(.35,.5));add(v[0]+3.1,golpe(.7));add(v[0]+3.15,pop(620))
for k in(1,3,7,10,12):add(v[k]-.62,wh(.42,.5))
add(v[1]+1.6,golpe(.45));add(v[1]+2.75,wh(.3,.3));add(v[1]+3.25,pop(480));add(v[2]-.1,mal(.2))
add(v[3]-.2,golpe(.7));add(v[4]+.15,wh(1.5,.16));add(v[4]+2.2,golpe(.4));add(v[5]+.5,gota());add(v[5]+1,gota());add(v[5]+2,golpe(.5));add(v[6]-.15,golpe(.7))
add(v[7]+2.2,pop(500));add(v[7]+3.5,pop(700));add(v[8]-.3,wh(.3,.3));j=v[9]+1.9;add(j,wh(.4,.4));add(j+.25,golpe(.6));add(j+.6,bien(.14))
for k in(2.4,3.1,3.9):add(v[10]+k,wh(.22,.25));add(v[10]+k+.15,pop(520+60*k))
for k in range(3):add(v[11]+.5+k*.45,pop(700+90*k))
add(v[11]+1.5,bien(.12));add(v[12]-.25,golpe(.7));add(v[12]+1.7,pop(600))
for k in range(12):add(v[12]+1.95+k*.11,.05*r.normal(size=700)*np.exp(-np.arange(700)/120))
add(v[13],pop(760));add(f[13]+.15,bien(.14))
a*=.55
voz=np.zeros_like(a)
for k,t in enumerate(v):
    x,_=sf.read(f'{sys.argv[2]}/c{k:02d}.wav');i=int(t*sr);voz[i:i+len(x)]+=x
a=a+voz*1.25
a=np.tanh(a*1.1)*.82;w=wave.open(sys.argv[1],'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((a*32767).astype('<i2').tobytes())
