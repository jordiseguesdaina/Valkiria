"""Reconstruye un archivo que el alumno subió al Panel Valkiria (un vídeo en trozos o su música).

Uso: python del_panel.py <carpeta_de_salida> <descarga1> [<descarga2> ...]

El panel guarda la música y los vídeos grandes como archivos JSON con el contenido en base64, en trozos:
{"nombre": "IMG_0042.MOV", "parte": 1, "total": 3, "b64": "..."}. Pásale todas las descargas (en cualquier orden) y
escribe el archivo original, con su nombre, en la carpeta de salida. Un vídeo subido «directo» ya es un mp4: no pasa por aquí.
"""
import base64, json, os, re, sys
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8 (consola, archivos y ffmpeg)
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

def main():
    if len(sys.argv) < 3: sys.exit(__doc__)
    destino, partes = sys.argv[1], []
    for f in sys.argv[2:]:
        try: partes.append(json.load(open(f, encoding="utf-8")))
        except Exception: sys.exit(f"{f} no es un trozo del panel.")
    total = partes[0].get("total", 1)
    partes.sort(key=lambda d: d.get("parte", 1))
    if [d.get("parte", 1) for d in partes] != list(range(1, total + 1)): sys.exit(f"Faltan trozos: hay {len(partes)} de {total}.")
    nombre = re.sub(r"[^\w.\- ]", "_", os.path.basename(partes[0].get("nombre") or "archivo")) or "archivo"
    os.makedirs(destino, exist_ok=True); salida = os.path.join(destino, nombre)
    with open(salida, "wb") as o:
        for d in partes: o.write(base64.b64decode(d["b64"]))
    print(f"{salida}: {os.path.getsize(salida) // 1024} KB, {total} trozo(s).")

if __name__ == "__main__":
    main()
