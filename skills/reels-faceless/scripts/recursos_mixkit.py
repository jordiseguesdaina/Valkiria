"""Busca y descarga vídeos de recurso gratuitos de Mixkit (sin cuenta), para cuando Pexels no deja descargar.

Uso: python recursos_mixkit.py <tema en inglés, con guiones> <carpeta> [--n 3]
Ejemplo: python recursos_mixkit.py alarm-clock faceless/mi-reel/clips --n 2

Los guarda como m<número>.mp4 (1080p si lo hay; si no, 720p) e imprime la página de cada uno para recursos.md.
Casi todos son horizontales: el montador los recorta al centro. Mira un fotograma de cada uno antes de usarlo.
"""
import argparse, os, re, sys, urllib.request
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8 (consola, archivos y ffmpeg)
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

def baja(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read()

def main():
    p = argparse.ArgumentParser(); p.add_argument("tema"); p.add_argument("carpeta"); p.add_argument("--n", type=int, default=3)
    a = p.parse_args()
    try: html = baja(f"https://mixkit.co/free-stock-video/{a.tema.strip().lower().replace(' ', '-')}/").decode("utf-8", "ignore")
    except Exception as e: sys.exit(f"No he podido leer Mixkit ({e}).")
    ids = list(dict.fromkeys(re.findall(r"assets\.mixkit\.co/videos/(\d+)/\d+-\d+\.mp4", html)))
    if not ids: sys.exit("No hay vídeos de ese tema. Prueba con otra palabra, en inglés y en singular.")
    os.makedirs(a.carpeta, exist_ok=True); hechos = 0
    for i in ids:
        if hechos >= a.n: break
        for calidad in ("1080", "720"):
            try: datos = baja(f"https://assets.mixkit.co/videos/{i}/{i}-{calidad}.mp4")
            except Exception: continue
            if len(datos) > 100000:
                open(os.path.join(a.carpeta, f"m{i}.mp4"), "wb").write(datos); hechos += 1
                print(f"m{i}.mp4 ({calidad}p, {len(datos) // 1024} KB) · https://mixkit.co/free-stock-video/{i}/"); break
    print(f"{hechos} vídeos en {a.carpeta}")

if __name__ == "__main__":
    main()
