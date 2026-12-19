"""Video sábado «Tú carreteando, tu cliente comprándole a otro»: arma las voces de REX (voz diablo clonada, trozos) y escribe sab_datos.js (V, S, EN, EB)."""
import soundfile as sf, numpy as np, json, subprocess
PICK={'S4':'s4b_expl','S10':'s10b_burl','S13':'s13b_indi'}
SR=48000
def trozo(n):
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f'voz/sab/{n}.wav','-af','highpass=f=80,silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse,loudnorm=I=-16:TP=-2:LRA=7','-ar','48000','-ac','1','/tmp/_t.wav'],check=True)
    return sf.read('/tmp/_t.wav')[0]
# grupo: (id, [(trozo, pausa antes dentro del grupo)], pausa antes del grupo)
G=[('g1',[('s1_indi',0),('s2_burl',.15),('s3_expl',.35),('S4',.1)],.2),
   ('g2',[('s5_expl',0),('s6_indi',.15)],.45),
   ('g3',[('s7_expl',0),('s8_burl',.05),('s9_burl',.4),('S10',.05),('s11_indi',.4),('s12_burl',.05),('S13',.4),('s14_indi',.05)],.4),
   ('g4',[('s15_indi',0),('s16_burl',.3),('s17_burl',.4),('s18_burl',.05),('s19_expl',.05)],.45),
   ('ci',[('CIERRE',0)],.4)]
def env(y):e=np.array([np.sqrt(np.mean(y[k:k+1600]**2)) for k in range(0,len(y),1600)]);return [round(float(z),2) for z in np.clip(e/np.percentile(e,90),0,1)]
t=0;V=[];S=[];EN=[]
for gid,ts,p in G:
    t+=p;buf=[];st=[];c=0
    for n,q in ts:
        y=sf.read('voz/rex_diablo_cierre.wav')[0] if n=='CIERRE' else trozo(PICK.get(n,n))
        y=y if y.ndim==1 else y.mean(1)
        buf.append(np.zeros(int(SR*q)));c+=q;st.append(round(t+c,2));buf.append(y);c+=len(y)/SR
    w=np.concatenate(buf);sf.write(f'voz/sab_{gid}.wav',w,SR,subtype='PCM_16')
    if gid=='ci':  # el cierre real tiene dos frases: «Y por favor» / «deja de cagarla»
        k=480;db=np.array([20*np.log10(np.sqrt(np.mean(w[i:i+k]**2))+1e-9) for i in range(0,len(w),k)]);on=np.where(db>-40)[0]
        runs=[];s=None
        for i in range(on[0],on[-1]):
            if db[i]<-40 and s is None:s=i
            if db[i]>=-40 and s is not None:runs.append((i-s,s,i));s=None
        st=[round(t,2),round(t+max(runs)[2]*k/SR,2)]
    EN.append([round(t,3),env(w)]);V.append([round(t,2),round(t+len(w)/SR,2),'R',gid]);S.append(st);t+=len(w)/SR
open('sab_datos.js','w').write('const V='+json.dumps(V)+',S='+json.dumps(S)+',EN='+json.dumps(EN)+',EB=[];')
print('duración',round(t,2));[print(v,s) for v,s in zip(V,S)]
