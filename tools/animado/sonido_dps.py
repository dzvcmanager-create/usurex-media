import numpy as np,wave,sys
sr=48000;D=17;a=np.zeros(sr*D);r=np.random.default_rng(5);T=lambda d:np.arange(int(sr*d))/sr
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
add(.15,wh(.3,.4));add(.25,golpe(.7))
for t in(1.0,1.6,2.2):add(t,aviso())
add(2.9,golpe(1));add(2.95,mal())
for t in(4.42,8.42,12.92):add(t,wh(.34,.6))
for t in(4.65,5.2,5.7):add(t,golpe(.7))
for t,f in((6,480),(6.4,540),(6.8,610)):add(t,pop(f))
add(8.65,golpe(.8));add(9.25,golpe(.8));add(9.65,golpe(.6));add(9.8,wh(.25,.35))
for k,t in enumerate((10.12,10.34,10.56,10.85,11.1)):add(t,pop(620+70*k,.26))
add(11.45,bien())
add(13.15,golpe(.9));add(13.9,golpe(.7));add(14.3,golpe(1));add(14.75,pop(700));add(14.8,bien(.16))
a=np.tanh(a*1.1)*.82;w=wave.open(sys.argv[1],'wb');w.setnchannels(1);w.setsampwidth(2);w.setframerate(sr);w.writeframes((a*32767).astype('<i2').tobytes())
