from voz import *
import json
t=kok('es-419')
G=[('A','L','¿Por qué diecinueve mil novecientos noventa parece mucho más barato que veinte mil?'),
('A','R','¡Si son diez pesos nomás, po!'),
('B','L','Porque leemos de izquierda a derecha.'),
('B','L','Y tu cabeza se queda con el primer número. Un uno, contra un dos.'),
('D','R','Pero ojo, acá está la trampa.'),
('D','L','Si el primer número no cambia, la rebaja casi no se nota.'),
('F','L','Ahora revisa tu lista. De treinta mil, a veintinueve mil novecientos noventa, funciona.'),
('F','L','De treinta y cinco mil quinientos, a treinta y cinco mil cuatrocientos noventa, casi no se nota.'),
('F','L','Y de diez mil, a nueve mil novecientos noventa, también funciona.'),
('Z','R','¿Vas a bajar diez pesos? ¡Que cambie el primer número!'),
('Z','L','Guarda este video para tu próxima lista de precios.')]
for i,(e,q,x) in enumerate(G):
    a=t.generate(x,sid=28 if q=='L' else 53,speed=1.08 if q=='L' else 1.0);f=f'l{i:02d}.wav';sf.write('raw.wav',np.array(a.samples),a.sample_rate)
    trim='silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse'
    if q=='L': fc=f'[0]aresample=48000,{trim},highpass=f=80,equalizer=f=3200:t=q:w=1:g=2,acompressor=threshold=-20dB:ratio=3:attack=8:release=120,loudnorm=I=-16:TP=-2[o]'
    else: fc=f'[0]aresample=48000,{trim},asplit=2[a][b];[a]rubberband=pitch=0.78,tremolo=f=32:d=0.28[a1];[b]rubberband=pitch=0.5,lowpass=f=900,volume=0.4[b1];[a1][b1]amix=2:normalize=0,volume=6dB,asoftclip=type=tanh,equalizer=f=160:t=q:w=1:g=3,equalizer=f=2600:t=q:w=1:g=5,loudnorm=I=-15:TP=-2[o]'
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','raw.wav','-filter_complex',fc,'-map','[o]','-ar','48000','-ac','1',f],check=True)
asr([f'l{i:02d}.wav' for i in range(len(G))])
