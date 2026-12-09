"""Limpia la voz de un vídeo o audio: quita el ruido de fondo y atenúa el eco de la sala, todo en el ordenador.

Uso: python limpiar_voz.py <vídeo o audio> <salida> [--canal 0|1] [--fuerza suave|normal|fuerte]

- Si la salida es .wav, .mp3 o .m4a, escribe solo la voz limpia. Si es un vídeo (.mp4, .mov), copia la imagen tal cual y
  le pone la voz limpia, la misma en los dos lados.
- Ruido: DeepFilterNet (gratuito; se descarga una vez, 28 MB, a ~/.valkiria/bin). Si no se puede descargar o no arranca,
  usa el filtro de ffmpeg y lo avisa: el resultado es peor.
- Eco: corte de graves, ecualización contra el sonido «a caja» y una puerta suave que baja la cola de eco entre
  palabras. El eco se atenúa, no desaparece del todo.
- --canal: qué canal usar si el vídeo trae dos micros (por defecto elige solo el que suena más alto).
- Al terminar dice cuántos dB ha bajado el ruido de fondo, medido en los momentos sin voz.
"""
import argparse, os, platform, shutil, stat, subprocess, sys, tempfile, urllib.request
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

VERSION = "0.5.6"
BASE = f"https://github.com/Rikorose/DeepFilterNet/releases/download/v{VERSION}/deep-filter-{VERSION}-"
FF = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
FUERZA = {"suave": (["-a", "20"], 0.4), "normal": (["-a", "30"], 0.25), "fuerte": (["-a", "40", "--pf"], 0.18)}

def binario():
    """Ruta de deep-filter para este ordenador, descargándolo la primera vez. None si no hay versión o falla."""
    s, m = platform.system(), platform.machine().lower()
    nombre = {"Darwin": "aarch64-apple-darwin" if m in ("arm64", "aarch64") else "x86_64-apple-darwin",
              "Linux": "x86_64-unknown-linux-musl" if m in ("x86_64", "amd64") else "aarch64-unknown-linux-gnu",
              "Windows": "x86_64-pc-windows-msvc.exe"}.get(s)
    if not nombre: return None
    ya = shutil.which("deep-filter")
    if ya: return ya
    ruta = os.path.join(os.path.expanduser("~"), ".valkiria", "bin", "deep-filter" + (".exe" if s == "Windows" else ""))
    if not os.path.exists(ruta) or os.path.getsize(ruta) < 5_000_000:
        try:
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            print("Descargando el limpiador de voz (28 MB, solo la primera vez)…", flush=True)
            urllib.request.urlretrieve(BASE + nombre, ruta + ".tmp"); os.replace(ruta + ".tmp", ruta)
            if s != "Windows": os.chmod(ruta, os.stat(ruta).st_mode | stat.S_IXUSR | stat.S_IXGRP | stat.S_IXOTH)
            if s == "Darwin": subprocess.run(["xattr", "-d", "com.apple.quarantine", ruta], capture_output=True)
        except Exception as e:
            print(f"No se ha podido descargar ({e})."); return None
    return ruta

def nivel(wav, filtro="anull"):
    """Sonoridad integrada (LUFS) de un audio."""
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", wav, "-af", filtro + ",ebur128", "-f", "null", "-"], capture_output=True, text=True)
    for l in reversed(r.stderr.splitlines()):
        if l.strip().startswith("I:"):
            try: return float(l.split()[1])
            except Exception: return None
    return None

