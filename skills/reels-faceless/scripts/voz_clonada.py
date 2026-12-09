"""Hace la voz en off de un guion con una voz de la librería del máster o con la del propio alumno, clonada en su ordenador
a partir de una muestra de unos 30 s.
Gratis y sin cuentas: el modelo (Qwen3-TTS) corre en el ordenador. El script detecta dónde está y elige solo:
- Mac con chip Apple (M1 o posterior): la versión para Apple (mlx-audio), modelo grande. Un minuto de voz tarda alrededor de un minuto.
- Windows o Linux con tarjeta gráfica NVIDIA: la versión normal (PyTorch con CUDA), modelo grande. Velocidad parecida.
- Windows, Linux o Mac con Intel sin tarjeta NVIDIA: la versión normal en el procesador, con el modelo pequeño. Funciona,
  pero es lento: cuenta varios minutos por cada minuto de voz.

Uso: python3 voz_clonada.py <guion.txt | "texto"> <salida.mp3> --voz <id de la librería>          (p. ej. hombre-neutra)
     python3 voz_clonada.py <guion.txt | "texto"> <salida.mp3> --muestra <audio del alumno> [--muestra-texto <txt o texto>]
     python3 voz_clonada.py --lista                                                              (las voces de la librería)
     Opciones: [--temperatura 0.6] [--velocidad 1.0] [--sin-comprobar]

- `--voz`: una de las voces de la librería del máster (las que el alumno escucha en el panel; viene en estilo.voz_libreria.id).
  La muestra se baja de Google Drive la primera vez y se guarda en la carpeta .valkiria/voz/muestras del usuario.

- `--muestra`: el audio que subió al panel (mp3, m4a, wav u ogg; se usan como mucho sus primeros 30 s con voz).
- `--muestra-texto`: lo que dice la muestra, palabra por palabra. Si el alumno leyó el texto que propone el panel, pásalo
  tal cual. Si no se pasa (o no cuadra con lo que se oye), se transcribe la muestra con faster-whisper.
- La primera vez crea un entorno de Python en ~/.valkiria/voz (en Windows, en la carpeta del usuario) y descarga el modelo
  (entre 2,5 y 4,5 GB): tarda varios minutos. Después va más rápido.
- Al final transcribe el resultado y avisa si no dice lo que ponía el guion (se quita con --sin-comprobar).
"""
import argparse, difflib, json, os, platform, re, shutil, subprocess, sys, tempfile, unicodedata
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8 (consola, archivos y ffmpeg)
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

AQUI = os.path.dirname(os.path.abspath(__file__))
CASA = os.path.join(os.path.expanduser("~"), ".valkiria", "voz")
WIN = os.name == "nt"
APPLE = sys.platform == "darwin" and platform.machine() == "arm64"
VENV = os.path.join(CASA, "venv" if APPLE else "venv-torch")
MODELO_APPLE = "mlx-community/Qwen3-TTS-12Hz-1.7B-Base-bf16"
MODELO_GPU = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"
MODELO_CPU = "Qwen/Qwen3-TTS-12Hz-0.6B-Base"      # el pequeño: en un procesador sin tarjeta gráfica el grande tarda demasiado
CATALOGO = os.path.join(AQUI, "..", "..", "panel", "assets", "voces-master", "catalogo.json")
MAX_MUESTRA = 30.0          # segundos de muestra que se usan
LARGO_TROZO = int(os.environ.get("VALKIRIA_VOZ_TROZO", 2000))  # caracteres por trozo: un guion normal (hasta unos 2 minutos de voz) sale de una vez, sin uniones; solo se parte si es más largo, porque el modelo no pasa de unos 170 s seguidos
PAUSA = 0.35                # segundos de silencio entre trozos


def _busca(nombre):
    p = shutil.which(nombre)
    if p: return p
    for c in ("/opt/homebrew/opt/ffmpeg-full/bin", "/opt/homebrew/bin", "/usr/local/bin"):
        if os.path.exists(os.path.join(c, nombre)): return os.path.join(c, nombre)
    sys.exit(f"Falta {nombre}. En Mac: brew install ffmpeg. En Windows: winget install Gyan.FFmpeg (y abre una ventana nueva).")


def ffmpeg(): return _busca("ffmpeg")


