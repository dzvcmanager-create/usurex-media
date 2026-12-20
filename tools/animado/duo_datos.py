"""Video de presentación Billy + REX. Arma las voces por grupo (Billy clonado con eq_billy_clon, REX diablo en frases completas, garabatos reales de Billy desde voz/garabatos/) y escribe duo_datos.js."""
import soundfile as sf, numpy as np, json, subprocess
SPL={'g4':4,'g11':2}  # cortes internos de frases largas de REX (para sincronizar textos)
PICK={'R1':'r1_burl','R2':'r2_burl','R3':'r3_expl','R4':'r4_burl','R5':'r5b_expl','R6':'r6_expl','R7':'r7_burl','R8':'r8_indi','R9':'r9e_burl','R10':'r10_burl','R11':'r11_burl','R12':'r12_indi','R13':'r13b_expl','b3':'nb3','b4':'nb4','R14':'r14_burl'}
SR=48000;EQ=open('voz/pc/eq_billy_clon.txt').read().strip()  # el clonador le quita agudos a Billy: esta EQ se los devuelve
def trozo(n,quien):
    f='voz/rex_diablo_cierre.wav' if n=='CIERRE' else (f'voz/garabatos/{n[2:]}.wav' if n.startswith('G:') else f'voz/duo/{PICK.get(n,n)}.wav')
    af='highpass=f=80,silenceremove=start_periods=1:start_threshold=-42dB,areverse,silenceremove=start_periods=1:start_threshold=-42dB,areverse'
    if quien=='B':af+=',silenceremove=stop_periods=-1:stop_duration=0.35:stop_threshold=-42dB,atempo=1.08,'+EQ
    else:af+=',loudnorm=I=-16:TP=-2:LRA=7'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af',af,'-ar','48000','-ac','1','/tmp/_t.wav'],check=True)
    y=sf.read('/tmp/_t.wav')[0];return y if y.ndim==1 else y.mean(1)
G=[('g1','B',[('nb1',0)],.1),
   ('g2','R',[('x1_burl',0)],.1),
   ('g3','B',[('nb2',0)],.3),
   ('g4','R',[('x2_burl',0)],.15),
   ('g5','B',[('b3',0)],.3),
   ('g6','R',[('x3_expl',0)],.15),
   ('g7','B',[('b4',0)],.35),
   ('g8','R',[('x4_indi',0),('G:weon2',.06)],.15),
   ('g9','B',[('nb5',0)],.35),
   ('g10','R',[('x5_indi',0),('G:por_la_chucha2',.12)],.15),
   ('g11','R',[('x6_burl',0)],.4),
   ('g12','B',[('nb6',0)],.2),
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
    w=np.concatenate(buf);sf.write(f'voz/duo_{gid}.wav',w,SR,subtype='PCM_16')
    if q=='B':st+= [round(t+x,2) for x in frases(w,3)]
    if gid in SPL:st+=[round(t+x,2) for x in frases(w,SPL[gid])]  # cortes internos de Billy (frases dentro de un trozo)
    if gid=='ci':st=[round(t,2)]+[round(t+x,2) for x in frases(w,2)]
    {'R':EN,'B':EB,'E':EM}[q].append([round(t,3),env(w)]);V.append([round(t,2),round(t+len(w)/SR,2),q,gid]);S.append(sorted(set(st)));t+=len(w)/SR
open('duo_datos.js','w').write('const V='+json.dumps(V)+',S='+json.dumps(S)+',EN='+json.dumps(EN)+',EB='+json.dumps(EB)+',EM='+json.dumps(EM)+';')
print('duración',round(t,2));[print(v,s) for v,s in zip(V,S)]