def fondo(wav):
    """Nivel del ruido de fondo (dB): el del 10 % más silencioso del audio, en trozos de 0,2 s."""
    import wave, array, math
    with wave.open(wav, "rb") as w:
        n, sr = w.getnframes(), w.getframerate(); d = array.array("h", w.readframes(n))
    paso = int(sr * 0.2); niv = []
    for i in range(0, len(d) - paso, paso):
        t = d[i:i + paso]; e = sum(x * x for x in t[::8]) / max(1, len(t[::8])); niv.append(10 * math.log10(e / 32768.0 ** 2 + 1e-12))
    niv.sort(); k = max(1, len(niv) // 10)
    return sum(niv[:k]) / k if niv else -120.0

def main():
    p = argparse.ArgumentParser(); p.add_argument("entrada"); p.add_argument("salida"); p.add_argument("--canal", type=int); p.add_argument("--fuerza", choices=list(FUERZA), default="normal")
    a = p.parse_args()
    if not os.path.exists(a.entrada): sys.exit(f"No encuentro {a.entrada}")
    tmp = tempfile.mkdtemp(prefix="voz_"); voz = os.path.join(tmp, "voz.wav")
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0", "-show_entries", "stream=channels", "-of", "csv=p=0", a.entrada], capture_output=True, text=True)
    try: canales = int(r.stdout.strip().split("\n")[0])
    except Exception: sys.exit("Ese archivo no tiene sonido.")
    canal, nota = 0, ""
    if canales >= 2:
        if a.canal is not None: canal = a.canal
        else:                                             # dos micros distintos: el que suena más alto está más cerca de la boca
            l0, l1 = (nivel(a.entrada, f"pan=mono|c0=c{c}") for c in (0, 1))
            if l0 is not None and l1 is not None and l1 - l0 > 3: canal = 1
            if l0 is not None and l1 is not None and abs(l1 - l0) > 3: nota = f" Micro elegido: canal {canal} ({abs(l1 - l0):.0f} dB más alto que el otro)."
    subprocess.run(FF + ["-i", a.entrada, "-vn", "-af", f"pan=mono|c0=c{canal}", "-ar", "48000", "-c:a", "pcm_s16le", voz], check=True)
    antes = fondo(voz); opc, rango = FUERZA[a.fuerza]
    limpio, como = None, ""
    df = binario()
    if df:
        r = subprocess.run([df, "-D"] + opc + ["-o", os.path.join(tmp, "limpio"), voz], capture_output=True, text=True)
        cand = os.path.join(tmp, "limpio", "voz.wav")
        if r.returncode == 0 and os.path.exists(cand): limpio, como = cand, "DeepFilterNet"
        else: print("El limpiador no ha arrancado en este ordenador: " + (r.stderr or r.stdout).strip()[-200:])
    previo = "" if limpio else "afftdn=nr=12:nf=-50,"
    if not limpio: limpio, como = voz, "el filtro sencillo de ffmpeg (resultado peor: no se ha podido usar DeepFilterNet)"
    acabado = (previo + "highpass=f=80,equalizer=f=300:t=q:w=1:g=-2,equalizer=f=4500:t=q:w=1:g=2,"
               f"agate=threshold=0.01:ratio=2:range={rango}:attack=5:release=150")
    final = os.path.join(tmp, "final.wav")
    subprocess.run(FF + ["-i", limpio, "-af", acabado, "-ar", "48000", "-c:a", "pcm_s16le", final], check=True)
    despues = fondo(final)
    salida = os.path.abspath(a.salida); ext = os.path.splitext(salida)[1].lower()
    if ext in (".mp4", ".mov", ".m4v", ".mkv"):
        r = subprocess.run(FF + ["-i", a.entrada, "-i", final, "-map", "0:v:0", "-map", "1:a:0", "-c:v", "copy", "-af", "pan=stereo|c0=c0|c1=c0", "-c:a", "aac", "-b:a", "256k", "-ar", "48000", "-shortest", "-movflags", "+faststart", salida])
    elif ext == ".wav": shutil.copy(final, salida); r = None
    else: r = subprocess.run(FF + ["-i", final, "-b:a", "192k", salida])
    shutil.rmtree(tmp, ignore_errors=True)
    if r is not None and r.returncode != 0: sys.exit("ffmpeg ha fallado al escribir la salida.")
    print(f"{salida}: voz limpia con {como}, fuerza {a.fuerza}. Ruido de fondo: de {antes:.0f} dB a {despues:.0f} dB ({antes - despues:.0f} dB menos).{nota}")
    if antes - despues < 3: print("AVISO: el ruido apenas ha bajado; puede que la grabación ya estuviera limpia o que el ruido tape la voz.")

if __name__ == "__main__":
    main()
