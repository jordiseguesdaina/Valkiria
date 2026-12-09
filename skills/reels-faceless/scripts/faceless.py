"""Monta un reel sin cara a partir de un plan: recursos de vídeo o imagen, voz en off, subtítulos y, si se quiere, música.

Uso: python faceless.py <plan.json> <salida.mp4> [--storyboard hoja.jpg]

plan.json:
{
  "voz": "voz.mp3",                 (la voz en off; se hace con voz.py, con ElevenLabs o la graba el alumno)
  "palabras": "palabras.json",      (opcional; si falta, se transcribe sola)
  "musica": "musica.mp3",           (opcional; va muy por debajo de la voz)
  "destacar": ["GUÍA", "visita mi perfil"],   (opcional; la palabra clave o la llamada a la acción: solo eso va en el color corporativo)
  "estilo": "estilo.json",          (opcional; o el propio objeto: {"subtitulos": "#ffffff", "corporativo": "#…", "letra": "Anton"})
  "formato": "vertical",            (o "horizontal")
  "ambiente": "neutro",             (o "motivacional": más oscuro y contrastado; o "alegre": luminoso y con más color)
  "planos": [
    {"recurso": "clips/pareja.mp4", "desde": 2.0, "dur": 3.4},      
    {"recurso": "fotos/local.jpg", "dur": 2.8}
  ]
}
La suma de los planos se ajusta sola a la duración de la voz (se estira o recorta el último) y los subtítulos salen de
la voz. Los recursos propios revisados antes con recursos_propios.py se tratan solos: al pasar un horizontal a
vertical, el recorte sigue a la persona si sale alguien, con movimientos suaves. No se estabiliza nada: el vídeo se
deja como se grabó. Sin "voz" (no recomendado) cada plano dura lo que diga "dur" y muestra su "texto". Las rutas son relativas al plan.
"""
import argparse, json, os, shutil, subprocess, sys, tempfile
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8 (consola, archivos y ffmpeg)
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montar as M
import recursos_propios as RP

IMG = (".jpg", ".jpeg", ".png", ".webp")

def duracion(ruta):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", ruta], capture_output=True, text=True)
    return float(r.stdout.strip())

ZOOM = 1.06          # al estabilizar se amplía un 6 % para tener margen por arriba y por abajo