def duracion(ruta):
    r = subprocess.run([_busca("ffprobe"), "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ruta], capture_output=True, text=True)
    try: return float(r.stdout.strip())
    except ValueError: return 0.0


# ── Voces de la librería ──
def catalogo():
    try: return json.load(open(CATALOGO, encoding="utf-8")).get("voces", [])
    except Exception: return []


def muestra_de_libreria(voz_id):
    """Ruta de la muestra de esa voz (bajándola de Drive si aún no está) y lo que dice."""
    import urllib.request
    v = next((x for x in catalogo() if x["id"] == voz_id), None)
    if not v: sys.exit(f"No hay ninguna voz «{voz_id}» en la librería. Las que hay: " + ", ".join(x["id"] for x in catalogo()))
    destino = os.path.join(CASA, "muestras", v["id"] + ".mp3")
    if not (os.path.exists(destino) and os.path.getsize(destino) > 50000):
        os.makedirs(os.path.dirname(destino), exist_ok=True)
        datos = None
        for url in (f"https://drive.usercontent.google.com/download?id={v['drive_id']}&export=download", f"https://drive.google.com/uc?export=download&id={v['drive_id']}"):
            try: d = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()
            except Exception: continue
            if len(d) > 50000 and (d[:3] == b"ID3" or (d[0] == 0xFF and d[1] & 0xE0 == 0xE0)): datos = d; break
        if not datos: sys.exit(f"No he podido bajar la muestra de la voz «{v['nombre']}» (Drive no responde o ha cortado las descargas por hoy). Prueba más tarde o con otra voz.")
        open(destino, "wb").write(datos)
    return destino, v.get("texto") or "", v["nombre"]


# ── Entorno con el modelo ──
def python_base():
    """Un Python 3.10-3.13 (los paquetes del modelo no van en versiones más nuevas ni más viejas). Devuelve la orden como lista."""
    candidatos = [[c] for c in ("python3.12", "python3.11", "python3.13", "python3.10", "python3", "python", "/opt/homebrew/bin/python3.12", "/opt/homebrew/bin/python3.11")]
    if WIN: candidatos = [["py", "-3.12"], ["py", "-3.11"], ["py", "-3.13"], ["py", "-3.10"]] + candidatos   # el lanzador de Windows
    candidatos.append([sys.executable])
    for c in candidatos:
        p = shutil.which(c[0]) or (c[0] if os.path.exists(c[0]) else None)
        if not p: continue
        try: r = subprocess.run([p] + c[1:] + ["-c", "import sys; print(sys.version_info[0], sys.version_info[1])"], capture_output=True, text=True, timeout=30)
        except Exception: continue
        try: v = tuple(int(x) for x in r.stdout.split())
        except ValueError: continue
        if (3, 10) <= v <= (3, 13): return [p] + c[1:]
    return None


def hay_nvidia():
    """True si hay una tarjeta gráfica NVIDIA con sus controladores (solo Windows y Linux)."""
    if sys.platform == "darwin" or not shutil.which("nvidia-smi"): return False
    try: return subprocess.run(["nvidia-smi", "-L"], capture_output=True, text=True, timeout=20).returncode == 0
    except Exception: return False


def entorno():
    py = os.path.join(VENV, "Scripts", "python.exe") if WIN else os.path.join(VENV, "bin", "python")
    prueba = "import mlx_audio, soundfile" if APPLE else "import torch, qwen_tts, soundfile"
    if os.path.exists(py) and subprocess.run([py, "-c", prueba], capture_output=True).returncode == 0:
        return py
    base = python_base()
    if not base:
        sys.exit("Hace falta Python 3.10 a 3.13 para la voz clonada. En Mac: brew install python@3.12. En Windows: winget install Python.Python.3.12 (y abre una ventana nueva). Luego vuelve a ejecutar esto.")
    print("Preparando la voz clonada por primera vez (entorno de Python)…", flush=True)
    os.makedirs(CASA, exist_ok=True)
    subprocess.run(base + ["-m", "venv", VENV], check=True)
    subprocess.run([py, "-m", "pip", "install", "-q", "--upgrade", "pip"], check=True)
    if APPLE:
        pasos = [["mlx-audio", "soundfile"]]
    else:
        # En Windows y Linux, PyTorch con CUDA solo si hay tarjeta NVIDIA; si no, la versión de procesador, que pesa mucho menos.
        torch = ["torch", "--index-url", "https://download.pytorch.org/whl/cu124"] if hay_nvidia() else (["torch"] if sys.platform == "darwin" else ["torch", "--index-url", "https://download.pytorch.org/whl/cpu"])
        pasos = [torch, ["qwen-tts", "soundfile"]]
    for paso in pasos:
        if subprocess.run([py, "-m", "pip", "install", "-q"] + paso).returncode != 0:
            sys.exit("No se pudieron instalar los paquetes de la voz clonada. Suele ser falta de red, poco espacio en disco o un Python no compatible.")
    return py


# ── Texto ──
def limpia_guion(t):
    """Deja solo lo que se dice: sin viñetas, emojis ni letras alargadas (el modelo las lee mal)."""
    t = re.sub(r"[\U0001F000-\U0001FAFF☀-➿⬀-⯿️]", "", t)
    t = re.sub(r"^\s*[-*•>#]+\s*", "", t, flags=re.M)
    t = re.sub(r"[*_`~#]+", "", t)
    t = re.sub(r"([a-záéíóúñ])\1{2,}", r"\1", t, flags=re.I)      # "Oleee" -> "Ole"
    t = t.replace("…", ".").replace("—", ", ").replace("–", ", ")
    return "\n".join(" ".join(l.split()) for l in t.splitlines())


def trozos(texto):
    """Frases agrupadas en líneas de hasta LARGO_TROZO caracteres; el modelo genera una línea de cada vez."""
    frases = [f.strip() for f in re.findall(r"[^.!?\n]+[.!?]*", texto) if f.strip()]
    out, actual = [], ""
    for f in frases:
        if actual and len(actual) + len(f) + 1 > LARGO_TROZO:
            out.append(actual); actual = f
        else:
            actual = (actual + " " + f).strip()
    if actual: out.append(actual)
    return [t if re.search(r"[.!?]$", t) else t + "." for t in out]


def palabras(t):
    t = unicodedata.normalize("NFD", t.lower())
    t = "".join(c for c in t if unicodedata.category(c) != "Mn")
    return re.findall(r"[a-zñ0-9]+", t)


def parecido(a, b):
    """Proporción de palabras que coinciden (0 a 1)."""
    pa, pb = palabras(a), palabras(b)
    if not pa or not pb: return 0.0
    iguales = sum(m.size for m in difflib.SequenceMatcher(None, pa, pb, autojunk=False).get_matching_blocks())
    return iguales / max(len(pa), len(pb))


def transcribe(audio):
    """Texto de un audio con faster-whisper (el que usa el resto de la skill). Devuelve None si no está instalado."""
    try:
        from faster_whisper import WhisperModel
    except ImportError:
        return None
    import numpy as np, wave
    tmp = tempfile.NamedTemporaryFile(suffix=".wav", delete=False); tmp.close()
    subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-i", audio, "-vn", "-ac", "1", "-ar", "16000", tmp.name], check=True)
    with wave.open(tmp.name, "rb") as w:
        datos = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768.0
    os.unlink(tmp.name)
    seg, _ = WhisperModel("small", device="cpu", compute_type="int8").transcribe(datos, language="es", vad_filter=True)
    return " ".join(s.text.strip() for s in seg).strip()


# ── Muestra ──
def prepara_muestra(origen, destino):
    """Muestra a 24 kHz mono, sin el silencio del principio y de como mucho MAX_MUESTRA segundos."""
    subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-i", origen, "-vn", "-ac", "1", "-ar", "24000",
                    "-af", f"silenceremove=start_periods=1:start_threshold=-40dB:start_silence=0.2,atrim=0:{MAX_MUESTRA},loudnorm=I=-20:TP=-2",
                    destino], check=True)
    d = duracion(destino)
    if d < 4: sys.exit(f"La muestra de voz dura {d:.1f} s: hace falta una de 15 a 30 segundos hablando.")
    return d


