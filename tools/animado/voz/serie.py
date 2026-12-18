"""Voces de la serie educativa. Uso: serie.py id  (lee GUIONES, deja {id}NN.wav y {id}_datos.js)"""
from voz import *
import json
def pip_(d):
    p=f'vits-piper-{d}/'
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(vits=so.OfflineTtsVitsModelConfig(model=p+d+'.onnx',tokens=p+'tokens.txt',data_dir=p+'espeak-ng-data',noise_scale=.667,noise_scale_w=.8),num_threads=2)))
K=kok('es-419');MX,AR,AL=pip_('es_MX-claude-high'),pip_('es_AR-daniela-high'),pip_('es_MX-ald-medium')
# (quién, texto, pausa antes)  R rex, N narradora, C Carla, M cliente
GUIONES={
'cierre':[],
'billy':[('B','Si tienes un negocio, una banda, o eres artista, y nadie te encuentra en internet...',.15),('B','este video es para ti.',.25),('R','¡Porque tener Instagram no es tener clientes, po!',.35)],
'likes':[('C','Son cuarenta mil pesos.',.1),('R','¿Y aceptan laics? ¡Tengo quinientos!',.15),('C','No, señor. Aquí se paga con plata.',.2),
('H','Al Nico le pasa lo mismo. Publica todos los días, le dejan corazones, y nadie le compra.',.45),('M','¿Qué estoy haciendo mal?',.2),
('H','Sus publicaciones entretienen. Pero nunca dicen qué vende, cuánto cuesta, ni cómo comprarle.',.4),
('H','Prueba esta receta de tres. La primera publicación enseña algo útil. Así te descubren.',.4),
('H','La segunda muestra tu trabajo, o lo que dice un cliente real. Así confían en ti.',.35),
('H','Y la tercera es la que más se nos olvida: vende. Foto, precio, y cómo comprar.',.35),
('R','¡Los laics no pagan el arriendo, po!',.35),('H','Ahora sígueme, y guarda este video. ¿Cuál de las tres publicaciones te falta a ti?',.25)],
'desc':[('R','¡Qué rico! ¡Me estoy comiendo tu ganancia!',.12),('M','¿Me haces un descuentito?',.35),('N','Cuidado con responder que sí tan rápido. Mira lo que pasa.',.2),
('N','Vendes algo a diez mil pesos. A ti te cuesta siete mil. Ganas tres mil.',.4),
('N','Le haces un diez por ciento. Son mil pesos, parece poco. Pero ahora ganas solo dos mil.',.35),('R','¡Me comí un tercio de tu ganancia!',.2),
('N','Entonces, ¿qué puedes hacer? No bajes el precio. Es mejor sumar algo.',.4),
('N','Dile así: el precio se mantiene, pero te lo envuelvo para regalo y te incluyo una tarjeta.',.35),
('N','Si eso te cuesta trescientos pesos, sigues ganando dos mil setecientos.',.35),
('N','Y si insiste, descuento solamente si se lleva dos.',.35),('R','¡Oye, sígueme, y cuida tu plata!',.35),('N','Y comenta: ¿qué respondes tú cuando te piden descuento?',.25)],
'dias':[('R','¡Quedan cuatro días! ¡Corre!',.1),('H','En este momento, alguien está buscando un regalo. Está atrasado, y está apurado.',.4),
('M','Hola, ¿me llega antes de Navidad?',.25),('N','Esa es la gran pregunta. Si tu perfil no la responde, se va con otro.',.3),
('H','Así que responde tres cosas, hoy mismo.',.35),('N','Primero, hasta qué día y a qué hora alcanzas a entregar.',.3),
('H','Segundo, qué puede regalar según su presupuesto. Hasta diez mil, hasta veinte mil, hasta treinta mil.',.3),
('N','Y por último, un vale de regalo para el que llegó tarde. Se manda por WhatsApp, y no necesita despacho.',.3),
('R','¡El atrasado también paga, po!',.3),('H','Súbelo a tus historias, y déjalo fijo en tu perfil.',.3),('N','Ahora sígueme, y mándaselo a alguien que todavía esté vendiendo.',.25)]}
# voz REX v2 (dic-2026): una sola voz diablo, aprobada por Billy. Escribir 'Bili' en vez de 'Billy' para que se pronuncie bien.
# cierre fijo de la marca: siempre lo dice REX al final
CIERRE=('R','¡Y por favor, deja de cagarla!',.3)
ID=sys.argv[1];G=GUIONES[ID]+([] if ID in('likes','desc','billy') else [CIERRE])
TR='silenceremove=start_periods=1:start_threshold=-62dB,areverse,silenceremove=start_periods=1:start_threshold=-62dB,areverse'
CL='highpass=f=80,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,loudnorm=I=-16:TP=-2'
F={'H':(MX,1.03,0,f'[0]aresample=48000,{TR},rubberband=pitch=.67,highpass=f=65,equalizer=f=3200:t=q:w=1:g=3,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,loudnorm=I=-16:TP=-2[o]'),'N':(MX,1.03,0,f'[0]aresample=48000,{TR},{CL}[o]'),'C':(MX,1.0,0,f'[0]aresample=48000,rubberband=pitch=1.1,{CL}[o]'),'M':(AL,.95,0,f'[0]aresample=48000,{TR},rubberband=pitch=.94:formant=preserved,{CL}[o]'),
'R':(K,.95,29,f'[0]aresample=48000,{TR},rubberband=pitch=.85:formant=shifted,volume=4dB,asoftclip=type=tanh,highpass=f=80,equalizer=f=160:t=q:w=1:g=1.5,equalizer=f=2600:t=q:w=1:g=5,aecho=0.8:0.5:40|80:0.25|0.12,loudnorm=I=-15:TP=-2[o]')}
F['B']=F['H'];t=0;L=[];EN=[];EB=[]
for i,(q,x,p) in enumerate(G):
    m,v,sid,fc=F[q];a=m.generate(x,sid=sid,speed=v);sf.write('raw.wav',np.array(a.samples),a.sample_rate);f=f'{ID}{i:02d}.wav'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','raw.wav','-filter_complex',fc,'-map','[o]','-ar','48000','-ac','1',f],check=True)
    y,_=sf.read(f);t+=p;d=len(y)/48000;L.append([round(t,2),round(t+d,2),q])
    if q in'RB':
        e=np.array([np.sqrt(np.mean(y[k:k+1600]**2)) for k in range(0,len(y),1600)]);e=np.clip(e/np.percentile(e,90),0,1);(EN if q=='R' else EB).append([round(t,3),[round(float(z),2) for z in e]])
    t+=d
open(ID+'_datos.js','w').write('const V='+json.dumps(L)+',EN='+json.dumps(EN)+',EB='+json.dumps(EB)+';');print(L,t)
asr([f'{ID}{i:02d}.wav' for i in range(len(G))])
