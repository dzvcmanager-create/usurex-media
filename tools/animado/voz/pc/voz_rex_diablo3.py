# -*- coding: utf-8 -*-
"""REX diablo v2: metodo A (Lorenzo es-CL -> Chatterbox VC) con las referencias de emocion grabadas por Billy.
Frases en trozos cortos. Cada trozo se convierte con 3 referencias (burlon, indignado, explica). Salida: salida_rex/diablo2/"""
import asyncio, re
from pathlib import Path
import numpy as np, soundfile as sf, torch, torchaudio, perth, edge_tts
BASE = Path(__file__).parent
OUT = BASE / "salida_rex" / "diablo2"; OUT.mkdir(parents=True, exist_ok=True)
TMP = OUT / "_tmp"; TMP.mkdir(exist_ok=True)
REFS = {"burl": BASE / "voz" / "emo" / "r_e1_burlon.wav", "indi": BASE / "voz" / "emo" / "r_e2_indignado.wav", "expl": BASE / "voz" / "emo" / "r_e3_explica.wav"}
TROZOS = [("c8", "¿Ves? Te incomodaste."), ("c9", "¿Cuánto ganái al mes?"), ("c10", "¿Ves o no? Te incomodaste.")]
_OLD = [
    ("c1", "¿Cuánto ganai al mes?"),
    ("c2", "¿Ves?"),
    ("c3", "Te incomodaste."),
    ("c4", "Más incómodo es…"),
    ("c5", "que te pregunten precio…"),
    ("c6", "y te dejen en visto."),
    ("c7", "Mira, es súper simple."),
]
if getattr(perth, "PerthImplicitWatermarker", None) is None:
    perth.PerthImplicitWatermarker = perth.DummyWatermarker
async def tts(texto, path):
    await edge_tts.Communicate(texto, "es-CL-LorenzoNeural", rate="+0%", pitch="-6Hz").save(str(path))
for cid, t in TROZOS:
    asyncio.run(tts(t, TMP / f"{cid}.mp3"))
print("Lorenzo listo", flush=True)
from chatterbox.mtl_tts import ChatterboxMultilingualTTS
from chatterbox.vc import ChatterboxVC
dev = "cuda" if torch.cuda.is_available() else "cpu"
m = ChatterboxMultilingualTTS.from_pretrained(device=dev)
vc = ChatterboxVC(m.s3gen, dev)
for rk, rp in [(k, v) for k, v in REFS.items() if k in ("burl", "indi")]:
    vc.set_target_voice(str(rp))
    for cid, t in TROZOS:
        wav = vc.generate(str(TMP / f"{cid}.mp3"))
        wav = torchaudio.functional.resample(wav.cpu(), vc.sr, 48000).squeeze(0).numpy()
        wav = wav / max(1e-6, np.abs(wav).max()) * 0.89
        sf.write(str(OUT / f"{cid}_{rk}.wav"), wav, 48000, subtype="PCM_16")
        print(f"OK {cid}_{rk} {len(wav)/48000:.1f}s | {t}", flush=True)
print("TERMINADO", flush=True)
