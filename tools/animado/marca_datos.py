"""Video «Diferenciador de marca» (Billy + REX + emprendedora). Arma las voces por grupo y escribe marca_datos.js (V, S, EN=REX, EB=Billy, EM=emprendedora)."""
import soundfile as sf, numpy as np, json, subprocess
SR=48000;EQ=open('voz/pc/eq_billy.txt').read().strip()
def trozo(n,quien):
    f='voz/rex_diablo_cierre.wav' if n=='CIERRE' else f'voz/marca/{n}.wav'
    af='highpass=f=80,silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse'
    if quien=='B':af+=',silenceremove=stop_periods=-1:stop_duration=0.35:stop_threshold=-42dB,atempo=1.08,'+EQ
    else:af+=',loudnorm=I=-16:TP=-2:LRA=7'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af',af,'-ar','48000','-ac','1','/tmp/_t.wav'],check=True)
    y=sf.read('/tmp/_t.wav')[0];return y if y.ndim==1 else y.mean(1)
G=[('e1','E',[('e1_b',0),('e2_b',.25)],.15),
   ('r1','R',[('r1b_burl',0),('r2_burl',.3)],.35),
   ('b1','B',[('b1',0)],.35),
   ('b2','B',[('b2b',0),('b3a',.35)],.4),
   ('r2','R',[('r3_expl',0)],.2),
   ('b3','B',[('b4',0)],.35),
   ('b4','B',[('b5',0)],.4),
   ('r3','R',[('r4b_indi',0),('r5_indi',.05),('r6_indi',.25)],.35),
   ('e2','E',[('e3_b',0),('e4_b',.2)],.45),
   ('b5','B',[('b6b',0),('b7a',.3)],.45),
   ('ci','R',[('CIERRE',0)],.4)]
def env(y):e=np.array([np.sqrt(np.mean(y[k:k+1600]**2)) for k in range(0,len(y),1600)]);return [round(float(z),2) for z in np.clip(e/np.percentile(e,90),0,1)]
def frases(w,n):
    k=480;db=np.array([20*np.log10(np.sqrt(np.mean(w[i:i+k]**2))+1e-9) for i in range(0,len(w),k)]);on=np.where(db>-40)[0];runs=[];s=None
    for i in range(on[0],on[-1]):
        if db[i]<-40 and s is None:s=i
        if db[i]>=-40 and s is not None:runs.append((i-s,s,i));s=None
    return sorted(r[2]*k/SR for r in sorted(runs,reverse=True)[:n-1])
t=0;V=[];S=[];EN=[];EB=[];EM=[]
for gid,q,ts,p in G:
    t+=p;buf=[];st=[];c=0
    for n,gap in ts:
        y=trozo(n,q);buf.append(np.zeros(int(SR*gap)));c+=gap;st.append(round(t+c,2));buf.append(y);c+=len(y)/SR
    w=np.concatenate(buf);sf.write(f'voz/marca_{gid}.wav',w,SR,subtype='PCM_16')
    if q=='B':st+= [round(t+x,2) for x in frases(w,3)]  # cortes internos de Billy (frases dentro de un trozo)
    if gid=='ci':st=[round(t,2)]+[round(t+x,2) for x in frases(w,2)]
    {'R':EN,'B':EB,'E':EM}[q].append([round(t,3),env(w)]);V.append([round(t,2),round(t+len(w)/SR,2),q,gid]);S.append(sorted(set(st)));t+=len(w)/SR
open('marca_datos.js','w').write('const V='+json.dumps(V)+',S='+json.dumps(S)+',EN='+json.dumps(EN)+',EB='+json.dumps(EB)+',EM='+json.dumps(EM)+';')
print('duración',round(t,2));[print(v,s) for v,s in zip(V,S)]
