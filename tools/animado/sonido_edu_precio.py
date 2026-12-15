import numpy as np,wave,sys
sr=48000;D=25.6;a=np.zeros(int(sr*D));r=np.random.default_rng(5);T=lambda d:np.arange(int(sr*d))/sr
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
# tiempos de edu_precio.html
add(.35,golpe(.6));add(.7,wh(.3,.35));add(.95,pop(620))
for t in(4.3,10.4,15.6,21):add(t-.4,wh(.42,.45))
add(5.2,wh(1.2,.18));add(6.8,golpe(.6));add(7.3,pop(560));add(7.6,pop(680))
add(10.8,wh(.3,.35));add(11.3,golpe(.6));add(11.9,mal(.2))
for t in(16.2,17.3,18.4):add(t,wh(.25,.22))
add(16.78,pop(640));add(17.88,mal(.2));add(18.98,pop(760));add(19.05,bien(.12))
add(21.4,golpe(.7));add(22.1,pop(700));add(22.2,bien(.16))
a=np.tanh(a*1.1)*.82;w=wave.open(sys.argv[1],'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((a*32767).astype('<i2').tobytes())
