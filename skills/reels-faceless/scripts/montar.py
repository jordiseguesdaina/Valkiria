"""Monta el reel: une los tramos que se quedan, lo encuadra (vertical 1080x1920 u horizontal 1920x1080, 30 fps),
pone título y subtítulos y ajusta el sonido.

Uso:
  python montar.py <vídeo> <cortes.json> <palabras.json> <salida.mp4> [--titulo "LÍNEA 1|LÍNEA 2"] [--estilo estilo.json]
                   [--formato vertical|horizontal] [--centro auto|0.42]
                   [--destacar "GUÍA|visita mi perfil"] [--sin-textos] [--storyboard hoja.jpg]
                   [--y-titulo 0.17] [--y-subtitulos 0.58]     (altura del centro del texto, de 0 arriba a 1 abajo)

--storyboard no monta el reel: saca una hoja con un fotograma por tramo (con su título y su subtítulo) para enseñarla antes.
--centro: cuando el vídeo es más ancho que el formato pedido (un horizontal que se pasa a vertical) hay que recortar los
  lados. "auto" busca la cara y centra el recorte en ella (necesita opencv; si no la encuentra, recorta por el centro y
  lo avisa). Con un número (0 = borde izquierdo, 1 = borde derecho) se fija a mano.

Subtítulos: SIEMPRE en mayúsculas, blancos, con una sombra suave y sin contorno; de 1 a 3 palabras por bloque, siempre en
una sola línea, ligeramente por debajo del centro (58 % de la altura en vertical). Todos del mismo color (blanco si el
estilo no dice otro). No se destaca ninguna palabra, salvo las de --destacar.
--destacar: la palabra clave o la llamada a la acción que se dice en el vídeo («comenta GUÍA», «visita mi perfil»,
  «haz clic»), separadas por |. Esas palabras, y solo esas, salen en el color corporativo cuando se dicen.
estilo.json (todo opcional): {"subtitulos": "#FFFFFF", "corporativo": "#D7191F",
  "letra": "Uni Sans Heavy Italic" (una de assets/fonts) o la ruta a un .ttf/.otf, "tam_subtitulo": 86}
  subtitulos = color del texto; corporativo = color de las palabras de --destacar. Nunca se añade logo.
  (--titulo, --cta y los colores "principal"/"secundario" siguen existiendo para vídeos antiguos, pero ya no se usan.)
"""
import argparse, json, os, re, shutil, subprocess, sys, tempfile
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8 (consola, archivos y ffmpeg)
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
if sys.platform == "darwin" and os.path.isdir("/opt/homebrew/opt/ffmpeg-full/bin"):   # Mac: el ffmpeg normal de Homebrew ya no pone subtítulos; el completo sí
    os.environ["PATH"] = "/opt/homebrew/opt/ffmpeg-full/bin" + os.pathsep + os.environ.get("PATH", "")

AQUI = os.path.dirname(os.path.abspath(__file__))
LETRAS = os.path.join(AQUI, "..", "assets", "fonts")
LETRA = os.path.join(LETRAS, "UniSansHeavyItalic.otf")
W, H = 1080, 1920

def fija_formato(formato):
    """vertical = 1080x1920, horizontal = 1920x1080."""
    global W, H
    W, H = (1920, 1080) if formato == "horizontal" else (1080, 1920)

def contraste(hexa):
    """Negro o blanco, lo que mejor se lea encima de ese color."""
    h = hexa.lstrip("#"); r, g, b = (int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))
    return "#111111" if 0.299 * r + 0.587 * g + 0.114 * b > 0.55 else "#FFFFFF"

def familia(ruta):
    """Nombre de familia que lleva dentro el archivo de letra (es el que hay que escribir en los subtítulos)."""
    import struct
    try:
        d = open(ruta, "rb").read(); n = struct.unpack(">H", d[4:6])[0]; mejor = None
        for i in range(n):
            tag, _, off, _l = struct.unpack(">4sIII", d[12 + 16 * i:28 + 16 * i])
            if tag != b"name": continue
            cnt, so = struct.unpack(">HH", d[off + 2:off + 6])
            for j in range(cnt):
                pid, _e, _lg, nid, ln, o = struct.unpack(">6H", d[off + 6 + 12 * j:off + 18 + 12 * j])
                if nid != 1: continue
                raw = d[off + so + o:off + so + o + ln]
                txt = raw.decode("utf-16-be") if pid in (0, 3) else raw.decode("latin-1")
                if pid == 3: return txt
                mejor = mejor or txt
        if mejor: return mejor
    except Exception: pass
    return os.path.splitext(os.path.basename(ruta))[0]

