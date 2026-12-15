import numpy as np,wave,sys
sr=48000;D=42.5;a=np.zeros(int(sr*D));r=np.random.default_rng(5);T=lambda d:np.arange(int(sr*d))/sr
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
# SFX bajos bajo la voz de edu_precio_voz.html
add(.7,wh(.3,.3));add(1.95,golpe(.5));add(4.8,pop(420,.4))
for t in(7,13.8,19.9,34.3):add(t-.4,wh(.42,.45))
add(7.9,wh(1.2,.15));add(9.5,golpe(.5));add(12,pop(560));add(12.7,pop(680))
add(13.95,pop(420,.4));add(16.2,wh(.3,.3));add(17.9,golpe(.5))
for t in(21.3,25.4,30.5):add(t,wh(.25,.22))
add(24.1,pop(640));add(29.1,mal(.18));add(33,pop(760));add(33.05,bien(.12))
add(34.55,pop(420,.4));add(36.1,golpe(.6));add(38.25,pop(700));add(38.3,bien(.14))
a*=.55
import soundfile as sf
V=sys.argv[2];voz=np.zeros_like(a)
for k,t in enumerate((.3,4.95,7.3,9.45,14.1,16.2,20.2,25.35,30.5,34.6,38.25)):
    x,_=sf.read(f'{V}/l{k:02d}.wav');i=int(t*sr);voz[i:i+len(x)]+=x;print(k,t,round(t+len(x)/sr,2))
a=a+voz*1.25
a=np.tanh(a*1.1)*.82;w=wave.open(sys.argv[1],'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((a*32767).astype('<i2').tobytes())
