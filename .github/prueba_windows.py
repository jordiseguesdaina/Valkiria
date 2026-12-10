"""Prueba de humo de los scripts del plugin en el ordenador donde se ejecute (pensada para Windows, vale en cualquiera).
Uso: python .github/prueba_windows.py [--clonada]     Trabaja en una carpeta con espacios, eñe y tilde a propósito."""
import json, os, shutil, subprocess, sys, tempfile, time
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
F = os.path.join(RAIZ, "skills", "reels-faceless", "scripts"); I = os.path.join(RAIZ, "skills", "investigar-competencia", "scripts"); P = os.path.join(RAIZ, "skills", "panel", "scripts")
T = os.path.join(tempfile.gettempdir(), "prueba ñ vídeo"); shutil.rmtree(T, ignore_errors=True); os.makedirs(os.path.join(T, "clips"))
res = []
def paso(nombre, cmd, existe=None, cwd=T):
    t0 = time.time()
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    ok = r.returncode == 0 and (existe is None or (os.path.exists(os.path.join(cwd, existe)) and os.path.getsize(os.path.join(cwd, existe)) > 50))
    res.append((nombre, ok, time.time() - t0))
    print(f"{'OK   ' if ok else 'FALLA'} {nombre} ({time.time()-t0:.0f} s)", flush=True)
    cola = ((r.stdout or "") + (r.stderr or "")).strip().splitlines()
    for l in (cola[-25:] if not ok else cola[-6:] if "clonada" in nombre else cola[-2:]): print("      " + l, flush=True)
    return ok
py = [sys.executable]
ff = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"]
# TEXTO = "Hola, ¿qué tal? Esto es una prueba del montaje en este ordenador. El cliente dice que se lo hacen más barato en otro sitio. No discutas, pregúntale qué le ofrecen exactamente por ese precio. Mañana seguimos con el año nuevo y el pingüino."
print(sys.platform, sys.version.split()[0], flush=True)
paso("ffmpeg con subtítulos", py + ["-c", "import subprocess,sys; o=subprocess.run(['ffmpeg','-hide_banner','-filters'],capture_output=True,text=True).stdout; sys.exit(0 if ' subtitles ' in o else 1)"])
# La voz de las pruebas: la muestra de una voz de la librería (así se prueba también la descarga de Drive)
import urllib.request
_cat = json.load(open(os.path.join(RAIZ, "skills", "panel", "assets", "voces-master", "catalogo.json"), encoding="utf-8"))["voces"][0]
try:
    open(os.path.join(T, "muestra.mp3"), "wb").write(urllib.request.urlopen(urllib.request.Request(f"https://drive.usercontent.google.com/download?id={_cat['drive_id']}&export=download", headers={"User-Agent": "Mozilla/5.0"}), timeout=120).read())
except Exception as e: print("no se pudo bajar la muestra:", e)
paso("muestra de voz de la librería (Drive)", ff + ["-i", "muestra.mp3", "-t", "20", "-b:a", "128k", "voz.mp3"], "voz.mp3")
paso("palabras (faster-whisper)", py + [os.path.join(F, "palabras.py"), "voz.mp3", "palabras.json", "--idioma", "es"], "palabras.json")
paso("clip vertical de prueba", ff + ["-f", "lavfi", "-i", "testsrc2=s=1080x1920:r=30:d=8", "-pix_fmt", "yuv420p", "clips/vertical.mp4"], "clips/vertical.mp4")
paso("clip horizontal de prueba", ff + ["-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=25:d=8", "-pix_fmt", "yuv420p", "clips/horizontal.mp4"], "clips/horizontal.mp4")
paso("foto de prueba", ff + ["-f", "lavfi", "-i", "testsrc2=s=1200x1600:d=1", "-frames:v", "1", "clips/foto ñ.jpg"], "clips/foto ñ.jpg")
paso("música de la librería (musica.py)", py + [os.path.join(F, "musica.py"), "motivacional", "musica.mp3"], "musica.mp3")
paso("vídeos de Mixkit (recursos_mixkit.py)", py + [os.path.join(F, "recursos_mixkit.py"), "office", "mixkit", "--n", "1"])
plan = {"voz": "voz.mp3", "palabras": "palabras.json", "destacar": ["negocio", "muchos años"], "formato": "vertical", "ambiente": "motivacional",
        "estilo": {"subtitulos": "#ffffff", "corporativo": "#ff0000", "letra": "Uni Sans Heavy Italic"},
        "planos": [{"recurso": "clips/vertical.mp4", "desde": 1, "dur": 4}, {"recurso": "clips/horizontal.mp4", "desde": 1, "dur": 4}, {"recurso": "clips/foto ñ.jpg", "dur": 4}, {"recurso": "clips/vertical.mp4", "desde": 3, "dur": 4}]}