def medidor(ruta):
    """Devuelve una función que mide el ancho de un texto con esa letra, en «emes» (multiplícalo por el tamaño)."""
    import struct
    try:
        d = open(ruta, "rb").read(); n = struct.unpack(">H", d[4:6])[0]; T = {}
        for i in range(n):
            tag, _, off, ln = struct.unpack(">4sIII", d[12 + 16 * i:28 + 16 * i]); T[tag] = off
        upm = struct.unpack(">H", d[T[b"head"] + 18:T[b"head"] + 20])[0]
        nh = struct.unpack(">H", d[T[b"hhea"] + 34:T[b"hhea"] + 36])[0]
        adv = [struct.unpack(">H", d[T[b"hmtx"] + 4 * i:T[b"hmtx"] + 4 * i + 2])[0] for i in range(nh)]
        c = T[b"cmap"]; sub = None
        for i in range(struct.unpack(">H", d[c + 2:c + 4])[0]):
            pid, eid, so = struct.unpack(">HHI", d[c + 4 + 8 * i:c + 12 + 8 * i])
            if struct.unpack(">H", d[c + so:c + so + 2])[0] == 4 and (sub is None or pid == 3): sub = c + so
        if sub is None: raise ValueError
        sx2 = struct.unpack(">H", d[sub + 6:sub + 8])[0]; ns = sx2 // 2
        u = lambda o, k: struct.unpack(">H", d[o + 2 * k:o + 2 * k + 2])[0]
        fin, ini, dl, ro = sub + 14, sub + 16 + sx2, sub + 16 + 2 * sx2, sub + 16 + 3 * sx2
        def glifo(ch):
            for k in range(ns):
                if u(fin, k) >= ch:
                    if u(ini, k) > ch: return 0
                    r = u(ro, k)
                    if r == 0: return (ch + u(dl, k)) & 0xFFFF
                    g = struct.unpack(">H", d[ro + 2 * k + r + 2 * (ch - u(ini, k)):][:2])[0]
                    return (g + u(dl, k)) & 0xFFFF if g else 0
            return 0
        return lambda txt: sum(adv[min(glifo(ord(ch)), nh - 1)] for ch in txt) / upm
    except Exception:
        return lambda txt: 0.56 * len(txt)

def lee_estilo(origen, raiz="."):
    """Devuelve el estilo completo (con sus valores por defecto) a partir de la ruta de un estilo.json, un dict o nada."""
    e = {}
    if isinstance(origen, dict): e = dict(origen)
    elif origen:
        e = json.load(open(origen, encoding="utf-8")); raiz = os.path.dirname(os.path.abspath(origen))
    ok = lambda c: isinstance(c, str) and re.fullmatch(r"#?[0-9a-fA-F]{6}", c.strip())
    for k in ("principal", "secundario", "acento", "subtitulos", "corporativo"):
        e[k] = ("#" + e[k].strip().lstrip("#")) if ok(e.get(k)) else None
    e["subtitulos"] = e["subtitulos"] or "#FFFFFF"
    e["corporativo"] = e["corporativo"] or e["acento"]          # los estilos antiguos lo llamaban acento
    e["principal"] = e["principal"] or "#FFFFFF"
    e["secundario"] = e["secundario"] or e["principal"]
    letra = (e.get("letra") or "Uni Sans Heavy Italic").strip()
    ruta = letra if os.path.isabs(letra) else os.path.join(raiz, letra)
    if not os.path.isfile(ruta):
        clave = re.sub(r"[^a-z0-9]", "", letra.lower())
        cand = [f for f in sorted(os.listdir(LETRAS)) if re.sub(r"[^a-z0-9]", "", os.path.splitext(f)[0].lower()) == clave]
        cand = cand or [f for f in sorted(os.listdir(LETRAS)) if clave and re.sub(r"[^a-z0-9]", "", f.lower()).startswith(clave)]
        if cand: ruta = os.path.join(LETRAS, cand[0])
        else:
            print(f"Aviso: no encuentro la letra «{letra}»; uso Uni Sans Heavy Italic.", file=sys.stderr); ruta = LETRA
    e["ruta_letra"] = ruta; e["nombre_letra"] = familia(ruta)
    horiz = W > H
    e.setdefault("tam_subtitulo", 66 if horiz else 86); e.setdefault("tam_titulo", 84 if horiz else 104)
    return e

