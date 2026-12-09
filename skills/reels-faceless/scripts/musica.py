"""Consigue la música de fondo de un reel: una canción de la librería del máster o, si no la hay, una pista libre de derechos de Mixkit.

Uso: python musica.py <estilo> <salida.mp3> [--pista ID] [--numero N] [--lista]

estilo: motivacional, epica, tranquila, alegre, energica, emotiva, corporativa, lofi, misterio, cinematografica o jazz
(los del panel), o cualquier «mood» de mixkit.co/free-stock-music en inglés (dramatic, fun, sad…).
--pista ID baja esa canción concreta de la librería (la que el alumno eligió en el panel; viene en estilo.musica_pista.id).
--lista solo enseña lo que hay. --numero elige una concreta de la lista (por defecto, una al azar).
Imprime de dónde sale la pista para apuntarla en recursos.md.

La librería está en ../../panel/assets/musica/catalogo.json; cada canción lleva su identificador de Google Drive
(`drive_id`). Las que aún no lo tienen no se pueden bajar: en ese caso se usa Mixkit con el mismo estilo.
"""
import argparse, json, os, random, re, sys, urllib.request
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8 (consola, archivos y ffmpeg)
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

ESTILOS = {"motivacional": "motivational", "epica": "cinematic", "épica": "cinematic", "tranquila": "calm", "alegre": "happy", "energica": "energetic", "enérgica": "energetic",
           "emotiva": "sentimental", "corporativa": "corporate", "lofi": "chill", "lo-fi": "chill", "misterio": "suspense", "cinematografica": "cinematic", "cinematográfica": "cinematic", "jazz": "jazz"}
SIN_TILDE = str.maketrans("áéíóú", "aeiou")
CATALOGO = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "panel", "assets", "musica", "catalogo.json")

def baja(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=60).read()

def es_audio(d):
    return len(d) > 50000 and (d[:3] == b"ID3" or (d[0] == 0xFF and d[1] & 0xE0 == 0xE0))

def de_drive(pista):
    """Devuelve los bytes del mp3 o None. Drive puede negar la descarga si ese día la ha bajado demasiada gente."""
    for url in (f"https://drive.usercontent.google.com/download?id={pista['drive_id']}&export=download", f"https://drive.google.com/uc?export=download&id={pista['drive_id']}"):
        try: d = baja(url)
        except Exception: continue
        if es_audio(d): return d
    return None

def libreria():
    try: return json.load(open(CATALOGO, encoding="utf-8")).get("pistas", [])
    except Exception: return []

def main():
    p = argparse.ArgumentParser(); p.add_argument("estilo"); p.add_argument("salida"); p.add_argument("--pista"); p.add_argument("--numero", type=int); p.add_argument("--lista", action="store_true")
    a = p.parse_args()
    cat = a.estilo.strip().lower().translate(SIN_TILDE).replace("lo-fi", "lofi")
    lib = libreria()
    if a.pista:
        mias = [x for x in lib if x["id"] == a.pista]
        if not mias: print(f"La canción «{a.pista}» no está en la librería; busco una de estilo {cat}.", file=sys.stderr)
        else: cat = mias[0]["categoria"]
    else: mias = [x for x in lib if x["categoria"] == cat]
    bajables = [x for x in mias if x.get("drive_id")]
    if a.lista and mias:
        print(f"{len(mias)} canciones de la librería en «{cat}»:\n" + "\n".join(f"  {n + 1}. {x['id']} · {x['nombre']} · {x['segundos']} s" + ("" if x.get("drive_id") else " (sin enlace todavía)") for n, x in enumerate(mias))); return
    if bajables and not a.lista:
        orden = [bajables[(a.numero - 1) % len(bajables)]] if a.numero else random.sample(bajables, len(bajables))
        for x in orden[:3]:
            d = de_drive(x)
            if d:
                open(a.salida, "wb").write(d)
                print(f"{a.salida}: «{x['nombre']}» ({x['id']}, {len(d) // 1024} KB), de la librería de música del Máster 1 Million."); return
        print("No he podido bajar la canción de la librería (Drive no responde o ha cortado las descargas por hoy); uso una de Mixkit del mismo estilo.", file=sys.stderr)
    elif mias and not a.lista:
        print("Las canciones de la librería de ese estilo aún no tienen enlace de descarga; uso una de Mixkit del mismo estilo.", file=sys.stderr)
    mood = ESTILOS.get(cat, cat)
    pistas = []
    for url in (f"https://mixkit.co/free-stock-music/mood/{mood}/", f"https://mixkit.co/free-stock-music/tag/{mood}/", "https://mixkit.co/free-stock-music/"):
        try: html = baja(url).decode("utf-8", "ignore")
        except Exception: continue
        pistas = list(dict.fromkeys(re.findall(r"https://assets\.mixkit\.co/music/\d+/\d+\.mp3", html)))
        if len(pistas) >= 3: break
    if not pistas: sys.exit("No he podido leer la biblioteca de música. Prueba otro estilo o pide al alumno que suba una pista.")
    if a.lista:
        print(f"{len(pistas)} pistas en {url}:\n" + "\n".join(f"  {n + 1}. {u}" for n, u in enumerate(pistas))); return
    elegida = pistas[(a.numero - 1) % len(pistas)] if a.numero else random.choice(pistas)
    datos = baja(elegida)
    if len(datos) < 50000: sys.exit("La pista ha llegado vacía. Prueba otro --numero.")
    open(a.salida, "wb").write(datos)
    print(f"{a.salida}: {elegida} ({len(datos) // 1024} KB), de {url} · Licencia gratuita de Mixkit.")

if __name__ == "__main__":
    main()
