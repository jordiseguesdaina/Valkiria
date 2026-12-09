"""Revisa los vídeos de recurso del propio alumno y apunta qué tramos de cada uno se pueden usar.

Uso: python recursos_propios.py <carpeta o vídeo> [--hoja hoja.jpg] [--rehacer]

Mide en cada vídeo, 12 veces por segundo, cuánto tiembla y cuánto se mueve la cámara, si la imagen está nítida y si
está muy oscura o quemada, y dónde hay una persona (la cara, o el cuerpo si está de espaldas o lejos). Con eso apunta los tramos utilizables (cámara quieta o con movimiento
suave, imagen enfocada), si tienen algo de temblor y, si sale una persona, por dónde va, para que el recorte vertical
de un vídeo horizontal la siga. Un vídeo sin nadie (unas manos tecleando, un paisaje) vale igual: solo cuenta que esté
estable y nítido.

No crea ni toca nada en la carpeta del alumno: la ficha de cada vídeo se guarda en ~/.valkiria/recursos y sirve para
todos los reels siguientes; solo se vuelve a medir un vídeo si ha cambiado. faceless.py lee esas fichas al montar.
Necesita opencv y numpy: python -m pip install "opencv-python-headless<5" numpy
"""
import argparse, hashlib, json, os, subprocess, sys, urllib.request
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

VERSION = 7
FPS = 12                       # medidas por segundo
LADO = 640                     # lado largo al que se mide
VID = (".mp4", ".mov", ".m4v", ".mkv", ".webm", ".avi", ".mts")
CASA = os.path.join(os.path.expanduser("~"), ".valkiria")
ZOO = "https://github.com/opencv/opencv_zoo/raw/main/models/"
YUNET = ZOO + "face_detection_yunet/face_detection_yunet_2023mar.onnx"
NANODET = ZOO + "object_detection_nanodet/object_detection_nanodet_2022nov.onnx"

P = dict(
    temblor_max=2.0,     # % del ancho: sacudida (salto de un fotograma al siguiente) por encima de la cual ese momento no vale
    vel_max=35.0,        # % del ancho por segundo: barrido demasiado rápido
    acel_max=55.0,       # % del ancho por segundo²: tirón (cambio brusco de velocidad)
    nitidez_min=0.4,    # nitidez respecto a la habitual del propio vídeo: por debajo, desenfocado o movido
    luz_min=18, luz_max=238,
    min_s=2.0,           # un tramo más corto no sirve para un plano
    margen_s=0.15,       # se recorta a cada lado del tramo
    estab_desde=0.12,    # % del ancho: temblor a partir del cual el tramo se estabiliza al montar
    persona_min=0.35,    # parte del tramo con una persona detectada para decir que sale alguien
    de_pie_min=0.2,      # una persona de pie y entera cuenta desde esta parte del alto (el ponente en un plano general)
    prota_min=0.3,       # la persona a seguir ocupa al menos esta parte del alto (una cara cuenta como 6 veces su alto)
    quietos_min=0.12,     # si esta parte de los puntos no se mueve, la cámara está quieta aunque algo grande se mueva delante (unas manos)
)

def ficha_de(ruta):
    ruta = os.path.abspath(ruta)
    return os.path.join(CASA, "recursos", hashlib.sha1(os.path.normcase(ruta).encode("utf-8")).hexdigest()[:16] + ".json")

def lee(ruta):
    """La ficha guardada de un vídeo, o None si no hay o el vídeo ha cambiado."""
    try:
        f = json.load(open(ficha_de(ruta), encoding="utf-8")); st = os.stat(ruta)
        if f.get("version") == VERSION and f.get("bytes") == st.st_size and abs(f.get("fecha", 0) - st.st_mtime) < 2: return f
    except Exception: pass
    return None

