"""Video 24-dic «El Viejito Pascuero siguió de largo»: arma las voces de REX (voz diablo clonada, trozos) y escribe v24_datos.js (V, S, EN, EB)."""
import soundfile as sf, numpy as np, json, subprocess
SR=48000
def trozo(n):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'voz/v24/{n}.wav','-af','highpass=f=80,silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,loudnorm=I=-16:TP=-2:LRA=7','-ar','48000','-ac','1','/tmp/_t.wav'],check=True)
    return sf.read('/tmp/_t.wav')[0]
# grupo: (id, [(trozo, pausa antes dentro del grupo)], pausa antes del grupo)
G=[('g1',[('a1_expl',0),('a2_burl',.12),('a3_burl',.35)],.2),
   ('g2',[('b2_expl',0),('b3_burl',.2),('b4_expl',.05)],.45),
   ('g3',[('d1_burl',0),('d2_indi',.1),('d3a_indi',.25)],.4),
   ('g4',[('d4_indi',0),('d5_indi',.25),('d6_indi',.2)],.35),
   ('g5',[('p1_indi',0),('p2a_expl',.35),('p3_expl',.45),('p4_expl',.05),('p5a_expl',.45),('p6_expl',.05)],.45),
   ('g6',[('k1_burl',0),('k2_burl',.3),('k3_burl',.45),('k4_expl',.05)],.5),
   ('ci',[('CIERRE',0)],.4)]
def env(y):e=np.array([np.sqrt(np.mean(y[k:k+1600]**2)) for k in range(0,len(y),1600)]);return [round(float(z),2) for z in np.clip(e/np.percentile(e,90),0,1)]
t=0;V=[];S=[];EN=[]
for gid,ts,p in G:
    t+=p;buf=[];st=[];c=0
    for n,q in ts:
        y=sf.read('voz/rex_diablo_cierre.wav')[0] if n=='CIERRE' else trozo(n)
        y=y if y.ndim==1 else y.mean(1)
        buf.append(np.zeros(int(SR*q)));c+=q;st.append(round(t+c,2));buf.append(y);c+=len(y)/SR
    w=np.concatenate(buf);sf.write(f'voz/v24_{gid}.wav',w,SR,subtype='PCM_16')
    if gid=='ci':  # el cierre real tiene dos frases: «Y por favor» / «deja de cagarla»
        k=480;db=np.array([20*np.log10(np.sqrt(np.mean(w[i:i+k]**2))+1e-9) for i in range(0,len(w),k)]);on=np.where(db>-40)[0]
        runs=[];s=None
        for i in range(on[0],on[-1]):
            if db[i]<-40 and s is None:s=i
            if db[i]>=-40 and s is not None:runs.append((i-s,s,i));s=None
        st=[round(t,2),round(t+max(runs)[2]*k/SR,2)]
    EN.append([round(t,3),env(w)]);V.append([round(t,2),round(t+len(w)/SR,2),'R',gid]);S.append(st);t+=len(w)/SR
open('v24_datos.js','w').write('const V='+json.dumps(V)+',S='+json.dumps(S)+',EN='+json.dumps(EN)+',EB=[];')
print('duración',round(t,2));[print(v,s) for v,s in zip(V,S)]