if os.path.exists(os.path.join(T, "musica.mp3")): plan["musica"] = "musica.mp3"
json.dump(plan, open(os.path.join(T, "plan.json"), "w", encoding="utf-8"), ensure_ascii=False)
paso("revisión de recursos propios (recursos_propios.py)", py + [os.path.join(F, "recursos_propios.py"), "clips", "--hoja", "tramos ñ.jpg"], "tramos ñ.jpg")
paso("storyboard del reel sin cara", py + [os.path.join(F, "faceless.py"), "plan.json", "x.mp4", "--storyboard", "storyboard.jpg"], "storyboard.jpg")
paso("montaje del reel sin cara (faceless.py)", py + [os.path.join(F, "faceless.py"), "plan.json", "reel ñ.mp4"], "reel ñ.mp4")
paso("revisión del reel (revisar.py)", py + [os.path.join(F, "revisar.py"), "reel ñ.mp4", "revision"], "revision/hoja-1.jpg")
# Vídeo de una persona hablando: se monta con cortes y subtítulos (lo que usa editor-reels)
paso("bruto de prueba con voz", ff + ["-f", "lavfi", "-i", "testsrc2=s=1920x1080:r=30:d=60", "-i", "voz.mp3", "-shortest", "-pix_fmt", "yuv420p", "-c:a", "aac", "bruto.mp4"], "bruto.mp4")
try: dur = json.load(open(os.path.join(T, "palabras.json"), encoding="utf-8"))["duracion"]
except Exception: dur = 10
json.dump({"tramos": [[0.0, round(dur * 0.45, 2)], [round(dur * 0.55, 2), round(dur, 2)]]}, open(os.path.join(T, "cortes.json"), "w", encoding="utf-8"))
json.dump({"subtitulos": "#FFFFFF", "corporativo": "#FFD400"}, open(os.path.join(T, "estilo.json"), "w", encoding="utf-8"))
paso("limpieza de voz (limpiar_voz.py)", py + [os.path.join(F, "limpiar_voz.py"), "bruto.mp4", "bruto limpio ñ.mp4"], "bruto limpio ñ.mp4")
paso("montaje con cortes (montar.py)", py + [os.path.join(F, "montar.py"), "bruto.mp4", "cortes.json", "palabras.json", "editado.mp4", "--destacar", "negocio|muchos años", "--estilo", "estilo.json", "--formato", "vertical", "--centro", "0.5"], "editado.mp4")
if os.path.exists(os.path.join(T, "musica.mp3")): paso("música de fondo en un vídeo montado (musica_fondo.py)", py + [os.path.join(F, "musica_fondo.py"), "editado.mp4", "musica.mp3", "editado con música ñ.mp4"], "editado con música ñ.mp4")
# Panel: audio a JSON y vuelta
paso("audio al panel (al_panel.py)", py + [os.path.join(P, "al_panel.py"), "voz.mp3", "canción.json"], "canción.json")
paso("audio del panel (del_panel.py)", py + [os.path.join(F, "del_panel.py"), "vuelta", "canción.json"], "vuelta/voz.mp3")
paso("datos del panel (datos.py)", py + [os.path.join(P, "datos.py")])
paso("panel con todos sus archivos (preparar_publicacion.py)", py + [os.path.join(RAIZ, "skills", "panel", "scripts", "preparar_publicacion.py"), "publicar ñ"], "publicar ñ/voces-master/hombre-neutra.mp3")
# Investigar competencia
os.makedirs(os.path.join(T, "audio"), exist_ok=True)
paso("audio a WAV", ff + ["-i", "voz.mp3", "-ac", "1", "-ar", "16000", "audio/reel1.wav"], "audio/reel1.wav")
paso("transcribir reels (transcribir.py)", py + [os.path.join(I, "transcribir.py"), "audio", "transcripciones"], "transcripciones/reel1.txt")
paso("hoja de fotogramas (fotogramas.py)", py + [os.path.join(I, "fotogramas.py"), "reel ñ.mp4", "hoja.jpg"], "hoja.jpg")
open(os.path.join(T, "imagenes.txt"), "w", encoding="utf-8").write("u_prueba https://www.python.org/static/img/python-logo.png\n")
paso("miniaturas (miniaturas.py)", py + [os.path.join(I, "miniaturas.py"), "imagenes.txt", "miniaturas"])
if "--clonada" in sys.argv:
    paso("voz de la librería clonada (voz_clonada.py --voz)", py + [os.path.join(F, "voz_clonada.py"), "Hola, esto es una prueba corta de la voz de la librería.", "clonada.mp3", "--voz", "mujer-neutra"], "clonada.mp3")
mal = [n for n, ok, _ in res if not ok]
print(f"\n{len(res) - len(mal)} de {len(res)} pasos bien." + (" Fallan: " + "; ".join(mal) if mal else ""), flush=True)
sys.exit(1 if mal else 0)
