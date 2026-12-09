"""Descarga las fotos de perfil y las portadas de los reels y las deja pequeñas, listas para subir al panel.

Uso: python miniaturas.py <lista.txt> <carpeta_de_salida>

lista.txt: una línea por imagen, «nombre dirección». Los nombres que empiezan por u_ son fotos de perfil (salen a
120x120) y los que empiezan por r_ son portadas de reel (salen a 270x480). Ejemplo:
  u_drjulie https://scontent.cdninstagram.com/…
  r_DGVoS3dNsgC https://scontent.cdninstagram.com/…
La dirección de cada imagen es la etiqueta og:image de la página del perfil o del reel (ver navegador.js).
"""
import os, re, subprocess, sys, urllib.request
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8 (consola, archivos y ffmpeg)
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    os.makedirs(sys.argv[2], exist_ok=True); bien = 0
    for linea in open(sys.argv[1], encoding="utf-8").read().splitlines():
        if " " not in linea.strip(): continue
        nombre, url = linea.strip().split(" ", 1)
        if not url.startswith("https://"): print(f"  {nombre}: sin imagen"); continue
        nombre = re.sub(r"[^\w.-]", "_", nombre); tmp = os.path.join(sys.argv[2], nombre + ".orig")
        try:
            open(tmp, "wb").write(urllib.request.urlopen(urllib.request.Request(url.strip(), headers={"User-Agent": "Mozilla/5.0"}), timeout=40).read())
        except Exception as e: print(f"  {nombre}: no se ha podido descargar ({e})"); continue
        w, h = (120, 120) if nombre.startswith("u_") else (270, 480)
        r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", tmp, "-vf", f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}", "-frames:v", "1", "-q:v", "5", os.path.join(sys.argv[2], nombre + ".jpg")])
        os.remove(tmp); bien += r.returncode == 0
    print(f"{bien} miniaturas en {sys.argv[2]}")

if __name__ == "__main__":
    main()
