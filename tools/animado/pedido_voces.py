"""Video 'El pedido robado': arma la línea de tiempo de voces, la pista de voces y pedido_datos.js (V, EN, EB)."""
import numpy as np, soundfile as sf, json, subprocess
# EQ de la voz de Billy: menos graves que saturan el parlante, más presencia y claridad
EQB='highpass=f=110:poles=2,equalizer=f=190:t=q:w=1.2:g=-4,bass=g=-2:f=260:w=0.7,equalizer=f=1200:t=q:w=1:g=2,equalizer=f=3300:t=q:w=1.2:g=5,treble=g=2:f=8000,acompressor=threshold=-20dB:ratio=3:attack=5:release=100:makeup=2,alimiter=limit=0.89'
SR=48000
# (archivo, quién, inicio en s)  R = REX, B = Billy
PISTA=[('voz/rex_pedido_gancho.wav','R',.55),('voz/billy_voz_f1.wav','B',4.35),('voz/billy_voz_f2.wav','B',10.95),
       ('voz/rex_pedido_remate.wav','R',15.55),('voz/billy_voz_f5.wav','B',18.3),('voz/billy_voz_f3.wav','B',25.5),
       ('voz/billy_voz_f4.wav','B',31.8),('voz/cierre00.wav','R',37.0)]
FIN=40.4
mix=np.zeros(int(SR*FIN));V=[];EN=[];EB=[]
for f,q,t in PISTA:
    if q=='B':
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',f,'-af',EQB,'-ar',str(SR),'-ac','1','_eq.wav'],check=True);f='_eq.wav'
    y,sr=sf.read(f,dtype='float32');assert sr==SR,f;y=y if y.ndim==1 else y.mean(1)
    if q=='B': y=y/(np.sqrt(np.mean(y[np.abs(y)>.02]**2))+1e-9)*.235
    if q=='B': a_=np.abs(y);y=np.where(a_>.75,np.sign(y)*(.75+.2*np.tanh((a_-.75)/.2)),y)   # limitador suave, sin distorsión
    i=int(t*SR);mix[i:i+len(y)]+=y*(1.0 if q=='B' else .92)
    V.append([round(t,2),round(t+len(y)/SR,2),q])
    e=np.array([np.sqrt(np.mean(y[k:k+1600]**2)) for k in range(0,len(y),1600)]);e=np.clip(e/np.percentile(e,90),0,1)
    (EN if q=='R' else EB).append([round(t,3),[round(float(z),2) for z in e]])
sf.write('pedido_voces.wav',mix,SR,subtype='PCM_24')
open('pedido_datos.js','w').write('const V='+json.dumps(V)+',EN='+json.dumps(EN)+',EB='+json.dumps(EB)+',FIN='+str(FIN)+';')
print(V)
