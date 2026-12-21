"""Tragicomedia de fin de año v3: arma las voces por grupo y escribe animo3_datos.js.
Quien: B Billy (clon + EQ), R REX (diablo), V Viejito Pascuero (Lorenzo grave), A extraterrestre (Catalina + efecto espacial)."""
import soundfile as sf, numpy as np, json, subprocess
PICK={'r6':'r6_burl','r11a':'r11a_indi','r11b':'../animo4/r11b_indi','r11c':'r11c_expl','r11d':'r11d_expl','r13':'../animo4/r13_burl','r15':'r15_expl'}
SR=48000;EQ=open('voz/pc/eq_billy_clon.txt').read().strip()
def trozo(n,quien):
    f=f'voz/animo3/{PICK.get(n,n)}.wav'
    af='highpass=f=80,silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse'
    if quien=='B':af+=',silenceremove=stop_periods=-1:stop_duration=0.35:stop_threshold=-42dB,atempo=1.05,'+EQ
    elif quien=='V':af+=',equalizer=f=180:t=q:w=1:g=3,equalizer=f=3200:t=q:w=1.2:g=-2,lowpass=f=9000'
    elif quien=='A':af+=',aphaser=in_gain=0.7:out_gain=0.9:delay=2.5:decay=0.45:speed=0.6,highpass=f=160'
    else:af+=',loudnorm=I=-16:TP=-2:LRA=7'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af',af,'-ar','48000','-ac','1','/tmp/_t.wav'],check=True)
    y=sf.read('/tmp/_t.wav')[0];y=y if y.ndim==1 else y.mean(1)
    if quien=='A':tt=np.arange(len(y))/SR;y=y*(.78+.22*np.sin(2*np.pi*31*tt))  # anillo suave: voz «espacial»
    if n=='v10':y=y[:int(len(y)*.72)];y[-int(SR*.03):]*=np.linspace(1,0,int(SR*.03))  # «¡Feliz Año Nue…»: lo corta el scratch
    return y
G=[('g1','B','n1',1.3),
   ('g2','V','v2',.45),('g3','V','v3',.4),('g4','V','v4',.35),
   ('g5','A','a5a',1.5),('g6','A','a5b',.5),
   ('g7','R','r6',.3),
   ('g8','B','b7',.5),('g9','V','v8',.45),('g10','B','b9',.5),
   ('g11','V','v10',2.0),                    # antes: fuegos artificiales
   ('g12','R','r11a',1.0),                   # scratch + silencio antes del «¡Alto!»
   ('g13','R','r11b',.6),('g14','R','r11c',.5),('g15','R','r11d',.5),
   ('g16','A','a12',.7),
   ('g17','R','r13',.45),('g18','V','v14',.45),('g19','R','r15',.5),('g20','B','b15',.35)]
def env(y):e=np.array([np.sqrt(np.mean(y[k:k+1600]**2)) for k in range(0,len(y),1600)]);return [round(float(z),2) for z in np.clip(e/np.percentile(e,90),0,1)]
def frases(w,n):
    k=480;db=np.array([20*np.log10(np.sqrt(np.mean(w[i:i+k]**2))+1e-9) for i in range(0,len(w),k)]);on=np.where(db>-40)[0];runs=[];s=None
    for i in range(on[0],on[-1]):
        if db[i]<-40 and s is None:s=i
        if db[i]>=-40 and s is not None:runs.append((i-s,s,i));s=None
    return sorted(r[2]*k/SR for r in sorted(runs,reverse=True)[:n-1])
t=0;V=[];S=[];E={'R':[],'B':[],'V':[],'A':[]}
for gid,q,n,p in G:
    t+=p;w=trozo(n,q);sf.write(f'voz/animo3_{gid}.wav',w,SR,subtype='PCM_16')
    st=sorted(set([round(t,2)]+[round(t+x,2) for x in frases(w,4)]))
    E[q].append([round(t,3),env(w)]);V.append([round(t,2),round(t+len(w)/SR,2),q,gid]);S.append(st);t+=len(w)/SR
open('animo3_datos.js','w').write('const V='+json.dumps(V)+',S='+json.dumps(S)+',EN='+json.dumps(E['R'])+',EB='+json.dumps(E['B'])+',EV='+json.dumps(E['V'])+',EA='+json.dumps(E['A'])+',EM=[];')
print('duración',round(t,2));[print(v,s) for v,s in zip(V,S)]
