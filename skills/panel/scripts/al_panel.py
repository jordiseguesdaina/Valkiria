"""Prepara un archivo de audio para subirlo al Panel Valkiria (lo contrario de del_panel.py).

Uso: python al_panel.py <audio> <salida.json>

El almacén del panel no admite audio tal cual: se guarda como JSON con el contenido en base64,
{"nombre": "cancion.mp3", "tipo": "audio/mpeg", "parte": 1, "total": 1, "b64": "..."}. Sube después ese JSON como archivo
del panel (herramienta Artifact, `asset: true`) y apunta su id en el estilo. Máximo 14 MB de audio.
"""
import base64, json, mimetypes, os, sys
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8 (consola, archivos y ffmpeg)
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

def main():
    if len(sys.argv) != 3: sys.exit(__doc__)
    origen, salida = sys.argv[1], sys.argv[2]
    if not os.path.isfile(origen): sys.exit(f"No encuentro {origen}")
    if os.path.getsize(origen) > 14 * 1024 * 1024: sys.exit("Pesa más de 14 MB: pásalo a mp3 a 128 kbps o recórtalo.")
    tipo = mimetypes.guess_type(origen)[0] or "audio/mpeg"
    datos = {"nombre": os.path.basename(origen), "tipo": tipo, "parte": 1, "total": 1, "b64": base64.b64encode(open(origen, "rb").read()).decode()}
    json.dump(datos, open(salida, "w", encoding="utf-8"))
    print(f"{salida}: {os.path.getsize(salida) // 1024} KB, listo para subir al panel como «{datos['nombre']}».")

if __name__ == "__main__":
    main()