def tramo_de(ficha, desde, dur):
    """El tramo utilizable que contiene (o más pisa) el trozo pedido, y cuánto del trozo cae dentro (0 a 1)."""
    mejor, parte = None, 0.0
    for t in ficha.get("tramos", []):
        p = max(0.0, min(desde + dur, t["hasta"]) - max(desde, t["desde"])) / max(dur, 0.01)
        if p > parte: mejor, parte = t, p
    return mejor, parte

def recorrido(ficha, desde, dur):
    """Por dónde va la persona (0 izquierda, 1 derecha) durante el trozo: lista de (segundo desde el inicio del trozo, x)."""
    pts = [(t - desde, x) for t, x in ficha.get("persona", []) if desde - 0.3 <= t <= desde + dur + 0.3]
    return pts

def _info(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation:format=duration", "-of", "json", video], capture_output=True, text=True)
    j = json.loads(r.stdout or "{}"); s = (j.get("streams") or [{}])[0]
    w, h = s.get("width", 0), s.get("height", 0)
    giro = 0
    for sd in s.get("side_data_list", []):
        if "rotation" in sd: giro = int(float(sd["rotation"]))
    if abs(giro) % 180 == 90: w, h = h, w
    return w, h, float((j.get("format") or {}).get("duration", 0) or 0)

def _detector(cv2, aw, ah):
    """Detector de caras: YuNet (se descarga una vez, 230 KB); si no se puede, el clásico que trae opencv."""
    try:
        y = cv2.FaceDetectorYN.create(_modelo(YUNET), "", (aw, ah), 0.6, 0.3, 50)
        def caras(bgr):
            _, r = y.detect(bgr)
            return [] if r is None else [(float(c[0]), float(c[1]), float(c[2]), float(c[3])) for c in r]
        return caras, "yunet"
    except Exception:
        h = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml"))
        return (lambda bgr: [tuple(map(float, c)) for c in h.detectMultiScale(cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY), 1.1, 6, minSize=(28, 28))]), "haar"

def _modelo(url):
    mod = os.path.join(CASA, "modelos", url.rsplit("/", 1)[1])
    if not os.path.exists(mod) or os.path.getsize(mod) < 100000:
        os.makedirs(os.path.dirname(mod), exist_ok=True); urllib.request.urlretrieve(url, mod)
    return mod

