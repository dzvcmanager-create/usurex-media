"""Tiempos del Anuncio Ganador Sitio Express. Uso: anuncio_datos.py [corto]
Lee las voces de voz/; si falta una de Billy usa una duración estimada (video mudo para revisar imagen).
Escribe anuncio_datos.js con V (inicio, fin, quién), S (inicio de cada frase dentro de cada voz), EN/EB (boca REX/Billy)."""
import soundfile as sf, numpy as np, json, sys, os
LARGO=[('g1','B',3.0,[0,.32,.72],.1),('g2','B',4.3,[0,.62],.18),('rx','R',0,[0],.15),('g4','B',2.6,[0,.45],.2),('rm','R',0,[0],.25),
 ('g5a','B',2.8,[0,.25,.5,.75],3.67),('g5b','B',4.5,[0,.22,.44,.66,.84],.12),('g6','B',3.6,[0,.55],.3),('g6b','B',3.0,[0],.15),('g7','B',3.0,[0,.45],.5),('g8','B',1.8,[0],.2),('ci','R',0,[0,.43],.25)]
# vitrina: 6 sitios x 1 s desde que REX dice 'Mira esto' (pausa de 3,67 s antes de g5a)
CORTO=[('g1','B',3.0,[0,.32,.72],.1),('g4','B',2.6,[0,.45],.2),('g6','B',3.6,[0,.55],.2),('g5b','B',4.5,[0,.22,.44,.66,.84],.15),('g8','B',1.8,[0],.2),('ci','R',0,[0,.43],.3)]
# la pausa de g6 y g7 (1,1 y 1,0 s) deja tiempo para leer pierdes/ganas y la oferta antes de seguir
ARCH={'rx':'voz/anuncio_rex_agita.wav','rm':'voz/anuncio_rex_mira.wav','ci':'voz/anuncio_rex_cierre.wav'}
def frases(y,n,prop):
    """inicio de n frases: los n-1 silencios más largos dentro de la voz; si no hay, proporcional"""
    if n==1:return [0.0]
    k=480;db=np.array([20*np.log10(np.sqrt(np.mean(y[i:i+k]**2))+1e-9) for i in range(0,len(y),k)]);on=np.where(db>-40)[0]
    runs=[];s=None
    for i in range(on[0],on[-1]):
        if db[i]<-40 and s is None:s=i
        if db[i]>=-40 and s is not None:runs.append((i-s,s,i));s=None
    runs=sorted(runs,reverse=True)[:n-1]
    if len(runs)<n-1 or min(r[0] for r in runs)<12:return [p*len(y)/48000 for p in prop]
    return [0.0]+sorted(r[2]*k/48000 for r in runs)
def env(y):e=np.array([np.sqrt(np.mean(y[k:k+1600]**2)) for k in range(0,len(y),1600)]);return [round(float(z),2) for z in np.clip(e/np.percentile(e,90),0,1)]
corto='corto' in sys.argv;G=CORTO if corto else LARGO;t=0;V=[];S=[];EN=[];EB=[];falta=[]
for i,(k,q,est,prop,p) in enumerate(G):
    f=ARCH.get(k,f'voz/anuncio_billy_{k}.wav');t+=p
    if os.path.exists(f):
        y,_=sf.read(f);y=y if y.ndim==1 else y.mean(1);d=len(y)/48000;st=frases(y,len(prop),prop);(EN if q=='R' else EB).append([round(t,3),env(y)])
    else:d=est;st=[x*d for x in prop];falta.append(k)
    V.append([round(t,2),round(t+d,2),q,k]);S.append([round(t+x,2) for x in st]);t+=d
open('anuncio_corto_datos.js' if corto else 'anuncio_datos.js','w').write('const V='+json.dumps(V)+',S='+json.dumps(S)+',EN='+json.dumps(EN)+',EB='+json.dumps(EB)+';')
print('duración voz',round(t,2),'| faltan voces de Billy:',falta)
