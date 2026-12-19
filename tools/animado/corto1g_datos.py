"""Tiempos del creativo corto 1 «¿Precio? y desaparecen» (Sitio Express). Escribe corto1g_datos.js (V, S, EN, EB)."""
import soundfile as sf, numpy as np, json
# (id, quién, archivo, n.º de frases para sincronizar, pausa antes)
G=[('rx','R','voz/corto1_rex_nosigas.wav',1,.12),('c1','B','voz/corto1_billy_c1.wav',1,.3),('c2','B','voz/corto1_billy_c2.wav',2,.3),('c3','B','voz/corto1_billy_c3.wav',3,.15),
   ('c4','B','voz/corto1_billy_c4.wav',2,.6),('c5','B','voz/corto1_billy_c5.wav',1,.15),('g8','B','voz/anuncio_billy_g8.wav',1,1.15),('ci','R','voz/anuncio_rex_cierre.wav',2,.25)]
def frases(y,n):
    if n==1:return [0.0]
    k=480;db=np.array([20*np.log10(np.sqrt(np.mean(y[i:i+k]**2))+1e-9) for i in range(0,len(y),k)]);on=np.where(db>-40)[0]
    runs=[];s=None
    for i in range(on[0],on[-1]):
        if db[i]<-40 and s is None:s=i
        if db[i]>=-40 and s is not None:runs.append((i-s,s,i));s=None
    runs=sorted(runs,reverse=True)[:n-1]
    if len(runs)<n-1:return [j*len(y)/48000/n for j in range(n)]
    return [0.0]+sorted(r[2]*k/48000 for r in runs)
def env(y):e=np.array([np.sqrt(np.mean(y[k:k+1600]**2)) for k in range(0,len(y),1600)]);return [round(float(z),2) for z in np.clip(e/np.percentile(e,90),0,1)]
t=0;V=[];S=[];EN=[];EB=[]
for k,q,f,n,p in G:
    t+=p;y,_=sf.read(f);y=y if y.ndim==1 else y.mean(1);d=len(y)/48000
    (EN if q=='R' else EB).append([round(t,3),env(y)]);V.append([round(t,2),round(t+d,2),q,k]);S.append([round(t+x,2) for x in frases(y,n)]);t+=d
open('corto1g_datos.js','w').write('const V='+json.dumps(V)+',S='+json.dumps(S)+',EN='+json.dumps(EN)+',EB='+json.dumps(EB)+';')
print('duración',round(t,2));[print(v,s) for v,s in zip(V,S)]