def duracion_video(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", video], capture_output=True, text=True)
    try: return float(r.stdout.strip())
    except ValueError: return 0.0

def tamano_visible(video):
    """Ancho y alto tal como se ve el vídeo (contando el giro del móvil)."""
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height:stream_side_data=rotation:stream_tags=rotate", "-of", "json", video], capture_output=True, text=True)
    st = (json.loads(r.stdout or "{}").get("streams") or [{}])[0]
    w, h = st.get("width", 0), st.get("height", 0)
    giro = 0
    for sd in st.get("side_data_list", []):
        if "rotation" in sd: giro = int(float(sd["rotation"]))
    giro = giro or int(float((st.get("tags") or {}).get("rotate", 0) or 0))
    return (h, w) if abs(giro) % 180 == 90 else (w, h)

def centro_cara(video, tmp):
    """Busca la cara en 8 fotogramas y devuelve dónde está de izquierda (0) a derecha (1), o None si no puede."""
    try:
        import cv2                                       # python -m pip install "opencv-python-headless<5"
        det = cv2.CascadeClassifier(os.path.join(cv2.data.haarcascades, "haarcascade_frontalface_default.xml"))
    except Exception: return None
    dur = duracion_video(video); xs = []
    for i in range(8):
        f = os.path.join(tmp, f"cara{i}.jpg")
        subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-ss", f"{dur * (i + 1) / 9:.2f}", "-i", video, "-frames:v", "1", "-vf", "scale=960:-2", f])
        img = cv2.imread(f)
        if img is None: continue
        caras = det.detectMultiScale(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), 1.1, 6, minSize=(60, 60))
        if len(caras):
            x, y, w, h = max(caras, key=lambda c: c[2] * c[3]); xs.append((x + w / 2) / img.shape[1])
    if len(xs) < 2: return None
    xs.sort(); return xs[len(xs) // 2]

def encuadre(video, centro, tmp):
    """Filtro que lleva el vídeo a WxH. Devuelve (filtro, aviso)."""
    sw, sh = tamano_visible(video)
    if not sw or not sh: return f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1", ""
    origen, destino = sw / sh, W / H
    if origen > destino * 1.02:                         # sobra por los lados: se recorta centrando en la persona
        aviso = ""
        if centro in (None, "auto"):
            cx = centro_cara(video, tmp)
            if cx is None:
                cx = 0.5; aviso = "No he podido encontrar la cara (falta opencv, que se instala con python -m pip install 'opencv-python-headless<5', o no se ve de frente): recorto por el centro. Mira el storyboard y, si la persona no queda centrada, repite con --centro 0.35 (más a la izquierda) o 0.65 (más a la derecha)."
            else: aviso = f"Recorte centrado en la cara (a {cx:.2f} del ancho)."
        else: cx = float(centro)
        ancho = sw * H / sh
        x = int(min(max(cx * ancho - W / 2, 0), ancho - W))
        return f"scale=-2:{H},crop={W}:{H}:{x}:0,setsar=1", aviso
    if origen < destino * 0.75:                         # vertical dentro de un horizontal: entero, con el fondo desenfocado
        return (f"split[bg][fg];[bg]scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},gblur=sigma=40,eq=brightness=-0.12[bg2];"
                f"[fg]scale=-2:{H}[fg2];[bg2][fg2]overlay=(W-w)/2:0,setsar=1"), "El vídeo es vertical y se ha pedido horizontal: va entero en el centro, con el fondo desenfocado."
    return f"scale={W}:{H}:force_original_aspect_ratio=increase,crop={W}:{H},setsar=1", ""

def ass_color(hexa):                                  # "#RRGGBB" -> &H00BBGGRR
    h = hexa.lstrip("#"); return f"&H00{h[4:6]}{h[2:4]}{h[0:2]}".upper()

def t_ass(s):
    s = max(0.0, s); h = int(s // 3600); m = int(s % 3600 // 60); return f"{h}:{m:02d}:{s % 60:05.2f}"

def sonda(video):
    r = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=color_transfer,width,height", "-of", "json", video], capture_output=True, text=True)
    return (json.loads(r.stdout or "{}").get("streams") or [{}])[0]

def a_salida(palabras, tramos, descartado):
    """Pasa los tiempos de cada palabra del vídeo original al vídeo montado.

    Solo se pierden las palabras de las tomas descartadas. Si la transcripción colocó una palabra dentro de una pausa
    recortada (pasa cerca de los silencios), no se pierde: se pega al tramo que se queda más cercano.
    """
    bases, base = [], 0.0
    for a, b in tramos:
        bases.append(base); base += b - a
    out = []
    for w in palabras:
        medio = (w["i"] + w["f"]) / 2
        if any(x <= medio < y for x, y in descartado): continue
        k = next((n for n, (a, b) in enumerate(tramos) if a <= medio < b), None)
        if k is None:                                   # cayó en una pausa recortada: al tramo más cercano
            k = min(range(len(tramos)), key=lambda n: min(abs(medio - tramos[n][0]), abs(medio - tramos[n][1])))
        a, b = tramos[k]
        i = bases[k] + min(max(w["i"], a), b) - a; f = bases[k] + min(max(w["f"], a), b) - a
        out.append({"w": w["w"], "i": i, "f": max(f, i + 0.12), "t": k})
    out.sort(key=lambda w: (w["t"], w["i"]))
    for n, w in enumerate(out):
        w["corte"] = n == 0 or out[n - 1]["t"] != w["t"]
        if n and w["i"] < out[n - 1]["i"]: w["i"] = out[n - 1]["i"]
    return out, base

MAX_PALABRAS = 3            # como mucho, tres palabras a la vez en pantalla

def cabe_en_linea(est):
    """Función que dice si un grupo de palabras cabe en una línea con la letra a su tamaño (el tamaño no se toca nunca)."""
    mide = medidor(est["ruta_letra"]); ts = est["tam_subtitulo"]; hueco = W - 2 * int(W * 0.075)
    def cabe(b):
        t = " ".join(re.sub(r"[.,;:]+$", "", w["w"]).upper() for w in b)
        return mide(t) * ts + 2 * len(t) <= hueco
    return cabe

def bloques(pal, est=None):
    """Agrupa en bloques cortos (de 1 a 3 palabras) cortando en la puntuación y en las pausas. Con `est`, los bloques que
    no caben en una línea con la letra a su tamaño se parten en otros más cortos: la letra nunca se encoge."""
    res, cur = [], []
    def cierra():
        if cur: res.append(list(cur)); cur.clear()
    cabe = cabe_en_linea(est) if est else (lambda b: True)
    for k, w in enumerate(pal):
        if cur and not cabe(cur + [w]): cierra()          # la palabra que no cabe abre bloque nuevo
        cur.append(w)
        sig = pal[k + 1] if k + 1 < len(pal) else None
        fin_frase = bool(re.search(r"[.!?…]$", w["w"])); coma = bool(re.search(r"[,;:]$", w["w"]))
        pausa = sig is not None and sig["i"] - w["f"] > 0.35
        salto = sig is not None and sig.get("corte")          # después viene un corte del montaje
        if sig is None or fin_frase or salto or len(cur) >= MAX_PALABRAS or coma or (len(cur) >= 2 and pausa):
            cierra()
    cierra()
    # un bloque de una sola palabra se pega al anterior si cabe
    limpio = []
    for b in res:
        previo_cerrado = bool(limpio) and bool(re.search(r"[.!?…]$", limpio[-1][-1]["w"]))
        if limpio and len(b) == 1 and len(limpio[-1]) < MAX_PALABRAS and sum(len(x['w']) for x in limpio[-1]) + len(b[0]['w']) < 24 and not previo_cerrado and not b[0].get("corte") and b[0]["i"] - limpio[-1][-1]["f"] < 0.35 and cabe(limpio[-1] + b): limpio[-1].extend(b)
        elif limpio and len(b) == 1 and len(limpio[-1]) >= 3 and not previo_cerrado and not b[0].get("corte"):
            limpio.append([limpio[-1].pop()] + b)          # mejor 2 + 2 que 3 + una palabra suelta
        else: limpio.append(b)
    if est:
        justo = []
        for b in limpio:
            if cabe(b) or len(b) == 1: justo.append(b)
            elif len(b) == 2: justo += [b[:1], b[1:]]
            elif cabe(b[:2]): justo += [b[:2], b[2:]]
            elif cabe(b[1:]): justo += [b[:1], b[1:]]
            else: justo += [b[:1], b[1:2], b[2:]]
        limpio = justo
    return limpio

def _norma(t):
    import unicodedata
    t = unicodedata.normalize("NFD", t.lower())
    return re.sub(r"[^a-z0-9ñ]", "", "".join(c for c in t if unicodedata.category(c) != "Mn" or c == "\u0303"))

def marcadas(bl, destacar):
    """Las palabras (por identidad) que forman alguna de las frases de `destacar`, dichas seguidas."""
    frases = [[_norma(x) for x in f.split() if _norma(x)] for f in (destacar or []) if f and f.strip()]
    todas = [w for b in bl for w in b]; nn = [_norma(w["w"]) for w in todas]; out = set()
    for f in frases:
        if not f: continue
        for i in range(len(nn) - len(f) + 1):
            if nn[i:i + len(f)] == f: out.update(id(w) for w in todas[i:i + len(f)])
    return out

def texto_bloque(b, color, texto, marcas=()):
    """El bloque en mayúsculas y en una sola línea; las palabras marcadas van en `color`. Devuelve (con etiquetas, sin ellas)."""
    pals = [re.sub(r"[.,;:]+$", "", w["w"]).upper().replace("{", "(").replace("}", ")") for w in b]
    partes = [("{\\c" + color + "}" + p + "{\\c" + texto + "}") if (color and id(w) in marcas) else p for w, p in zip(b, pals)]
    return " ".join(partes), " ".join(pals)

def escribe_ass(ruta, bl, dur, est, titulo, cta, cta_desde, Y_SUB, Y_TIT, destacar=None):
    blanco = ass_color(est.get("subtitulos") or "#FFFFFF")
    acento = ass_color(est["corporativo"]) if est.get("corporativo") else None
    marcas = marcadas(bl, destacar) if acento else set()
    caja, ttit = ass_color(est["principal"]), ass_color(contraste(est["principal"]))
    caja2, tcta = ass_color(est["secundario"]), ass_color(contraste(est["secundario"]))
    nombre, ts, tt = est["nombre_letra"], est["tam_subtitulo"], est["tam_titulo"]
    mx = int(W * 0.075); mide = medidor(est["ruta_letra"]); hueco = W - 2 * mx
    L = ["[Script Info]", "ScriptType: v4.00+", f"PlayResX: {W}", f"PlayResY: {H}", "WrapStyle: 2", "ScaledBorderAndShadow: yes", "",
         "[V4+ Styles]",
         "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
         f"Style: Sub,{nombre},{ts},{blanco},{blanco},&H00000000,&H00000000,0,0,0,0,100,100,2,0,1,0,0,5,{mx},{mx},0,1",
         f"Style: Som,{nombre},{ts},&H14000000,&H14000000,&H14000000,&H14000000,0,0,0,0,100,100,2,0,1,0,0,5,{mx},{mx},0,1",
         f"Style: Tit,{nombre},{tt},{ttit},{ttit},{caja},{caja},0,0,0,0,100,100,1,0,3,18,0,5,70,70,0,1",
         f"Style: Cta,{nombre},{tt},{tcta},{tcta},{caja2},{caja2},0,0,0,0,100,100,1,0,3,18,0,5,70,70,0,1", "",
         "[Events]", "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text"]
    if titulo:
        L.append(f"Dialogue: 2,{t_ass(0)},{t_ass(min(3.0, dur))},Tit,,0,0,0,,{{\\pos({W // 2},{Y_TIT})}}" + titulo.upper().replace("|", "\\N"))
    if cta and cta_desde is not None:
        L.append(f"Dialogue: 2,{t_ass(cta_desde)},{t_ass(dur)},Cta,,0,0,0,,{{\\pos({W // 2},{Y_TIT})}}" + cta.upper().replace("|", "\\N"))
    d = max(3, round(ts * 0.05))                         # la sombra: el mismo texto en negro, desenfocado y un poco más abajo
    for n, b in enumerate(bl):
        ini = b[0]["i"]
        fin = min(bl[n + 1][0]["i"], b[-1]["f"] + 0.6) if n + 1 < len(bl) else min(dur, b[-1]["f"] + 0.3)
        t0, t1 = t_ass(ini), t_ass(max(fin, ini + 0.25))
        con, sin = texto_bloque(b, acento, blanco, marcas)
        ancho = mide(sin) * ts + 2 * len(sin)
        fs = f"\\fs{int(ts * hueco / ancho)}" if ancho > hueco and len(b) == 1 else ""   # el tamaño es siempre el mismo; solo se encoge una palabra suelta tan larga que no cabe
        L.append(f"Dialogue: 0,{t0},{t1},Som,,0,0,0,,{{\\pos({W // 2},{Y_SUB + d})\\blur{max(4, round(ts * 0.09))}{fs}}}" + sin)
        L.append(f"Dialogue: 1,{t0},{t1},Sub,,0,0,0,,{{\\pos({W // 2},{Y_SUB}){fs}}}" + con)
    open(ruta, "w", encoding="utf-8").write("\n".join(L) + "\n")

def volumen(args):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats"] + args + ["-f", "null", "-"], capture_output=True, text=True)
    i = re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr); p = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)
    return (float(i[-1]) if i else None), (float(p[-1]) if p else None)

