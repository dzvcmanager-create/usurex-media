"""Banda sonora de «Una tragicomedia chilena» con instrumentos reales grabados (VSCO 2 Community Edition, CC0).
Se amarra a los tiempos de animo3_datos.js. Uso: musica_animo3.py salida.wav"""
import numpy as np, soundfile as sf, glob, re, json, sys, os
from scipy.signal import fftconvolve, butter, sosfilt
VS='/home/claude/sgossner/vsco-2-ce/'
SR=48000
js=open('animo3_datos.js').read()
V=json.loads(re.search(r'const V=(.*?),S=',js).group(1));S=json.loads(re.search(r',S=(.*?),EN=',js).group(1))
I={x[3]:i for i,x in enumerate(V)};v=lambda k:V[I[k]][0];f=lambda k:V[I[k]][1];s=lambda k,j=0:(S[I[k]]+[v(k)+j]*5)[j]
D=V[-1][1]+2.0;N=int(SR*D)
NOTAS={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def midi(n):
    m=re.match(r'([A-G])(#|b)?(-?\d)',n);return 12*(int(m.group(3))+1)+NOTAS[m.group(1)]+(1 if m.group(2)=='#' else -1 if m.group(2)=='b' else 0)
# ---------- instrumentos ----------
INST={
 'vsolo':('Strings/Solo Violin/Arco Vib/*.wav',r'_([A-G]#?\d)_(p|f)\.wav',{'p':0,'f':1}),
 'vln':('Strings/Violin Section/susVib/*.wav',r'_([A-G]#?\d)_v(\d)',None),
 'vla':('Strings/Viola Section/susvib/*.wav',r'_([A-G]#?\d)_v(\d)',None),
 'vc':('Strings/Cello Section/susvib/*.wav',r'_([A-G]#?\d)_v(\d)',None),
 'vpz':('Strings/Violin Section/Pizz/*.wav',r'_([A-G]#?\d)_v(\d)',None),
 'cpz':('Strings/Cello Section/pizzT/*.wav',r'_([A-G]#?\d)_v(\d)',None),
 'bpz':('Strings/Solo Contrabass/Pizz/*.wav',r'_([A-G]#?\d)_v(\d)',None),
 'harp':('Strings/Harp/*.wav',r'_([A-G]#?\d)_(mp|mf|f)\.wav',{'mp':0,'mf':1,'f':2}),
 'glk':('Percussion/Glock/*.wav',r'_([A-G]#?\d)\.wav',None),
 'fag':('Woodwinds/Bassoon/stac/*.wav',r'_([A-G]#?\d)_v(\d)',None),
 'cla':('Woodwinds/Clarinet/susLong/*.wav',r'_([A-G]#?\d)_v(\d)',None),
 'flu':('Woodwinds/Flute/susvib/*.wav',r'_([A-G]#?\d)_v(\d)',None),
 'tbn':('Brass/OldTrombone/Fall/*.wav',r'_Fall_([A-G]#?\d)_',None),
}
CACHE={}
def carga(fn):
    if fn not in CACHE:
        y,sr=sf.read(fn,dtype='float32')
        if y.ndim==1:y=np.stack([y,y],1)
        a=np.argmax(np.abs(y).max(1)>0.01*np.abs(y).max());y=y[max(0,a-int(sr*.004)):]  # quita el silencio inicial
        CACHE[fn]=(y/max(1e-6,np.abs(y).max()),sr)
    return CACHE[fn]
BANCO={}
for k,(pat,rx,vm) in INST.items():
    d={}
    for fn in glob.glob(VS+pat):
        m=re.search(rx,os.path.basename(fn))
        if not m:continue
        nt=midi(m.group(1));vl=(vm[m.group(2)] if vm else int(m.group(2))) if m.lastindex and m.lastindex>1 else 1
        d.setdefault(nt,{}).setdefault(vl,[]).append(fn)
    BANCO[k]=d
# piano: índice -> tecla (000=21, de 2 en 2), 3 dinámicas
BANCO['pno']={}
for fn in glob.glob(VS+'Keys/Upright Piano/Player_dyn*_rr1_*.wav'):
    m=re.search(r'dyn(\d)_rr1_(\d+)\.wav',fn);BANCO['pno'].setdefault(21+int(m.group(2)),{}).setdefault(int(m.group(1)),[]).append(fn)
for k in BANCO:print(k,len(BANCO[k]),'notas',end=' | ')
print()
SUST={'vsolo','vln','vla','vc','cla','flu'}
L=np.zeros((N,2),dtype=np.float32)
rng=np.random.default_rng(7)
def nota(ins,t,n,dur,vel=.7,pan=0.,rel=None,att=None):
    """toca una nota real del banco: la más cercana, afinada al tono pedido"""
    if isinstance(n,str):n=midi(n)
    b=BANCO[ins];base=min(b,key=lambda x:(abs(x-n),x));capas=sorted(b[base]);cv=capas[min(len(capas)-1,int(vel*len(capas)))];fn=b[base][cv][rng.integers(len(b[base][cv]))]
    y,sr=carga(fn);r=2**((n-base)/12)*sr/SR
    sus=ins in SUST;rel=rel if rel is not None else (.45 if sus else .6);att=att if att is not None else (.06 if sus else .0)
    largo=int((dur+rel)*SR);idx=np.arange(largo)*r;idx=idx[idx<len(y)-1]
    if len(idx)<10:return
    i0=idx.astype(int);fr=(idx-i0)[:,None];z=y[i0]*(1-fr)+y[i0+1]*fr
    env=np.ones(len(z),dtype=np.float32);na=int(att*SR)
    if na>1:env[:na]=np.linspace(0,1,na)
    nd=int(dur*SR)
    if nd<len(z):env[nd:]*=np.exp(-np.arange(len(z)-nd)/SR/(rel/3.5))
    z=z*env[:,None]*vel
    g=np.array([np.sqrt((1-pan)/2),np.sqrt((1+pan)/2)])*1.414
    i=int(t*SR);m=min(len(z),N-i)
    if m>0 and i>=0:L[i:i+m]+=z[:m]*g
def acorde(ins,t,ns,dur,vel=.6,pan=0.,**k):
    for j,n in enumerate(ns):nota(ins,t,n,dur,vel,pan+(j-(len(ns)-1)/2)*.12,**k)
def arpegio(ins,t,ns,paso,vel=.6,pan=0.,dur=None,**k):
    for j,n in enumerate(ns):nota(ins,t+j*paso,n,dur or paso*1.6,vel,pan,**k)
def suelta(fn,t,g=1.,pan=0.,r=1.):
    y,sr=carga(VS+fn);y=y[::1] if r==1 else y[(np.arange(int(len(y)/r))*r).astype(int)]
    if sr!=SR:idx=np.arange(int(len(y)*SR/sr))*sr/SR;y=y[idx.astype(int)]
    i=int(t*SR);m=min(len(y),N-i);gg=np.array([np.sqrt((1-pan)/2),np.sqrt((1+pan)/2)])*1.414
    if m>0:L[i:i+m]+=y[:m]*g*gg
TIMP_H='Percussion/Timpani/Timpani1_Hit_v3_rr1_Sum.wav';TIMP_H2='Percussion/Timpani/Timpani2_Hit_v4_rr1_Sum.wav';TIMP_R='Percussion/Timpani/Rolls/Timpani1_Roll_v5_rr1_Sum.wav'
BD='Percussion/BDrumNewhit_v6_rr1_Sum.wav';BELL='Percussion/BellTree_Stroke2_v1_Sum.wav'
GLUP='Miscellania Raw/Misc 2/glock_glisses/glock_fx_up_pentatonic_med_01.wav';GLDN='Miscellania Raw/Misc 2/glock_glisses/glock_fx_down_pentatonic_med_01.wav'
Dm=['D3','F3','A3'];Bb=['D3','F3','Bb3'];Gm=['D3','G3','Bb3'];A7=['C#3','E3','A3']
# ======== ACTO 1 · LA TRAGEDIA (re menor, violín melodramático) ========
suelta(TIMP_H,0.0,.9);suelta(BD,0.0,.6)
acorde('vc',0,['D2','A2'],1.4,.95,att=.0,rel=.8);acorde('vla',0,['D3','F3','A3'],1.4,.85,att=.0,rel=.8);acorde('vln',0,['D4','F4','A4','D5'],1.2,.8,att=.0,rel=.9)
bt=60/84;t0=0.35
for j,(ch,b) in enumerate([(Dm,'D2'),(Bb,'Bb1'),(Gm,'G1'),(A7,'A1')]):
    tt=t0+j*4*bt;acorde('vla',tt,ch,4*bt,.42,att=.35,rel=.9);nota('vc',tt,b,4*bt,.5,-.2,att=.3,rel=.9)
mel=[('A4',2),('D5',1),('E5',1),('F5',3),('E5',1),('D5',1.5),('Bb4',.5),('D5',1),('G4',1),('C#5',2),('E5',1),('A4',1)]
tt=t0+bt*.5
for n,b in mel:
    if tt>f('g3')-.35:break
    nota('vsolo',tt,n,b*bt*1.02,.62,.18,att=.08,rel=.5);tt+=b*bt
suelta(TIMP_H2,s('g2',3)+.05,.45)  # «a honorarios»
nota('tbn',f('g3')-.05,'A#2',1.6,.9,.1,rel=.6);nota('tbn',f('g3')+.0,'F2',1.6,.5,-.1,rel=.6)  # womp womp
# renos de delivery: fagot y pizzicato apurados
bt2=60/160;t4=v('g4')
for j,n in enumerate(['D3','E3','F3','G3','A3','G3','F3','E3','D3','F3','A3','D4']):
    nota('fag',t4+j*bt2*.5,n,bt2*.45,.75,.25);nota('bpz',t4+j*bt2*.5,['D2','A1'][j%2],bt2*.5,.7,-.2) if j%2==0 else None
nota('vpz',f('g4')+.05,'D5',.3,.8,.3);nota('vpz',f('g4')+.18,'A4',.3,.8,-.3)
# ======== ACTO 2 · EL EXTRATERRESTRE ========
p=v('g5')-1.45
for j,n in enumerate(['C4','D4','E4','F#4','G#4','A#4','C5','D5','E5','F#5','G#5','A#5','C6']):nota('harp',p+.1+j*.07,n,1.5,.55,-.3+j*.05)
suelta(GLUP,p+.95,.35,.2);acorde('vln',p+.2,['E5','B5'],2.4,.25,att=.8,rel=1.)
a5=v('g5');[suelta(TIMP_H,a5+k*.32,.55) or nota('vc',a5+k*.32,n,.28 if k<2 else 1.2,.85,att=.0,rel=.4) for k,n in enumerate(['D2','D2','G#1'])]
nota('bpz',a5+.64,'G#1',.8,.9)
# quejas: pizzicato «sigiloso» en la menor
b6=v('g6');d6=f('g6')-b6;bt3=60/116;k=0;tt=b6+.1
while tt<b6+d6*.7:
    nota('cpz',tt,['A2','E2'][k%2],bt3,.75,-.2)
    if k%2==1:nota('vpz',tt,['C5','B4','A4','G#4'][(k//2)%4],bt3*.5,.6,.25)
    if k%4==3:nota('vpz',tt+bt3*.5,'E5',bt3*.4,.5,.3)
    tt+=bt3;k+=1
for j,n in enumerate(['A3','G#3','G3','F#3','F3']):nota('fag',b6+d6*.72+.2+j*.16,n,.15 if j<4 else .6,.75,.1)  # «chuta… mejor me devuelvo»
# ======== REX entra: orquesta heroica en re mayor ========
a7=v('g7');suelta(TIMP_H,a7-.12,.8);suelta(BD,a7-.12,.5)
acorde('vln',a7-.12,['D4','F#4','A4','D5'],.9,.85,att=.0,rel=.6);acorde('vc',a7-.12,['D2','A2'],.9,.9,att=.0,rel=.6)
bt4=60/132;tt=a7+.7;k=0
while tt<f('g7')-.2:
    nota('cpz',tt,['D2','A2','D2','F#2'][k%4],bt4,.6,-.2);nota('vpz',tt+bt4*.5,['F#4','A4','D5','A4'][k%4],bt4*.4,.45,.25);tt+=bt4;k+=1
hd=s('g7',3)+.3;suelta(TIMP_H2,hd,.6);acorde('vln',hd,['D5','F#5','A5'],1.0,.6,att=.02,rel=.7)
# ======== CORAZÓN (re mayor, piano y cuerdas) ========
PROG=[(['D3','A3','D4','F#4'],'D2'),(['C#3','A3','C#4','E4'],'A1'),(['B2','F#3','B3','D4'],'B1'),(['G2','D3','G3','B3'],'G1')]
bt5=60/76;t8=v('g8')-.15
def piano_arp(tt,ch,beats,vel=.45):
    pat=[ch[0],ch[1],ch[2],ch[3],ch[2],ch[1],ch[2],ch[3]]
    for j in range(int(beats*2)):nota('pno',tt+j*bt5/2,pat[j%8],bt5*1.2,vel,-.1+(j%4)*.07)
k=0;tt=t8;fin_cor=f('g9')+.2
while tt<fin_cor:
    ch,b=PROG[k%4];piano_arp(tt,ch,4,.42+.06*(k>=2));nota('vc',tt,b,4*bt5,.4+.1*(k>=2),-.25,att=.4,rel=1.)
    if tt>s('g8',3)-.3:acorde('vla',tt,ch[1:],4*bt5,.35,att=.5,rel=1.)
    if tt>v('g9')-.5:acorde('vln',tt,[c.replace('3','5').replace('4','5') for c in ch[2:]],4*bt5,.3,.15,att=.6,rel=1.)
    tt+=4*bt5;k+=1
# melodía cálida del amanecer (clarinete)
tt=v('g9')+.2
for n,b in [('F#4',1.5),('E4',.5),('D4',1),('E4',1),('F#4',2),('A4',2)]:
    if tt>f('g9'):break
    nota('cla',tt,n,b*bt5,.5,.2,att=.1);tt+=b*bt5
# *4141: piano suave, respetuoso
t10=v('g10')-.1;k=0;tt=t10
for ch in [['G2','D3','G3','B3'],['F#2','D3','F#3','A3'],['E2','B2','E3','G3'],['A2','E3','A3','C#4']]:
    if tt>f('g10')+.4:break
    acorde('pno',tt,ch,4*bt5,.3);nota('vc',tt,ch[0],4*bt5,.25,-.2,att=.6,rel=1.2);tt+=4*bt5
# ======== FIESTA → SCRATCH ========
FW0=f('g10')+.6;SCR=f('g11')+.02
suelta(GLUP,FW0-.35,.55,.3);suelta(TIMP_R,FW0-.4,.5)
bt6=60/150;tt=FW0-.2;k=0
while tt<SCR:
    ch=[['D4','F#4','A4'],['G4','B4','D5'],['A4','C#5','E5'],['D4','F#4','A4']][(k//2)%4]
    acorde('pno',tt+bt6*.5,ch,bt6*.4,.6);nota('bpz',tt,['D2','G1','A1','D2'][(k//2)%4],bt6,.8);nota('glk',tt,['D6','F#6','A6','D7'][k%4],.4,.5,.3);tt+=bt6;k+=1
acorde('vln',FW0-.2,['D5','F#5','A5'],SCR-FW0+.4,.55,att=.15,rel=.05)
# el scratch frena la música como un tocadiscos (desacelera hasta cero)
i0=int(SCR*SR);n2=int(.5*SR);seg=L[i0:i0+n2].copy()
vel=np.linspace(1,0,n2)**1.6;pos=np.cumsum(vel)-vel[0]
frena=seg[np.clip(pos.astype(int),0,len(seg)-1)]*np.linspace(1,0,n2)[:,None]**.5
L[i0:]=0;L[i0:i0+n2]+=frena[:N-i0]*.9
# ======== ¡ALTO! y el momento de conciencia ========
a12=v('g12');suelta(TIMP_H,a12,1.0);suelta(BD,a12,.7);acorde('vc',a12,['D2','A2'],.9,1.,att=.0,rel=.5);acorde('vla',a12,['D3','D#3'],.9,.8,att=.0,rel=.5);acorde('vln',a12,['D4','D#4','A4'],.8,.8,att=.0,rel=.5)
z0=v('g13')-.35;z1=f('g15')+.6;tt=z0
while tt<z1:nota('vc',tt,'D2',3.2,.32,-.15,att=1.2,rel=1.6);nota('vla',tt+1.6,'A2',3.2,.18,.15,att=1.2,rel=1.6) if tt+1.6<z1 else None;tt+=2.4
for t_,n in [(v('g13')+.2,'A4'),(v('g13')+1.5,'F4'),(v('g13')+2.7,'E4'),(v('g13')+3.9,'D4'),
             (v('g14')+.2,'Bb4'),(v('g14')+1.4,'A4'),(v('g14')+2.6,'G4'),(v('g14')+3.6,'F4')]:nota('pno',t_,n,1.6,.34,.05)
nota('vln',v('g14')+.3,'A5',f('g14')-v('g14'),.18,.3,att=1.,rel=1.2)
nota('vsolo',v('g15')+.3,'D5',2.4,.4,.15,att=.6,rel=.5);nota('vsolo',v('g15')+2.7,'C#5',f('g15')-v('g15')-2.0,.38,.15,att=.4,rel=1.2)
# chiste del extraterrestre: silencio y remate en pizzicato
nota('vpz',f('g16')+.08,'A4',.25,.85,.2);nota('vpz',f('g16')+.32,'D4',.4,.85,-.2);nota('fag',f('g16')+.32,'D2',.3,.7)
# ======== FINAL: luces, abrazo y «y tú tampoco» ========
a17=v('g17')-.25
for j,n in enumerate(['D4','E4','F#4','A4','B4','D5','E5','F#5','A5','B5','D6']):nota('harp',a17+j*.06,n,2.,.5,-.3+j*.06)
suelta(GLUP,a17+.4,.4,.25)
bt7=60/80;tt=a17+.3;k=0
FINAL=[(['D3','A3','D4','F#4'],'D2'),(['A2','E3','A3','C#4'],'A1'),(['B2','F#3','B3','D4'],'B1'),(['G2','D3','G3','B3'],'G1')]
while tt<v('g19')-.4:
    ch,b=FINAL[k%4];acorde('vla',tt,ch[1:],4*bt7,.32+.04*k,att=.5,rel=1.);nota('vc',tt,b,4*bt7,.38+.04*k,-.2,att=.4,rel=1.)
    for j in range(4):nota('glk',tt+j*bt7,[ch[3].replace('4','6').replace('3','6')][0],.6,.18,.35)
    if tt>v('g18')-.3:piano_arp(tt,ch,4,.38)
    tt+=4*bt7;k+=1
tt=v('g18')+.1
for n,b in [('A4',1),('F#4',1),('G4',1),('A4',1),('B4',2),('A4',2)]:
    if tt>f('g18'):break
    nota('flu',tt,n,b*bt7,.42,.2,att=.12);tt+=b*bt7
# clímax con toda la orquesta
a19=v('g19')-.35;suelta(TIMP_R,a19-.2,.45);bt8=60/84;tt=a19;k=0
CLX=[(['G2','D3','G3','B3'],'G1',['B5','D6']),(['A2','E3','A3','C#4'],'A1',['C#6','E6']),(['B2','F#3','B3','D4'],'B1',['D6','F#6']),(['G2','D3','G3','B3'],'G1',['D6','G6'])]
while tt<s('g19',2)-.1:
    ch,b,top=CLX[k%4];acorde('vln',tt,[c.replace('3','4') for c in ch[1:]],3*bt8,.5,att=.25,rel=.8);acorde('vla',tt,ch[1:],3*bt8,.45,att=.25,rel=.8);nota('vc',tt,b,3*bt8,.55,-.2,att=.2,rel=.8)
    piano_arp(tt,ch,3,.42);nota('vsolo',tt,top[0].replace('5','5').replace('6','5'),3*bt8,.45,.2,att=.15,rel=.6);tt+=3*bt8;k+=1
hit=s('g19',2);suelta(TIMP_H,hit,.85);suelta(BD,hit,.5);suelta(BELL,hit+.05,.4,.3)
acorde('vln',hit,['D4','F#4','A4','D5','F#5'],D-hit-.6,.55,att=.05,rel=1.5);acorde('vla',hit,['D3','A3','D4'],D-hit-.6,.5,att=.05,rel=1.5);acorde('vc',hit,['D2','A2'],D-hit-.6,.6,att=.05,rel=1.5)
acorde('pno',hit,['D3','A3','D4','F#4','A4'],2.5,.55)
for j,n in enumerate(['D5','F#5','A5','D6','F#6','A6']):nota('harp',hit+.2+j*.09,n,2.5,.45,-.3+j*.1)
for j in range(6):nota('glk',hit+1.0+j*.42,['A6','F#6','D6','A6','D7','A6'][j],.8,.25,.3)
# ---------- sala de concierto ----------
irn=int(SR*2.6);tt=np.arange(irn)/SR;ir=np.stack([rng.normal(size=irn),rng.normal(size=irn)],1)*np.exp(-tt*2.65)[:,None]
sos=butter(2,[180,7500],'band',fs=SR,output='sos');ir=sosfilt(sos,ir,axis=0);ir[:int(.012*SR)]=0;ir/=np.sqrt((ir**2).sum(0))*6
hum=np.stack([fftconvolve(L[:,c],ir[:,c])[:N] for c in range(2)],1)
M=L*.82+hum*.55
M=sosfilt(butter(1,35,'high',fs=SR,output='sos'),M,axis=0)
fade=int(1.2*SR);M[-fade:]*=np.linspace(1,0,fade)[:,None]
sf.write(sys.argv[1],(M/np.abs(M).max()*.9).astype(np.float32),SR,subtype='PCM_16');print('música ok',round(D,2),'s')
