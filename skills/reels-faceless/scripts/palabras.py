"""Transcribe un vídeo o audio palabra por palabra con faster-whisper.

Uso: python palabras.py <vídeo> <salida.json> [--idioma es] [--modelo small]
Escribe {"idioma", "duracion", "palabras": [{"w": palabra, "i": inicio, "f": fin}]} con tiempos en segundos.
"""
import argparse, json, os, re, subprocess, sys, tempfile, wave
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8 (consola, archivos y ffmpeg)
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import numpy as np
from faster_whisper import WhisperModel

def audio_16k(video):
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False); tmp.close()
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", video, "-vn", "-ac", "1", "-ar", "16000", tmp.name])
    if r.returncode != 0:
        sys.exit("ffmpeg no ha podido sacar el audio: ¿el vídeo tiene sonido?")
    with wave.open(tmp.name, "rb") as w:
        datos = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    os.unlink(tmp.name)
    return datos

def main():
    p = argparse.ArgumentParser()
    p.add_argument("video"); p.add_argument("salida")
    p.add_argument("--idioma", default=None); p.add_argument("--modelo", default="small")
    a = p.parse_args()
    audio = audio_16k(a.video)
    modelo = WhisperModel(a.modelo, device="cpu", compute_type="int8")
    segmentos, info = modelo.transcribe(audio, word_timestamps=True, vad_filter=True, language=a.idioma)
    palabras = []
    for s in segmentos:
        for w in (s.words or []):
            t = w.word.strip()
            if not t:
                continue
            # whisper parte las cifras («2», «.000») y los porcentajes: se vuelven a unir
            if palabras and re.match(r"^[.,]\d|^%", t) and re.search(r"\d$", palabras[-1]["w"]):
                palabras[-1]["w"] += t; palabras[-1]["f"] = round(w.end, 3)
            else:
                palabras.append({"w": t, "i": round(w.start, 3), "f": round(w.end, 3)})
    with open(a.salida, "w", encoding="utf-8") as f:
        json.dump({"idioma": info.language, "duracion": round(len(audio) / 16000, 3), "palabras": palabras}, f, ensure_ascii=False, indent=0)
    print(f"{len(palabras)} palabras, idioma {info.language}, {len(audio) / 16000:.1f} s")

if __name__ == "__main__":
    main()
