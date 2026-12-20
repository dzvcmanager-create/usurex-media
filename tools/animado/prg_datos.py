"""Video 24-dic «El Viejito Pascuero siguió de largo»: arma las voces de REX (voz diablo clonada, trozos) y escribe prg_datos.js (V, S, EN, EB)."""
import soundfile as sf, numpy as np, json, subprocess
PICK={'q1_P':'q1_expl','q2_P':'q2_indi','q3_P':'q3_burl','q4_P':'q4_expl','q5_P':'q5_expl','q6_P':'q6_burl','q7_P':'q7_burl','q8_P':'q8_burl'}
SR=48000
def trozo(n):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'voz/prg/{n}.wav','-af','highpass=f=80,silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,loudnorm=I=-16:TP=-2:LRA=7','-ar','48000','-ac','1','/tmp/_t.wav'],check=True)
    return sf.read('/tmp/_t.wav')[0]
# grupo: (id, [(trozo, pausa antes dentro del grupo)], pausa antes del grupo)
G=[('g1',[('q1_P',0),('q2_P',.02),('q3_P',.15)],.15),
   ('g2',[('q4_P',0),('q5_P',.05),('q6_P',.45),('q7_P',.02)],.35),
   ('g3',[('q8_P',0)],.35),
   ('ci',[('CIERRE',0)],.3)]
def env(y):e=np.array([np.sqrt(np.mean(y[k:k+1600]**2)) for k in range(0,len(y),1600)]);return [round(float(z),2) for z in np.clip(e/np.percentile(e,90),0,1)]
t=0;V=[];S=[];EN=[]
for gid,ts,p in G:
    t+=p;buf=[];st=[];c=0
    for n,q in ts:
        y=sf.read('voz/rex_diablo_cierre.wav')[0] if n=='CIERRE' else trozo(PICK.get(n,n))
        y=y if y.ndim==1 else y.mean(1)
        buf.append(np.zeros(int(SR*q)));c+=q;st.append(round(t+c,2));buf.append(y);c+=len(y)/SR
    w=np.concatenate(buf);sf.write(f'voz/prg_{gid}.wav',w,SR,subtype='PCM_16')
    if gid=='ci':  # el cierre real tiene dos frases: «Y por favor» / «deja de cagarla»
        k=480;db=np.array([20*np.log10(np.sqrt(np.mean(w[i:i+k]**2))+1e-9) for i in range(0,len(w),k)]);on=np.where(db>-40)[0]
        runs=[];s=None
        for i in range(on[0],on[-1]):
            if db[i]<-40 and s is None:s=i
            if db[i]>=-40 and s is not None:runs.append((i-s,s,i));s=None
        st=[round(t,2),round(t+max(runs)[2]*k/SR,2)]
    EN.append([round(t,3),env(w)]);V.append([round(t,2),round(t+len(w)/SR,2),'R',gid]);S.append(st);t+=len(w)/SR
open('prg_datos.js','w').write('const V='+json.dumps(V)+',S='+json.dumps(S)+',EN='+json.dumps(EN)+',EB=[];')
print('duración',round(t,2));[print(v,s) for v,s in zip(V,S)]
