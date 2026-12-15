"""Voces REX del video 'El pedido robado'. Misma cadena de la voz REX v2 de serie.py (no la modifica).
Uso (desde la carpeta con kokoro-multi-lang-v1_0/): python pedido.py carpeta_salida"""
import sherpa_onnx as so, soundfile as sf, numpy as np, subprocess, sys
k='kokoro-multi-lang-v1_0/'
K=so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=k+'model.onnx',voices=k+'voices.bin',tokens=k+'tokens.txt',data_dir=k+'espeak-ng-data',lang='es-419'),num_threads=2)))
TR='silenceremove=start_periods=1:start_threshold=-62dB,areverse,silenceremove=start_periods=1:start_threshold=-62dB,areverse'
# igual a F['R'] en serie.py
FR=f'[0]aresample=48000,{TR},rubberband=pitch=.85:formant=shifted,volume=4dB,asoftclip=type=tanh,equalizer=f=160:t=q:w=1:g=4,equalizer=f=2600:t=q:w=1:g=5,aecho=0.8:0.5:40|80:0.25|0.12,loudnorm=I=-15:TP=-2[o]'
LINEAS=[('rex_pedido_gancho','¡Este pedido era tuyo! ¡Y se lo llevó tu competencia!'),
        ('rex_pedido_remate','¡Tener Instagram no es tener clientes, po!')]
out=sys.argv[1] if len(sys.argv)>1 else '.'
for n,x in LINEAS:
    a=K.generate(x,sid=29,speed=.95);sf.write('raw.wav',np.array(a.samples),a.sample_rate)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','raw.wav','-filter_complex',FR,'-map','[o]','-ar','48000','-ac','1',f'{out}/{n}.wav'],check=True)
    print(n,round(sf.info(f'{out}/{n}.wav').duration,2))
