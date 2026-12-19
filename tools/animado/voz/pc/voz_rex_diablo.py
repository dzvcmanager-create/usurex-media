# -*- coding: utf-8 -*-
"""Voz de Billy (acento chileno) para el Anuncio Ganador Sitio Express. Va en la carpeta "REX IA Live" del PC.
1) Microsoft es-CL-LorenzoNeural lee cada frase ya pasada por PRONUNCIA (como se dice, no como se escribe).
2) El convertidor de Chatterbox cambia el timbre por el de Billy (voz/billy_ref.wav).
Cada frase sale en 2 escrituras (a y b) para elegir la que se entienda mejor. Salida: salida_billy/anuncio/. Despues Claude les aplica la EQ de voz/pc/eq_billy.txt (menos graves, mas presencia)."""
import asyncio, re, time
from pathlib import Path
import numpy as np, soundfile as sf, torch, torchaudio, librosa, perth, edge_tts

# palabras que el clonador dice mal: se escriben como suenan en Chile
PRONUNCIA = {"a": {"WhatsApp": "guatsap", "IVA": "iva"}, "b": {"WhatsApp": "guatsap", "IVA": "iva"}}
# REX con voz de diablo clonada (muestra de Billy con el filtro de TikTok en voz/rex_diablo_ref.wav)
FRASES = [
    ("r1", "¿Cuánto ganai al mes?"),
    ("r2", "¿Ves? Te incomodaste."),
    ("r3", "Más incómodo es que te pregunten precio… y te dejen en visto."),
    ("r4", "Y por favor… deja de cagarla."),
]
def pronuncia(t, v):
    for k, r in sorted(PRONUNCIA[v].items(), key=lambda x: -len(x[0])):
        t = re.sub(r'(?<![\w$])' + re.escape(k) + r'(?!\w)', r, t)
    return t

BASE = Path(__file__).parent
OUT = BASE / "salida_rex" / "diablo"; OUT.mkdir(parents=True, exist_ok=True)
TMP = OUT / "_tmp"; TMP.mkdir(exist_ok=True)
if getattr(perth, "PerthImplicitWatermarker", None) is None:
    perth.PerthImplicitWatermarker = perth.DummyWatermarker

async def tts(texto, path):
    await edge_tts.Communicate(texto, "es-CL-LorenzoNeural", rate="+0%", pitch="-6Hz").save(str(path))

hechas = []
for fid, texto in FRASES:
    for v in ("a", "b"):
        t = pronuncia(texto, v)
        if v == "b" and t == pronuncia(texto, "a"): continue
        asyncio.run(tts(t, TMP / f"{fid}_{v}.mp3")); hechas.append((fid, v, t))
print("Frases chilenas (Lorenzo) listas", flush=True)

y, sr = librosa.load(str(BASE / "voz" / "rex_diablo_ref.wav"), sr=24000)
w = sr * 10; best, bi = -1, 0
for i in range(0, max(1, len(y) - w), sr // 2):
    seg = y[i:i + w]; fr = np.abs(seg[: len(seg) // 1200 * 1200]).reshape(-1, 1200).mean(axis=1)
    sc = (fr > fr.max() * 0.08).mean() * 2 - fr.std() / (fr.mean() + 1e-9) * 0.2
    if sc > best: best, bi = sc, i
ref = TMP / "ref_billy_10s.wav"; sf.write(str(ref), y[bi:bi + w], sr)

from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from chatterbox.vc import ChatterboxVC
dev = "cuda" if torch.cuda.is_available() else "cpu"
tts_model = ChatterboxMultilingualTTS.from_pretrained(device=dev)
vc = ChatterboxVC(tts_model.s3gen, dev); vc.set_target_voice(str(ref))
with open(OUT / "textos.txt", "w", encoding="utf-8") as lst:
    for fid, v, t in hechas:
        wav = vc.generate(str(TMP / f"{fid}_{v}.mp3"))
        wav = torchaudio.functional.resample(wav.cpu(), vc.sr, 48000).squeeze(0).numpy()
        wav = wav / max(1e-6, np.abs(wav).max()) * 0.89
        sf.write(str(OUT / f"{fid}_{v}.wav"), wav, 48000, subtype="PCM_16")
        lst.write(f"{fid}_{v}\t{t}\n"); print(f"OK {fid}_{v}  {len(wav)/48000:.1f}s  |  {t}", flush=True)
for fid, texto in FRASES:
    for ex in (0.6, 0.9):
        w = tts_model.generate(pronuncia(texto, "a"), language_id="es", audio_prompt_path=str(ref), exaggeration=ex, cfg_weight=0.35)
        w = torchaudio.functional.resample(w.cpu(), tts_model.sr, 48000).squeeze(0).numpy(); w = w / max(1e-6, np.abs(w).max()) * 0.89
        sf.write(str(OUT / f"{fid}_tts{int(ex*10)}.wav"), w, 48000, subtype="PCM_16"); print(f"OK {fid}_tts{int(ex*10)}", flush=True)
print("TERMINADO", flush=True)
