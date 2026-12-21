"""Video de ánimo fin de año (Billy + REX). Arma las voces por grupo y escribe animo_datos.js."""
import soundfile as sf, numpy as np, json, subprocess
PICK={'r1':'r1_burl','r2':'r2_expl','r3':'r3_expl','r4':'r4_expl','r5':'r5_burl','r6':'r6_expl'}
SR=48000;EQ=open('voz/pc/eq_billy_clon.txt').read().strip()
def trozo(n,quien):
    f=f'voz/animo/{PICK.get(n,n)}.wav'
    af='highpass=f=80,silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse'
    if quien=='B':af+=',silenceremove=stop_periods=-1:stop_duration=0.35:stop_threshold=-42dB,atempo=1.06,'+EQ
    else:af+=',loudnorm=I=-16:TP=-2:LRA=7'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af',af,'-ar','48000','-ac','1','/tmp/_t.wav'],check=True)
    y=sf.read('/tmp/_t.wav')[0];return y if y.ndim==1 else y.mean(1)
G=[('g1','B',[('b1',0)],.6),
   ('g2','R',[('r1',0)],.35),
   ('g3','B',[('b2',0)],.55),
   ('g4','R',[('r2',0)],.45),
   ('g5','B',[('b3',0)],.55),
   ('g6','B',[('b4',0)],.5),
   ('g7','R',[('r5',0)],3.6),   # antes: 2,8 s de fuegos artificiales + scratch + silencio
   ('g8','R',[('r6',0)],.4),
   ('g9','R',[('r4',0)],.55),
   ('g10','R',[('r3',0)],.45)]
def env(y):e=np.array([np.sqrt(np.mean(y[k:k+1600]**2)) for k in range(0,len(y),1600)]);return [round(float(z),2) for z in np.clip(e/np.percentile(e,90),0,1)]
def frases(w,n):
    k=480;db=np.array([20*np.log10(np.sqrt(np.mean(w[i:i+k]**2))+1e-9) for i in range(0,len(w),k)]);on=np.where(db>-40)[0];runs=[];s=None
    for i in range(on[0],on[-1]):
        if db[i]<-40 and s is None:s=i
        if db[i]>=-40 and s is not None:runs.append((i-s,s,i));s=None
    return sorted(r[2]*k/SR for r in sorted(runs,reverse=True)[:n-1])
t=0;V=[];S=[];EN=[];EB=[];EM=[]
for gid,q,ts,p in G:
    t+=p;buf=[];st=[]
    for n,gap in ts:
        y=trozo(n,q);st.append(round(t,2));buf.append(y)
    w=np.concatenate(buf);sf.write(f'voz/animo_{gid}.wav',w,SR,subtype='PCM_16')
    st+=[round(t+x,2) for x in frases(w,4)]
    {'R':EN,'B':EB}[q].append([round(t,3),env(w)]);V.append([round(t,2),round(t+len(w)/SR,2),q,gid]);S.append(sorted(set(st)));t+=len(w)/SR
open('animo_datos.js','w').write('const V='+json.dumps(V)+',S='+json.dumps(S)+',EN='+json.dumps(EN)+',EB='+json.dumps(EB)+',EM='+json.dumps(EM)+';')
print('duración',round(t,2));[print(v,s) for v,s in zip(V,S)]