def ajusta_volumen(salida, objetivo=-14.0):
    """Mide el resultado y, si no está en el objetivo, corrige solo el sonido (sin volver a codificar el vídeo)."""
    l, pk = volumen(["-i", salida, "-af", "ebur128=peak=true", "-vn"])
    for _ in range(3):
        if l is None or abs(l - objetivo) <= 0.3: break
        tmp = salida + ".vol.mp4"
        r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", salida, "-c:v", "copy", "-af", f"volume={objetivo - l:.2f}dB,alimiter=limit=0.78:attack=3:release=50:level=disabled",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-map_metadata", "-1", tmp])
        if r.returncode != 0: break
        os.replace(tmp, salida)
        l, pk = volumen(["-i", salida, "-af", "ebur128=peak=true", "-vn"])
    if pk is not None and pk > -1.0:                     # el pico manda: se baja lo justo aunque el volumen quede unas décimas por debajo
        tmp = salida + ".vol.mp4"
        r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", salida, "-c:v", "copy", "-af", f"volume={-1.6 - pk:.2f}dB",
                            "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-map_metadata", "-1", tmp])
        if r.returncode == 0:
            os.replace(tmp, salida); l, pk = volumen(["-i", salida, "-af", "ebur128=peak=true", "-vn"])
    return l, pk

