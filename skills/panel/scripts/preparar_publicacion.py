"""Prepara una carpeta con el panel y TODOS sus archivos, tal como hay que publicarlos, y dice cómo publicarla.

Uso: python preparar_publicacion.py <carpeta de destino>

La herramienta que publica el panel solo acepta archivos de la carpeta de trabajo o de la carpeta temporal de la sesión,
no de la carpeta del plugin. Este programa copia ahí el panel y sus archivos (datos, muestras de voz, música y letra) con
los nombres exactos que la página espera, y escribe la lista en <destino>/archivos.json. Así no se queda ninguno sin
publicar: si faltan los mp3, las voces y la música del panel no suenan.

Después: publica <destino>/panel.html con la herramienta Artifact, pasando `root` = <destino> y `files` = la lista de
archivos.json (rutas relativas, siempre con barras normales «/», también en Windows).
"""
import json, os, shutil, subprocess, sys
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

def main():
    if len(sys.argv) != 2: sys.exit(__doc__)
    aqui = os.path.dirname(os.path.abspath(__file__)); assets = os.path.join(aqui, "..", "assets"); dest = os.path.abspath(sys.argv[1])
    subprocess.run([sys.executable, os.path.join(aqui, "datos.py")], check=True, capture_output=True)      # data.json al día
    os.makedirs(dest, exist_ok=True)
    shutil.copy(os.path.join(assets, "panel.html"), os.path.join(dest, "panel.html"))
    archivos = []
    def pon(origen, ruta):                                # ruta publicada, siempre con «/»
        if not os.path.isfile(origen): return
        d = os.path.join(dest, *ruta.split("/")); os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy(origen, d); archivos.append(ruta)
    pon(os.path.join(assets, "data.json"), "data.json")
    pon(os.path.join(assets, "fonts", "UniSansHeavyItalic.otf"), "fonts/UniSansHeavyItalic.otf")
    for carpeta in ("voces-master", "musica", os.path.join("musica", "lib")):
        d = os.path.join(assets, carpeta)
        if not os.path.isdir(d): continue
        for f in sorted(os.listdir(d)):
            if f.lower().endswith((".mp3", ".json")): pon(os.path.join(d, f), carpeta.replace(os.sep, "/") + "/" + f)
    json.dump(archivos, open(os.path.join(dest, "archivos.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=0)
    voces = sum(a.startswith("voces-master/") and a.endswith(".mp3") for a in archivos); mus = sum(a.startswith("musica/") and a.endswith(".mp3") for a in archivos)
    print(f"Listo en {dest}: panel.html y {len(archivos)} archivos ({voces} muestras de voz, {mus} de música).")
    print("Publica panel.html con root = esa carpeta y files = la lista de archivos.json (son rutas relativas con «/»).")
    print("Después comprueba con la lista de archivos del artefacto que están los", len(archivos), "y vuelve a publicar los que falten.")

if __name__ == "__main__":
    main()
