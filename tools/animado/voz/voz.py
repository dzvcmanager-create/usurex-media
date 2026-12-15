import sherpa_onnx as so,soundfile as sf,numpy as np,subprocess,sys,json
k='kokoro-multi-lang-v1_0/'
def kok(lang):
    return so.OfflineTts(so.OfflineTtsConfig(model=so.OfflineTtsModelConfig(kokoro=so.OfflineTtsKokoroModelConfig(model=k+'model.onnx',voices=k+'voices.bin',tokens=k+'tokens.txt',data_dir=k+'espeak-ng-data',lang=lang),num_threads=4)))
def asr(f):
    r=so.OfflineRecognizer.from_whisper(encoder='sherpa-onnx-whisper-small/small-encoder.int8.onnx',decoder='sherpa-onnx-whisper-small/small-decoder.int8.onnx',tokens='sherpa-onnx-whisper-small/small-tokens.txt',language='es',num_threads=4)
    for x in f:
        subprocess.run(['ffmpeg','-y','-loglevel','error','-i',x,'-ar','16000','-ac','1','a16.wav']);a,s=sf.read('a16.wav',dtype='float32');st=r.create_stream();st.accept_waveform(s,a);r.decode_stream(st);print(x,round(len(a)/s,2),'|',st.result.text)
