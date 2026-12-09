"""Transcribe audios WAV (16 kHz, mono) con faster-whisper y deja un .txt por audio.

Uso: python transcribir.py <carpeta_de_wav> <carpeta_de_salida> [modelo]
Imprime una línea por audio: id, idioma detectado y número de palabras.
El WAV se lee con la librería estándar para no depender de PyAV.
"""
import os, sys, wave
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8 (consola, archivos y ffmpeg)
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
import numpy as np
from faster_whisper import WhisperModel

def leer_wav(ruta):
    with wave.open(ruta, "rb") as w:
        if w.getframerate() != 16000 or w.getnchannels() != 1 or w.getsampwidth() != 2:
            raise ValueError("el audio tiene que ser WAV de 16 kHz, mono y 16 bits")
        return np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0

def main():
    entrada, salida = sys.argv[1], sys.argv[2]
    modelo = WhisperModel(sys.argv[3] if len(sys.argv) > 3 else "small", device="cpu", compute_type="int8")
    os.makedirs(salida, exist_ok=True)
    for nombre in sorted(os.listdir(entrada)):
        if not nombre.lower().endswith(".wav"):
            continue
        ident = os.path.splitext(nombre)[0]
        try:
            segmentos, info = modelo.transcribe(leer_wav(os.path.join(entrada, nombre)), vad_filter=True)
            texto = " ".join(s.text.strip() for s in segmentos).strip()
        except Exception as e:  # un audio roto no para el resto
            print(f"{ident}\tERROR\t{e}")
            continue
        with open(os.path.join(salida, ident + ".txt"), "w", encoding="utf-8") as f:
            f.write(texto + "\n")
        print(f"{ident}\t{info.language}\t{len(texto.split())} palabras")

if __name__ == "__main__":
    main()