GENERADOR = r'''
import json, sys
import numpy as np, soundfile as sf
from mlx_audio.tts.utils import load_model
p = json.load(open(sys.argv[1], encoding="utf-8"))
m = load_model(p["modelo"])
pausa = np.zeros(int(24000 * p["pausa"]), dtype=np.float32)
partes = []
for i, t in enumerate(p["trozos"]):
    res = list(m.generate(text=t, ref_audio=p["muestra"], ref_text=p["muestra_texto"], lang_code="es", temperature=p["temperatura"], top_p=0.9, verbose=False))
    audio = np.concatenate([np.array(r.audio).reshape(-1) for r in res]).astype(np.float32)
    sr = getattr(res[0], "sample_rate", None) or 24000
    if sr != 24000:
        idx = np.linspace(0, len(audio) - 1, int(len(audio) * 24000 / sr)); audio = np.interp(idx, np.arange(len(audio)), audio).astype(np.float32)
    # en las uniones entre trozos el audio se apaga poco a poco: si la voz trae eco de sala, un corte en seco se nota
    n = min(len(audio) // 2, int(24000 * 0.3)); k = min(len(audio) // 2, int(24000 * 0.02))
    if n and i < len(p["trozos"]) - 1: audio[-n:] *= np.linspace(1, 0, n, dtype=np.float32) ** 2     # solo en las uniones: el final de la voz no se apaga
    if k and i: audio[:k] *= np.linspace(0, 1, k, dtype=np.float32)
    partes.append(audio); partes.append(pausa)
    print(f"  trozo {i+1}/{len(p['trozos'])}: {len(audio)/24000:.1f} s", flush=True)
sf.write(p["salida"], np.concatenate(partes[:-1]), 24000)
'''