def _cuerpos(cv2, np):
    """Detector de personas enteras (de espaldas o lejos, donde no hay cara): NanoDet (se descarga una vez, 3,8 MB). None si no se puede."""
    try: red = cv2.dnn.readNet(_modelo(NANODET))
    except Exception: return None
    media, desv = np.array([103.53, 116.28, 123.675], np.float32), np.array([57.375, 57.12, 58.395], np.float32)
    def cuerpos(bgr):
        ah, aw = bgr.shape[:2]; k = 416 / max(aw, ah); nw, nh = int(aw * k), int(ah * k)
        x = np.zeros((416, 416, 3), np.float32); x[:nh, :nw] = (cv2.resize(bgr, (nw, nh)).astype(np.float32) - media) / desv
        red.setInput(cv2.dnn.blobFromImage(x)); outs = red.forward(red.getUnconnectedOutLayersNames()); res = []
        for o in range(0, len(outs) - 1, 2):
            cls, reg = outs[o][0], outs[o + 1][0]
            if cls.shape[1] != 80: cls, reg = reg, cls
            lado = int(round(cls.shape[0] ** 0.5)); paso = 416 / lado; p = cls[:, 0]
            for j in np.where(p > 0.4)[0]:
                d = reg[j].reshape(4, -1); e = np.exp(d - d.max(1, keepdims=True)); d = (e / e.sum(1, keepdims=True) * np.arange(d.shape[1])).sum(1) * paso
                cx, cy = (j % lado) * paso, (j // lado) * paso
                x1, y1, x2, y2 = (cx - d[0]) / k, (cy - d[1]) / k, (cx + d[2]) / k, (cy + d[3]) / k
                if (y2 - y1) > ah * 0.15: res.append((float(x1), float(y1), float(x2 - x1), float(y2 - y1), float(p[j])))
        return res
    return cuerpos

def _suave(np, v, sigma):
    if len(v) < 3 or sigma <= 0: return v.copy()
    r = int(max(1, round(sigma * 3))); k = np.exp(-0.5 * (np.arange(-r, r + 1) / sigma) ** 2); k /= k.sum()
    return np.convolve(np.pad(v, r, mode="edge"), k, mode="valid")

def _max_movil(np, v, r):
    if r <= 0 or len(v) == 0: return v
    p = np.pad(v, r, mode="edge"); return np.max(np.stack([p[i:i + len(v)] for i in range(2 * r + 1)]), axis=0)

def analiza(video):
    import cv2, numpy as np
    w, h, dur = _info(video)
    if not w or not h or dur <= 0: return None
    k = LADO / max(w, h); aw, ah = int(w * k) // 2 * 2, int(h * k) // 2 * 2
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-i", video, "-an", "-vf", f"fps={FPS},scale={aw}:{ah}:flags=area", "-pix_fmt", "bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    caras, cual = _detector(cv2, aw, ah); cuerpos = _cuerpos(cv2, np)
    tam = aw * ah * 3; prev = None; dx, dy, nit, luz, det, quietos = [], [], [], [], [], []
    ult = None; i = 0
    while True:
        buf = proc.stdout.read(tam)
        if len(buf) < tam: break
        bgr = np.frombuffer(buf, np.uint8).reshape(ah, aw, 3); gris = cv2.cvtColor(bgr, cv2.COLOR_BGR2GRAY)
        nit.append(float(cv2.Laplacian(gris, cv2.CV_32F).var())); luz.append(float(gris.mean()))
        t = (0.0, 0.0); q = 0.0
        if prev is not None:
            pts = cv2.goodFeaturesToTrack(prev, 300, 0.01, 12)
            if pts is not None and len(pts) >= 12:
                nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, gris, pts, None, winSize=(21, 21), maxLevel=3)
                ok = st.ravel() == 1
                if ok.sum() >= 12:
                    q = float((np.hypot(*(nxt[ok] - pts[ok]).reshape(-1, 2).T) < aw * 0.0012).mean())
                    m, _ = cv2.estimateAffinePartial2D(pts[ok], nxt[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
                    if m is not None: t = (float(m[0, 2]) / aw * 100, float(m[1, 2]) / aw * 100)
        dx.append(t[0]); dy.append(t[1]); quietos.append(q)
        if i % 2 == 0:                                   # personas 6 veces por segundo: la cara si se ve; si no, el cuerpo
            # candidatos con su tamaño «de cuerpo entero» (una cara equivale a unas 6 veces su alto), para comparar caras y cuerpos
            fs, bs = caras(bgr), (cuerpos(bgr) if cuerpos else [])
            # Una cara enorme lejos de una persona que está de pie es una pantalla del escenario, no el ponente: se sigue a la persona
            de_pie = [b for b in bs if b[3] >= b[2] * 1.5 and ah * P["de_pie_min"] <= b[3] <= ah * 0.8]
            antes = len(fs)
            if de_pie:
                fs = [f for f in fs if not (f[3] >= ah * 0.18 and all(abs(f[0] + f[2] / 2 - (b[0] + b[2] / 2)) > max(b[2], f[2] * 0.5) for b in de_pie))]
            pantalla = len(fs) < antes
            cs = [(c[0], c[1], c[2], c[3], c[3] * 6) for c in fs] + [(c[0], c[1], c[2], c[3], c[3]) for c in (de_pie if pantalla else bs)]
            cs = [c for c in cs if c[4] >= ah * (P["de_pie_min"] if pantalla else P["prota_min"])]   # el público de fondo no cuenta: tiene que ser alguien grande en el plano
            if cs:
                tope = max(c[4] for c in cs); cs = [c for c in cs if c[4] >= tope * 0.7]      # los protagonistas; entre ellos, el mismo de antes
                c = min(cs, key=lambda c: abs(c[0] + c[2] / 2 - ult)) if ult is not None and min(abs(c[0] + c[2] / 2 - ult) for c in cs) < aw * 0.15 else max(cs, key=lambda c: c[4])
                ult = c[0] + c[2] / 2
                # se apunta si es una cara grande suelta (puede ser una pantalla) o una persona de pie con pantalla detrás
                det.append((i / FPS, ult / aw, (c[1] + c[3] / 2) / ah, c[3] / ah, "pantalla" if pantalla else "cara" if (c[4] > c[3] and c[3] >= ah * 0.18) else "otro"))
        prev = gris; i += 1
    proc.wait(); n = i
    # Si en una parte del vídeo se ha visto a alguien de pie con una cara enorme en otro sitio, esa cara es una pantalla
    # en todo el vídeo: se descartan las veces que se siguió a la cara porque no se detectó a la persona
    if det and sum(d[4] == "pantalla" for d in det) >= 0.15 * len(det): det = [d for d in det if d[4] != "cara"]
    if n < FPS: return None
    dx, dy, nit, luz = (np.array(v, dtype=np.float64) for v in (dx, dy, nit, luz))
    # si durante un rato una parte de los puntos no se mueve nada, la cámara está quieta y lo que se mueve es algo grande
    # delante (unas manos tecleando): con la cámara en movimiento no se queda quieto ningún punto
    qm = np.array([np.median(quietos[max(0, j - FPS // 2):j + FPS // 2 + 1]) for j in range(n)])
    dx[qm >= P["quietos_min"]] = 0; dy[qm >= P["quietos_min"]] = 0
    cx, cy = np.cumsum(dx), np.cumsum(dy)
    sx, sy = _suave(np, cx, FPS * 0.4), _suave(np, cy, FPS * 0.4)             # el camino que la cámara «quería» hacer
    d2 = np.hypot(np.gradient(np.gradient(cx)), np.gradient(np.gradient(cy)))  # cambio brusco de un fotograma al siguiente: la sacudida (un movimiento suave no lo da)
    temblor = np.sqrt(_suave(np, d2 ** 2, FPS * 0.25))
    vx, vy = np.gradient(sx) * FPS, np.gradient(sy) * FPS
    vel = np.hypot(vx, vy); acel = np.hypot(np.gradient(vx), np.gradient(vy)) * FPS
    buena = max(float(np.percentile(nit, 60)), 1e-6); nrel = _suave(np, nit, 1.0) / buena
    vale = (temblor <= P["temblor_max"]) & (vel <= P["vel_max"]) & (acel <= P["acel_max"]) & (nrel >= P["nitidez_min"]) & (luz >= P["luz_min"]) & (luz <= P["luz_max"])
    # persona: recorrido de la cara, sin saltos sueltos
    persona = []
    if det:
        ts = np.array([d[0] for d in det]); xs = np.array([d[1] for d in det])
        if len(xs) >= 5: xs = np.array([np.median(xs[max(0, j - 2):j + 3]) for j in range(len(xs))])
        persona = [[round(float(t), 2), round(float(x), 4)] for t, x in zip(ts, xs)]
    tramos, j = [], 0
    while j < n:
        if not vale[j]: j += 1; continue
        e = j
        while e < n and vale[e]: e += 1
        a, b = j / FPS + P["margen_s"], e / FPS - P["margen_s"]
        if b - a >= P["min_s"]:
            s = slice(j, e); tem = float(np.percentile(temblor[s], 90))
            con = [d for d in det if a <= d[0] <= b]
            hay = len(con) >= P["persona_min"] * (b - a) * FPS / 2
            tramos.append({"desde": round(a, 2), "hasta": round(min(b, dur), 2), "temblor": round(tem, 3), "movimiento": round(float(np.median(vel[s])), 1),
                           "nitidez": round(float(np.median(nrel[s])), 2), "estabilizar": bool(tem >= P["estab_desde"]), "persona": bool(hay),
                           "nota": round(max(0.0, min(10.0, 10 - tem * 3.5 - float(np.median(vel[s])) * 0.08 - max(0.0, 0.9 - float(np.median(nrel[s]))) * 6)), 1)})
        j = e
    st = os.stat(video)
    return {"version": VERSION, "ruta": os.path.abspath(video), "bytes": st.st_size, "fecha": st.st_mtime, "ancho": w, "alto": h, "dur": round(dur, 2),
            "caras": cual, "tramos": tramos, "persona": persona,
            "descartado": round(max(0.0, dur - sum(t["hasta"] - t["desde"] for t in tramos)), 1)}

def sacudida(video, desde, dur, fps=30):
    """Lo que hay que mover el encuadre en cada fotograma del trozo para quitarle el temblor: lista de (x, y) en
    partes del ancho del vídeo. Es la diferencia entre el camino real de la cámara y ese mismo camino suavizado, así que
    un movimiento hecho a propósito se respeta. None si falta opencv o no se puede medir."""
    try: import cv2, numpy as np
    except Exception: return None
    w, h, _ = _info(video)
    if not w or not h: return None
    k = 480 / max(w, h); aw, ah = int(w * k) // 2 * 2, int(h * k) // 2 * 2
    proc = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", str(desde), "-t", str(dur), "-i", video, "-an", "-vf", f"fps={fps},scale={aw}:{ah}:flags=area", "-pix_fmt", "gray", "-f", "rawvideo", "-"], stdout=subprocess.PIPE)
    prev, dx, dy = None, [], []
    while True:
        buf = proc.stdout.read(aw * ah)
        if len(buf) < aw * ah: break
        gris = np.frombuffer(buf, np.uint8).reshape(ah, aw); t = (0.0, 0.0)
        if prev is not None:
            pts = cv2.goodFeaturesToTrack(prev, 300, 0.01, 10)
            if pts is not None and len(pts) >= 12:
                nxt, st, _ = cv2.calcOpticalFlowPyrLK(prev, gris, pts, None, winSize=(21, 21), maxLevel=3); ok = st.ravel() == 1
                if ok.sum() >= 12 and (np.hypot(*(nxt[ok] - pts[ok]).reshape(-1, 2).T) < aw * 0.0008).mean() < 0.3:      # si casi nada se mueve, la cámara está quieta
                    m, _ = cv2.estimateAffinePartial2D(pts[ok], nxt[ok], method=cv2.RANSAC, ransacReprojThreshold=1.5)
                    if m is not None: t = (float(m[0, 2]) / aw, float(m[1, 2]) / aw)
        dx.append(t[0]); dy.append(t[1]); prev = gris
    proc.wait()
    if len(dx) < fps // 2: return None
    cx, cy = np.cumsum(dx), np.cumsum(dy)
    # el contenido se ha desplazado (cx, cy) respecto al primer fotograma: el encuadre lo acompaña, menos el camino suavizado
    return [(float(a), float(b)) for a, b in zip(cx - _suave(np, cx, fps * 0.5), cy - _suave(np, cy, fps * 0.5))]

def revisa(video, rehacer=False):
    f = None if rehacer else lee(video)
    if f: return f, False
    f = analiza(video)
    if f:
        os.makedirs(os.path.dirname(ficha_de(video)), exist_ok=True)
        json.dump(f, open(ficha_de(video), "w", encoding="utf-8"), ensure_ascii=False)
    return f, True

def hoja(fichas, salida):
    """Una imagen con un fotograma del centro de cada tramo utilizable, con su vídeo y sus segundos."""
    import cv2, numpy as np
    celdas = []
    for f in fichas:
        for t in f["tramos"]:
            r = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{(t['desde'] + t['hasta']) / 2:.2f}", "-i", f["ruta"], "-frames:v", "1", "-vf", "scale=-2:270", "-f", "image2pipe", "-vcodec", "mjpeg", "-"], capture_output=True)
            img = cv2.imdecode(np.frombuffer(r.stdout, np.uint8), cv2.IMREAD_COLOR) if r.stdout else None
            if img is None: continue
            lienzo = np.full((320, 500, 3), 24, np.uint8); img = img[:, :500]
            lienzo[:270, (500 - img.shape[1]) // 2:(500 - img.shape[1]) // 2 + img.shape[1]] = img
            txt = f"{os.path.basename(f['ruta'])[:26]}  {t['desde']:.1f}-{t['hasta']:.1f}s  nota {t['nota']}" + ("  P" if t["persona"] else "") + ("  E" if t["estabilizar"] else "")
            cv2.putText(lienzo, txt.encode("ascii", "replace").decode(), (8, 302), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1, cv2.LINE_AA)
            celdas.append(lienzo)
    if not celdas: return False
    cols = min(4, len(celdas)); filas = -(-len(celdas) // cols)
    celdas += [np.full((320, 500, 3), 24, np.uint8)] * (cols * filas - len(celdas))
    img = np.vstack([np.hstack(celdas[r * cols:(r + 1) * cols]) for r in range(filas)])
    ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 82])
    if ok: open(salida, "wb").write(buf.tobytes())                      # así vale también con acentos en la ruta en Windows
    return bool(ok)

def main():
    p = argparse.ArgumentParser(); p.add_argument("origen"); p.add_argument("--hoja"); p.add_argument("--rehacer", action="store_true")
    a = p.parse_args()
    try: import cv2, numpy  # noqa
    except Exception: sys.exit('Falta opencv o numpy. Instálalos con: python -m pip install "opencv-python-headless<5" numpy')
    if os.path.isdir(a.origen):
        vids = sorted(os.path.join(d, f) for d, _, fs in os.walk(a.origen) for f in fs if f.lower().endswith(VID) and not f.startswith("."))
    else: vids = [a.origen]
    if not vids: sys.exit(f"No hay vídeos en {a.origen}")
    fichas, nuevos = [], 0
    for v in vids:
        f, nuevo = revisa(v, a.rehacer)
        if not f: print(f"  {v}: no se puede leer, lo salto."); continue
        fichas.append(f); nuevos += nuevo
        print(f"{v}  ({f['dur']:.1f} s, {f['ancho']}x{f['alto']})" + ("" if nuevo else "  [ya revisado]"))
        if not f["tramos"]: print("    ningún tramo utilizable (tiembla, va desenfocado o es muy corto)")
        for t in f["tramos"]:
            print(f"    desde {t['desde']:6.2f} hasta {t['hasta']:6.2f}  ({t['hasta'] - t['desde']:4.1f} s)  nota {t['nota']:4.1f}  " + ("cámara quieta" if t["movimiento"] < 1.5 else f"movimiento suave ({t['movimiento']:.0f} %/s)") + (", con algo de temblor" if t["estabilizar"] else "") + (", sale una persona (el recorte la sigue)" if t["persona"] else ", sin persona"))
    util = sum(t["hasta"] - t["desde"] for f in fichas for t in f["tramos"]); tot = sum(f["dur"] for f in fichas)
    print(f"\n{len(fichas)} vídeos ({nuevos} revisados ahora), {util:.0f} s utilizables de {tot:.0f} s. En el plan, pon cada plano dentro de uno de esos tramos («desde» y «dur»).")
    if a.hoja and hoja(fichas, os.path.abspath(a.hoja)): print(f"Hoja de tramos en {a.hoja} (P: sale una persona; E: con algo de temblor).")

if __name__ == "__main__":
    main()
