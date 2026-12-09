"""Saca hojas de fotogramas de un vídeo (archivo o dirección) con ffmpeg, para leer el texto que sale en pantalla.

Vista general, un fotograma cada 3 segundos (para ver el formato y dónde están los subtítulos):
    python fotogramas.py <vídeo> <salida.jpg>

Franja de subtítulos, 3 fotogramas por segundo (para leer todo lo que se dice):
    python fotogramas.py <vídeo> <salida.jpg> --banda 0.68 0.82
    Los dos números son dónde empieza y dónde acaba la franja, de 0 (arriba) a 1 (abajo).
    Si el vídeo es largo salen varias hojas: salida-1.jpg, salida-2.jpg…
"""
import argparse, math, os, subprocess, sys
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8 (consola, archivos y ffmpeg)
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

def duracion(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True)
    try:
        return float(r.stdout.strip())
    except ValueError:
        return 60.0

def main():
    p = argparse.ArgumentParser()
    p.add_argument("video"); p.add_argument("salida")
    p.add_argument("--banda", nargs=2, type=float, metavar=("ARRIBA", "ABAJO"))
    p.add_argument("--fps", type=float, default=3.0)
    a = p.parse_args()
    base = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", a.video, "-an"]
    if not a.banda:
        n = max(1, math.ceil(duracion(a.video) / 3))
        filas = math.ceil(n / 4)
        vf = f"fps=1/3,scale=360:-2,tile=4x{filas}:padding=6"
        r = subprocess.run(base + ["-vf", vf, "-frames:v", "1", "-q:v", "4", a.salida])
        sys.exit(r.returncode)
    arriba, abajo = a.banda
    if not 0 <= arriba < abajo <= 1:
        sys.exit("La franja tiene que ir de 0 a 1 y empezar antes de acabar.")
    por_hoja, columnas = 90, 3            # las tiras se leen como un texto: de izquierda a derecha y de arriba abajo
    raiz, ext = os.path.splitext(a.salida)
    vf = (f"fps={a.fps},crop=iw:ih*{abajo - arriba:.4f}:0:ih*{arriba:.4f},scale=420:-2,"
          f"tile={columnas}x{por_hoja // columnas}:padding=4:color=white")
    r = subprocess.run(base + ["-vf", vf, "-q:v", "3", f"{raiz}-%d{ext or '.jpg'}"])
    sys.exit(r.returncode)

if __name__ == "__main__":
    main()