GENERADOR_TORCH = r'''
import json, sys, time
import numpy as np, soundfile as sf, torch
from qwen_tts import Qwen3TTSModel
p = json.load(open(sys.argv[1], encoding="utf-8"))
cuda = torch.cuda.is_available()
m = Qwen3TTSModel.from_pretrained(p["modelo_gpu"] if cuda else p["modelo_cpu"], device_map="cuda:0" if cuda else "cpu", dtype=torch.bfloat16 if cuda else torch.float32)
print("  modelo cargado en " + ("la tarjeta gráfica" if cuda else "el procesador (irá despacio)"), flush=True)
voz = m.create_voice_clone_prompt(ref_audio=p["muestra"], ref_text=p["muestra_texto"], x_vector_only_mode=False)
pausa = np.zeros(int(24000 * p["pausa"]), dtype=np.float32)
partes = []
for i, t in enumerate(p["trozos"]):
    t0 = time.time()
    wavs, sr = m.generate_voice_clone(text=t, language="Spanish", voice_clone_prompt=voz, temperature=p["temperatura"], top_p=0.9)
    audio = np.asarray(wavs[0], dtype=np.float32).reshape(-1)
    if sr != 24000:
        idx = np.linspace(0, len(audio) - 1, int(len(audio) * 24000 / sr)); audio = np.interp(idx, np.arange(len(audio)), audio).astype(np.float32)
    # en las uniones entre trozos el audio se apaga poco a poco: si la voz trae eco de sala, un corte en seco se nota
    n = min(len(audio) // 2, int(24000 * 0.3)); k = min(len(audio) // 2, int(24000 * 0.02))
    if n and i < len(p["trozos"]) - 1: audio[-n:] *= np.linspace(1, 0, n, dtype=np.float32) ** 2     # solo en las uniones: el final de la voz no se apaga
    if k and i: audio[:k] *= np.linspace(0, 1, k, dtype=np.float32)
    partes.append(audio); partes.append(pausa)
    print(f"  trozo {i+1}/{len(p['trozos'])}: {len(audio)/24000:.1f} s de voz en {time.time()-t0:.0f} s", flush=True)
sf.write(p["salida"], np.concatenate(partes[:-1]), 24000)
'''


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("texto", nargs="?"); ap.add_argument("salida", nargs="?"); ap.add_argument("--muestra"); ap.add_argument("--voz"); ap.add_argument("--lista", action="store_true")
    ap.add_argument("--muestra-texto"); ap.add_argument("--temperatura", type=float, default=0.6); ap.add_argument("--velocidad", type=float, default=1.0)
    ap.add_argument("--sin-comprobar", action="store_true")
    a = ap.parse_args()
    if not APPLE and not hay_nvidia():
        print("Aviso: este ordenador no tiene chip Apple ni tarjeta gráfica NVIDIA. La voz clonada funciona, pero despacio: varios minutos por cada minuto de voz.", flush=True)
    if a.lista:
        for v in catalogo(): print(f"{v['id']:18} {v['nombre']}")
        return
    if not a.texto or not a.salida: sys.exit("Faltan el guion y el archivo de salida.")
    de_quien = "la voz clonada del alumno"
    if a.voz:
        a.muestra, texto_lib, nombre = muestra_de_libreria(a.voz); a.muestra_texto = a.muestra_texto or texto_lib; de_quien = f"la voz «{nombre}» de la librería"
    if not a.muestra: sys.exit("Indica la voz: --voz <id de la librería> o --muestra <audio del alumno>.")
    if not os.path.exists(a.muestra): sys.exit(f"No encuentro la muestra {a.muestra}")
    texto = open(a.texto, encoding="utf-8").read() if os.path.isfile(a.texto) else a.texto
    texto = limpia_guion(texto)
    if not texto.strip(): sys.exit("No hay texto.")
    py = entorno()
    tmp = tempfile.mkdtemp(prefix="voz_clonada_")
    muestra = os.path.join(tmp, "muestra.wav")
    d = prepara_muestra(a.muestra, muestra)
    # Lo que dice la muestra: el texto propuesto si cuadra con lo que se oye; si no, lo que se oye.
    dado = (open(a.muestra_texto, encoding="utf-8").read() if a.muestra_texto and os.path.isfile(a.muestra_texto) else a.muestra_texto or "").strip()
    oido = None if (dado and a.sin_comprobar) else transcribe(muestra)
    if dado and (oido is None or parecido(dado, oido) >= 0.8):
        ref_texto = dado
        if d < MAX_MUESTRA - 0.5 and oido and parecido(dado, oido) < 0.95:
            ref_texto = oido          # la muestra se cortó antes de acabar el texto: mejor lo que de verdad se oye
    elif oido:
        ref_texto = oido
        if dado: print("Aviso: la muestra no dice el texto propuesto; uso lo que se oye en ella.", flush=True)
    else:
        sys.exit("No sé qué dice la muestra: pásame su texto con --muestra-texto o instala faster-whisper (python3 -m pip install faster-whisper).")
    tr = trozos(texto)
    plan = {"modelo": os.environ.get("VALKIRIA_VOZ_MODELO", MODELO_APPLE), "modelo_gpu": os.environ.get("VALKIRIA_VOZ_MODELO", MODELO_GPU), "modelo_cpu": os.environ.get("VALKIRIA_VOZ_MODELO", MODELO_CPU), "muestra": muestra, "muestra_texto": " ".join(ref_texto.split()), "trozos": tr, "temperatura": a.temperatura, "pausa": PAUSA, "salida": os.path.join(tmp, "voz.wav")}
    json.dump(plan, open(os.path.join(tmp, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False)
    print(f"Generando {len(tr)} trozo(s) con {de_quien} (muestra de {d:.0f} s)…", flush=True)
    r = subprocess.run([py, "-c", GENERADOR if APPLE else GENERADOR_TORCH, os.path.join(tmp, "plan.json")], env={**os.environ, "TOKENIZERS_PARALLELISM": "false", "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"})
    if r.returncode != 0 or not os.path.exists(plan["salida"]):
        sys.exit("El modelo no ha podido generar la voz. Si es la primera vez, puede que no haya terminado de descargarse: vuelve a probar. Si no, usa la voz gratuita.")
    filtros = "loudnorm=I=-18:TP=-1.5:LRA=11" + (f",atempo={a.velocidad}" if abs(a.velocidad - 1) > 0.001 else "")
    subprocess.run([ffmpeg(), "-hide_banner", "-loglevel", "error", "-y", "-i", plan["salida"], "-af", filtros, "-ar", "44100", "-ac", "1", "-b:a", "128k", a.salida], check=True)
    seg = duracion(a.salida)
    aviso = ""
    if not a.sin_comprobar:
        oido = transcribe(a.salida)
        if oido is not None:
            p = parecido(texto, oido)
            if p < 0.85: aviso = f" AVISO: la transcripción solo coincide al {p:.0%} con el guion; escúchalo o vuelve a generarlo."
    car = len(texto)
    if not (car / 32 <= seg <= car / 7 + 3): aviso += f" AVISO: duración rara ({seg:.0f} s para {car} caracteres)."
    shutil.rmtree(tmp, ignore_errors=True)
    print(f"{a.salida}: {seg:.1f} s con {de_quien} (Qwen3-TTS en este ordenador, gratis).{aviso}")


if __name__ == "__main__":
    main()