def encuadre_propio(ficha, ruta, desde, d, i, tmp, estab):
    """Filtro de recorte para un recurso propio: sigue a la persona si un horizontal pasa a vertical y, si el trozo
    tiembla, mueve el encuadre fotograma a fotograma para compensarlo. Devuelve (filtro, sigue, estabilizado)."""
    W, H = M.W, M.H
    ancho0 = ficha["ancho"] * H / ficha["alto"]                       # ancho del vídeo puesto a la altura del reel
    if ancho0 < W: ancho0, alto0 = W, ficha["alto"] * W / ficha["ancho"]
    else: alto0 = H
    sac = RP.sacudida(ruta, desde, d + 0.5) if estab else None
    z = ZOOM if sac else 1.0
    ancho, alto = round(ancho0 * z / 2) * 2, round(alto0 * z / 2) * 2
    n = int((d + 0.5) * 30) + 1
    xs = None; sigue = False
    if ancho0 / W > 1.02:                                             # sobra por los lados: el recorte sigue a la persona
        pts = RP.recorrido(ficha, desde, d)
        if len(pts) >= max(3, 0.35 * d * 6):
            def en(t):
                if t <= pts[0][0]: return pts[0][1]
                for (a, xa), (b, xb) in zip(pts, pts[1:]):
                    if t <= b: return xa + (xb - xa) * (t - a) / max(b - a, 1e-6)
                return pts[-1][1]
            px = [en(k / 30) * ancho - W / 2 for k in range(n)]
            if max(px) - min(px) < W * 0.12: px = [sorted(px)[n // 2]] * n                                # casi no se mueve: recorte fijo
            else:
                # como un operador de cámara: no se mueve mientras la persona siga cerca del centro (zona muerta) y, cuando
                # se mueve, arranca y frena suave. Así no hay vaivén con cada gesto.
                zona, cam, c = W * 0.10, [], px[0]
                for p in px:
                    if p - c > zona: c = p - zona
                    elif c - p > zona: c = p + zona
                    cam.append(c)
                for _ in range(3): cam = [sum(cam[max(0, k - 12):k + 13]) / len(cam[max(0, k - 12):k + 13]) for k in range(n)]
                px = cam
            xs = px; sigue = True
    if xs is None and not sac: return f"scale={W}:{H}:force_original_aspect_ratio=increase:force_divisible_by=2,crop={W}:{H}", False, False
    if xs is None: xs = [(ancho - W) / 2] * n
    ys = [(alto - H) / 2] * n
    if sac:
        tope = alto0 * (z - 1) / 2                                    # lo más que se puede mover sin enseñar el borde
        xs = [x + sac[min(k, len(sac) - 1)][0] * ancho for k, x in enumerate(xs)]
        ys = [y + max(-tope, min(tope, sac[min(k, len(sac) - 1)][1] * ancho)) for k, y in enumerate(ys)]
    xs = [min(max(x, 0), ancho - W) for x in xs]; ys = [min(max(y, 0), alto - H) for y in ys]
    with open(os.path.join(tmp, f"enc{i}.txt"), "w", encoding="ascii") as f:
        for k in range(1, n): f.write(f"{(k - 0.5) / 30:.5f} crop@p{i} x {xs[k]:.1f}, crop@p{i} y {ys[k]:.1f};\n")
    return f"scale={ancho}:{alto},sendcmd=f=enc{i}.txt,crop@p{i}={W}:{H}:{xs[0]:.1f}:{ys[0]:.1f}", sigue, bool(sac)

def main():
    p = argparse.ArgumentParser(); p.add_argument("plan"); p.add_argument("salida"); p.add_argument("--storyboard")
    a = p.parse_args()
    raiz = os.path.dirname(os.path.abspath(a.plan))
    plan = json.load(open(a.plan, encoding="utf-8"))
    R = lambda x: x if os.path.isabs(x) else os.path.join(raiz, x)
    M.fija_formato(plan.get("formato", "vertical")); horiz = M.W > M.H
    eo = plan.get("estilo")
    est = M.lee_estilo(R(eo) if isinstance(eo, str) else eo, raiz)
    planos = plan["planos"]
    for pl in planos:
        if not os.path.exists(R(pl["recurso"])): sys.exit(f"No encuentro el recurso {pl['recurso']}")
    voz = R(plan["voz"]) if plan.get("voz") else None
    tmp = tempfile.mkdtemp(prefix="faceless_")
    if voz:
        pj = R(plan["palabras"]) if plan.get("palabras") else os.path.join(tmp, "palabras.json")
        if not os.path.exists(pj):
            subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "palabras.py"), voz, pj], check=True, capture_output=True)
        pal = json.load(open(pj, encoding="utf-8"))["palabras"]
        total = duracion(voz) + 0.4
        suma = sum(pl["dur"] for pl in planos)
        planos[-1]["dur"] = round(max(0.8, planos[-1]["dur"] + total - suma), 3)     # el último absorbe la diferencia
        if abs(sum(pl["dur"] for pl in planos) - total) > 0.05:                        # si aún no cuadra, se escala todo
            k = total / sum(pl["dur"] for pl in planos)
            for pl in planos: pl["dur"] = round(pl["dur"] * k, 3)
        for w in pal: w["corte"] = False
        bl = M.bloques(pal, est)
    else:
        total = sum(pl["dur"] for pl in planos); bl, t = [], 0.0
        for pl in planos:                                  # sin voz: el texto del plano, entero, mientras dure
            import re
            frases = [f.split() for f in re.findall(r"[^.!?…]+[.!?…]*", pl.get("texto") or "") if f.strip()]
            trozos = []
            for f in frases:                               # cada frase por separado, en trozos parejos de 6 palabras como mucho, cortando en la coma si la hay
                n = -(-len(f) // 6)
                while n > 1:
                    ideal = round(len(f) / n)
                    comas = [k for k in range(max(2, ideal - 2), min(len(f) - 2, ideal + 2, 6) + 1) if f[k - 1][-1] in ",;:"]
                    corte = min(comas, key=lambda k: abs(k - ideal)) if comas else min(ideal, 6)
                    trozos.append(f[:corte]); f = f[corte:]; n -= 1
                if f: trozos.append(f)
            total_pal = sum(len(x) for x in trozos) or 1; t0 = t
            for tr in trozos:
                d = pl["dur"] * len(tr) / total_pal
                bl.append([{"w": w, "i": t0 + 0.001 * k, "f": t0 + d - 0.05} for k, w in enumerate(tr)])
                t0 += d
            t += pl["dur"]
    if not voz:
        est["tam_subtitulo"] = round(est["tam_subtitulo"] * 1.2)                 # sin voz el texto es el protagonista: grande y centrado
    y_sub = int(M.H * 0.50)
    y_tit = int(M.H * (0.15 if horiz else 0.17))
    shutil.copy(est["ruta_letra"], os.path.join(tmp, os.path.basename(est["ruta_letra"])))
    M.escribe_ass(os.path.join(tmp, "subs.ass"), bl, total, est, None, None, None, y_sub, y_tit, plan.get("destacar"))   # sin título: solo subtítulos
    ins, fc = [], []
    propios = {"n": 0, "estab": 0, "sigue": 0, "fuera": [], "sin": 0}
    for i, pl in enumerate(planos):
        ruta = R(pl["recurso"]); d = pl["dur"]
        if ruta.lower().endswith(IMG):
            ins += ["-i", ruta]; n = int(d * 30) + 2
            fc.append(f"[{i}:v]scale={M.W * 3 // 2}:{M.H * 3 // 2}:force_original_aspect_ratio=increase,crop={M.W * 3 // 2}:{M.H * 3 // 2},zoompan=z='min(1+0.0009*on,1.15)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d={n}:s={M.W}x{M.H}:fps=30,trim=duration={d},setpts=PTS-STARTPTS,setsar=1,format=yuv420p[v{i}]")
        else:
            desde = pl.get("desde", 0); enc = f"scale={M.W}:{M.H}:force_original_aspect_ratio=increase,crop={M.W}:{M.H}"
            ficha = RP.lee(ruta)                               # solo los recursos propios revisados con recursos_propios.py tienen ficha
            if ficha:
                propios["n"] += 1
                tr, parte = RP.tramo_de(ficha, desde, d)
                if parte < 0.9: propios["fuera"].append(i + 1)
                quiere = bool(pl.get("estabilizar") is True and not a.storyboard)      # solo si el plano lo pide: por defecto el vídeo se deja como se grabó
                enc, sigue, hecho = encuadre_propio(ficha, ruta, desde, d, i, tmp, quiere)
                propios["sigue"] += sigue; propios["estab"] += hecho; propios["sin"] += quiere and not hecho
            ins += ["-stream_loop", "-1", "-ss", str(desde), "-t", str(d + 0.5), "-i", ruta]
            fc.append(f"[{i}:v]fps=30,{enc},setsar=1,trim=duration={d},setpts=PTS-STARTPTS,format=yuv420p[v{i}]")
    n = len(planos)
    amb = {"motivacional": "eq=contrast=1.08:saturation=1.12,drawbox=color=black@0.26:t=fill,vignette=PI/5,",
           "alegre": "eq=brightness=0.03:saturation=1.22:contrast=1.03,drawbox=color=black@0.12:t=fill,"}.get((plan.get("ambiente") or "neutro").lower(), "drawbox=color=black@0.24:t=fill,")
    velo = "drawbox=color=black@0.32:t=fill," if not voz else amb
    fc.append("".join(f"[v{i}]" for i in range(n)) + f"concat=n={n}:v=1:a=0[vc]")
    fc.append(f"[vc]{velo}subtitles=f=subs.ass:fontsdir=.[vf]")
    if a.storyboard:
        marcas, t = [], 0.0
        for pl in planos: marcas.append(int((t + min(0.9, pl["dur"] / 2)) * 30)); t += pl["dur"]
        cols = min(6, n); filas = -(-n // cols)
        sel = "+".join(f"eq(n,{m})" for m in marcas)
        fc.append(f"[vf]select='{sel}',scale={480 if horiz else 300}:-2,tile={min(cols, 3) if horiz else cols}x{-(-n // (min(cols, 3) if horiz else cols))}:padding=6[hoja]")
        r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", "[hoja]", "-fps_mode", "vfr", "-frames:v", "1", "-q:v", "3", os.path.abspath(a.storyboard)], cwd=tmp)
        shutil.rmtree(tmp, ignore_errors=True)
        if r.returncode != 0: sys.exit("ffmpeg ha fallado al sacar el storyboard.")
        if propios["fuera"]: print("AVISO: los planos " + ", ".join(map(str, propios["fuera"])) + " usan segundos que la revisión de recursos propios no dio por buenos (tiemblan o van desenfocados): muévelos a un tramo utilizable.")
        print(f"Storyboard en {a.storyboard}: {n} planos, {total:.1f} s.\nTextos:\n" + "\n".join(f"  {b[0]['i']:6.2f}  " + " ".join(w['w'] for w in b).upper() for b in bl)); return
    k = n
    if voz:
        ins += ["-i", voz]; iv = k; k += 1
        lufs, _ = M.volumen(["-i", voz, "-af", "acompressor=threshold=0.0316:ratio=2:attack=5:release=100:knee=4,ebur128=peak=true", "-vn"])
        gan = 0.0 if lufs is None else max(-20.0, min(30.0, -14.0 - lufs))
        fc.append(f"[{iv}:a]aresample=48000,acompressor=threshold=0.0316:ratio=2:attack=5:release=100:knee=4,volume={gan:.2f}dB,apad=whole_dur={total}[voz]")
    else:
        ins += ["-f", "lavfi", "-t", str(total), "-i", "anullsrc=r=48000:cl=stereo"]; iv = k; k += 1
        fc.append(f"[{iv}:a]anull[voz]")
    if plan.get("musica"):
        ins += ["-stream_loop", "-1", "-i", R(plan["musica"])]; im = k; k += 1
        nivel = "-30" if voz else "-16"
        fc.append(f"[{im}:a]aresample=48000,loudnorm=I={nivel}:TP=-3:LRA=11,atrim=duration={total}[mus]")
        fc.append("[voz][mus]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.80:attack=3:release=50:level=disabled[af]")
    else:
        fc.append("[voz]alimiter=limit=0.80:attack=3:release=50:level=disabled[af]")
    salida = os.path.abspath(a.salida)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y"] + ins + ["-filter_complex", ";".join(fc), "-map", "[vf]", "-map", "[af]", "-t", f"{total:.3f}",
                        "-c:v", "libx264", "-preset", "medium", "-crf", "21", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-map_metadata", "-1", salida], cwd=tmp)
    shutil.rmtree(tmp, ignore_errors=True)
    if r.returncode != 0: sys.exit("ffmpeg ha fallado al montar.")
    l, pk = M.ajusta_volumen(salida) if voz else M.volumen(["-i", salida, "-af", "ebur128=peak=true", "-vn"])
    if propios["n"]:
        print(f"Recursos propios: {propios['n']} planos, {propios['sigue']} con el recorte siguiendo a la persona."
              + (f" {propios['sin']} sin estabilizar porque falta opencv (python -m pip install \"opencv-python-headless<5\" numpy)." if propios["sin"] else "")
              + (" AVISO: los planos " + ", ".join(map(str, propios["fuera"])) + " caen fuera de los tramos utilizables." if propios["fuera"] else ""))
    print(f"{salida}: {total:.1f} s, {n} planos, {len(bl)} textos, " + (f"{l} LUFS, pico {pk} dB" if voz or plan.get("musica") else "sin sonido (el alumno pone la música al publicar)"))

if __name__ == "__main__":
    main()