def main():
    p = argparse.ArgumentParser()
    p.add_argument("video"); p.add_argument("cortes"); p.add_argument("palabras"); p.add_argument("salida")
    p.add_argument("--titulo"); p.add_argument("--estilo"); p.add_argument("--formato", choices=["vertical", "horizontal"], default="vertical"); p.add_argument("--centro", default="auto"); p.add_argument("--cta"); p.add_argument("--destacar"); p.add_argument("--cta-desde", type=float)
    p.add_argument("--sin-textos", action="store_true"); p.add_argument("--storyboard")
    p.add_argument("--y-titulo", type=float); p.add_argument("--y-subtitulos", type=float)
    a = p.parse_args()
    cj = json.load(open(a.cortes, encoding="utf-8")); tramos, descartado = cj["tramos"], cj.get("descartado", [])
    pal = json.load(open(a.palabras, encoding="utf-8"))["palabras"]
    fija_formato(a.formato); horiz = W > H
    est = lee_estilo(a.estilo)
    pal_out, dur = a_salida(pal, tramos, descartado)
    bl = bloques(pal_out, est)
    tmp = tempfile.mkdtemp(prefix="montar_")
    shutil.copy(est["ruta_letra"], os.path.join(tmp, os.path.basename(est["ruta_letra"])))
    lim = (0.50, 0.88, 0.72) if horiz else (0.45, 0.78, 0.58)       # en vertical, nunca por debajo del 78 %: lo tapa Instagram
    y_sub = int(H * min(lim[1], max(lim[0], a.y_subtitulos if a.y_subtitulos is not None else lim[2])))
    y_tit = int(H * min(0.50, max(0.08, a.y_titulo if a.y_titulo is not None else (0.15 if horiz else 0.17))))
    escribe_ass(os.path.join(tmp, "subs.ass"), bl, dur, est, a.titulo, a.cta, a.cta_desde, y_sub, y_tit, (a.destacar or "").split("|"))
    cuadro, aviso = encuadre(a.video, a.centro, tmp)
    if aviso: print(aviso)
    hdr = sonda(a.video).get("color_transfer") in ("arib-std-b67", "smpte2084")
    base = "fps=30," + ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p," if hdr else "") + \
           cuadro
    n = len(tramos)
    fc = [f"[0:v]{base},split={n}" + "".join(f"[s{i}]" for i in range(n)), f"[0:a]aresample=48000,asplit={n}" + "".join(f"[r{i}]" for i in range(n))]
    for i, (x, y) in enumerate(tramos):
        d = y - x
        fc.append(f"[s{i}]trim=start={x}:end={y},setpts=PTS-STARTPTS[v{i}]")
        fc.append(f"[r{i}]atrim=start={x}:end={y},asetpts=PTS-STARTPTS,afade=t=in:d=0.012,afade=t=out:st={max(0, d - 0.012):.3f}:d=0.012[a{i}]")
    fc.append("".join(f"[v{i}][a{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=1[vc][ac]")
    comp = "acompressor=threshold=0.0316:ratio=2:attack=5:release=100:knee=4"
    entrada = os.path.abspath(a.video); salida = os.path.abspath(a.salida)
    # 1ª pasada: se mide el volumen del montaje para calcular la ganancia hasta -14 LUFS
    lufs, _ = volumen(["-i", entrada, "-filter_complex", ";".join(fc[1:2] + [f for f in fc if f.startswith("[r")] + ["".join(f"[a{i}]" for i in range(n)) + f"concat=n={n}:v=0:a=1,{comp},ebur128=peak=true[m]"]), "-map", "[m]"])
    gan = 0.0 if lufs is None else max(-20.0, min(30.0, -14.0 - lufs))
    fc.append(f"[ac]{comp},volume={gan:.2f}dB,alimiter=limit=0.80:attack=3:release=50:level=disabled[af]")
    fc.append("[vc]null[vf]" if a.sin_textos else "[vc]subtitles=f=subs.ass:fontsdir=.[vf]")
    if a.storyboard:
        # un fotograma por tramo, 0,8 s después de cada corte, con los textos ya puestos
        marcas, base_t = [], 0.0
        for x, y in tramos:
            marcas.append(int((base_t + min(0.8, (y - x) / 2)) * 30)); base_t += y - x
        sel = "+".join(f"eq(n,{m})" for m in marcas)
        cols = min(6, len(marcas)); filas = -(-len(marcas) // cols)
        fcs = [f for f in fc if not f.startswith("[ac]")] + ["[ac]anullsink", f"[vf]select='{sel}',scale={640 if horiz else 360}:-2,tile={min(cols, 3) if horiz else cols}x{-(-len(marcas) // (min(cols, 3) if horiz else cols))}:padding=6[hoja]"]
        r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", entrada, "-filter_complex", ";".join(fcs), "-map", "[hoja]", "-fps_mode", "vfr", "-frames:v", "1", "-q:v", "3", os.path.abspath(a.storyboard)], cwd=tmp)
        shutil.rmtree(tmp, ignore_errors=True)
        if r.returncode != 0: sys.exit("ffmpeg ha fallado al sacar el storyboard.")
        seg, base_t = [], 0.0
        for x, y in tramos:
            seg.append(f"{base_t:.1f} s"); base_t += y - x
        print(f"Storyboard en {a.storyboard}: {len(tramos)} planos que empiezan en " + ", ".join(seg) + f". Duración final {dur:.1f} s.")
        print("Subtítulos:\n" + "\n".join(f"  {b[0]['i']:6.2f}  " + " ".join(w["w"] for w in b).upper() for b in bl))
        return
    cmd = ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", entrada, "-filter_complex", ";".join(fc), "-map", "[vf]", "-map", "[af]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
           "-movflags", "+faststart", "-map_metadata", "-1", salida]
    r = subprocess.run(cmd, cwd=tmp)                       # se ejecuta en la carpeta temporal para no tener que escapar rutas
    shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode != 0: sys.exit("ffmpeg ha fallado al montar.")
    fin_l, fin_p = ajusta_volumen(salida)
    print(f"{salida}: {dur:.1f} s, {n} tramos, {0 if a.sin_textos else len(bl)} bloques de subtítulos, {fin_l} LUFS, pico {fin_p} dB" + (" (HDR pasado a SDR)" if hdr else ""))

if __name__ == "__main__":
    main()
