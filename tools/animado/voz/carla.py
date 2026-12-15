"""Voces del video de la Carla: genera c00.wav..., tiempos y boca de REX (datos.js). Uso: carla.py salida_datos.js"""
from voz import *
import json
def pip_(d):
    p=f'vits-piper-{d}/'
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(model=p+d+'.onnx',tokens=p+'tokens.txt',data_dir=p+'espeak-ng-data',noise_scale=.667,noise_scale_w=.8),num_threads=2)))
K=kok('es-419');MX,AR,AL=pip_('es_MX-claude-high'),pip_('es_AR-daniela-high'),pip_('es_MX-ald-medium')
# (quién, texto, pausa antes)  R rex, N narradora, C Carla, M cliente
G=[('R','¡Si tienes un negocio, mira esto! Son diez pesos menos, y parece mucho más barato.',.15),
('N','La Carla vende tortas. Para vender más, le bajó diez pesos a su torta.',.45),('C','¡Y nadie lo notó!',.2),
('R','¿Y sabes por qué?',.45),('N','Porque leemos de izquierda a derecha, y el primer número es el que más importa.',.2),
('N','Los dos precios parten con dos. Casi no se nota.',.3),('R','¡Por las puras, po!',.2),
('N','Con otra torta, cambió el primer número. De veinte mil, a diecinueve mil novecientos noventa.',.55),('M','¡Oye, esta se ve más barata!',.2),
('N','Son los mismos diez pesos. Pero el dos se convirtió en un uno.',.25),
('N','Hazlo hoy en tu negocio. Busca estos precios: mil, diez mil, treinta mil.',.55),('N','Ahí, diez pesos menos sí cambian el primer número.',.25),
('R','¿Qué precio cambiarías tú? ¡Escríbelo en los comentarios!',.5),('N','Y mándale este video a alguien que tenga un negocio.',.25)]
TR='silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'
CL='highpass=f=80,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,loudnorm=I=-16:TP=-2'
F={'N':(MX,1.03,0,f'[0]aresample=48000,{TR},{CL}[o]'),'C':(MX,.95,0,f'[0]aresample=48000,rubberband=pitch=1.16,{CL}[o]'),'M':(AL,.95,0,f'[0]aresample=48000,{TR},rubberband=pitch=.94:formant=preserved,{CL}[o]'),
'R':(K,.97,53,f'[0]aresample=48000,{TR},asplit=2[a][b];[a]rubberband=pitch=.82,tremolo=f=30:d=.12[a1];[b]rubberband=pitch=.54,lowpass=f=600,volume=.22[b1];[a1][b1]amix=2:normalize=0,volume=5dB,asoftclip=type=tanh,equalizer=f=170:t=q:w=1:g=2,equalizer=f=2800:t=q:w=1:g=6,loudnorm=I=-15:TP=-2[o]')}
t=0;L=[];EN=[]
for i,(q,x,p) in enumerate(G):
    m,v,sid,fc=F[q];a=m.generate(x,sid=sid,speed=v);sf.write('raw.wav',np.array(a.samples),a.sample_rate);f=f'c{i:02d}.wav'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','raw.wav','-filter_complex',fc,'-map','[o]','-ar','48000','-ac','1',f],check=True)
    y,_=sf.read(f);t+=p;d=len(y)/48000;L.append([round(t,2),round(t+d,2),q])
    if q=='R':
        e=np.array([np.sqrt(np.mean(y[k:k+1600]**2)) for k in range(0,len(y),1600)]);e=np.clip(e/np.percentile(e,90),0,1);EN.append([round(t,3),[round(float(z),2) for z in e]])
    t+=d
open(sys.argv[1],'w').write('const V='+json.dumps(L)+',EN='+json.dumps(EN)+';');print(L,t)
asr([f'c{i:02d}.wav' for i in range(len(G))])
