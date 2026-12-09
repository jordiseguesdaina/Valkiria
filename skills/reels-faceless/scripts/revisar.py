"""Revisa un reel terminado: volumen, pausas, frases repetidas y una hoja con un fotograma por segundo.

Uso: python revisar.py <reel.mp4> <carpeta_de_salida>
Deja revision.json, palabras-final.json y hoja-N.jpg, e imprime lo que hay que corregir (o «Todo en orden»).
"""
import json, math, os, re, subprocess, sys
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8 (consola, archivos y ffmpeg)
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass

AQUI = os.path.dirname(os.path.abspath(__file__))

def main():
    video, carpeta = sys.argv[1], sys.argv[2]
    os.makedirs(carpeta, exist_ok=True)
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", video, "-vn", "-af", "ebur128=peak=true,silencedetect=noise=-35dB:d=0.4", "-f", "null", "-"], capture_output=True, text=True)
    lufs = [float(x) for x in re.findall(r"I:\s+(-?[\d.]+) LUFS", r.stderr)]; pico = [float(x) for x in re.findall(r"Peak:\s+(-?[\d.]+) dBFS", r.stderr)]
    ini = [float(x) for x in re.findall(r"silence_start: (-?[\d.]+)", r.stderr)]; dur_s = [float(x) for x in re.findall(r"silence_duration: ([\d.]+)", r.stderr)]
    s = json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:format_tags=location,com.apple.quicktime.location.ISO6709:stream=width,height,r_frame_rate,codec_name", "-of", "json", video], capture_output=True, text=True).stdout)
    dur = float(s["format"]["duration"]); v = next(x for x in s["streams"] if x.get("width"))
    pj = os.path.join(carpeta, "palabras-final.json")
    subprocess.run([sys.executable, os.path.join(AQUI, "palabras.py"), video, pj], check=True, capture_output=True)
    pal = [re.sub(r"[^\wáéíóúüñ]", "", w["w"].lower()) for w in json.load(open(pj, encoding="utf-8"))["palabras"]]
    rep, vistos = [], {}
    for i in range(len(pal) - 3):
        g = " ".join(pal[i:i + 4])
        if g in vistos and i - vistos[g] >= 4 and g not in rep: rep.append(g)
        vistos.setdefault(g, i)
    seguidas = [pal[i] for i in range(len(pal) - 1) if pal[i] and pal[i] == pal[i + 1] and len(pal[i]) > 3]
    pausas = [[round(a, 2), round(d, 2)] for a, d in zip(ini, dur_s) if 0.3 < a < dur - 0.6]
    n = max(1, math.ceil(dur)); por_hoja = 40
    subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", video, "-an", "-vf", f"fps=1,scale=270:-2,tile=8x{por_hoja // 8}:padding=4", "-q:v", "4", os.path.join(carpeta, "hoja-%d.jpg")])
    avisos = []
    if not lufs or abs(lufs[-1] + 14) > 0.5: avisos.append(f"Volumen {lufs[-1] if lufs else '?'} LUFS: tiene que estar en -14 ±0,5.")
    if pico and pico[-1] > -1.0: avisos.append(f"Pico {pico[-1]} dB: tiene que quedar por debajo de -1.")
    if (v["width"], v["height"]) not in ((1080, 1920), (1920, 1080)): avisos.append(f"Tamaño {v['width']}x{v['height']}: tiene que ser 1080x1920 (vertical) o 1920x1080 (horizontal).")
    if v["r_frame_rate"] not in ("30/1", "30000/1001"): avisos.append(f"Fotogramas {v['r_frame_rate']}: tienen que ser 30.")
    if (s["format"].get("tags") or {}): avisos.append("El archivo lleva datos de ubicación: hay que quitarlos.")
    for a, d in pausas: avisos.append(f"Pausa de {d} s en el segundo {a}.")
    for g in rep: avisos.append(f"Frase repetida: «{g}».")
    for w in seguidas: avisos.append(f"Palabra dicha dos veces seguidas: «{w}».")
    json.dump({"duracion": dur, "lufs": lufs[-1] if lufs else None, "pico": pico[-1] if pico else None, "tamano": [v["width"], v["height"]], "pausas": pausas, "repetidas": rep, "avisos": avisos, "hojas": math.ceil(n / por_hoja)}, open(os.path.join(carpeta, "revision.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"{dur:.1f} s, {v['width']}x{v['height']}, {lufs[-1] if lufs else '?'} LUFS, pico {pico[-1] if pico else '?'} dB, {len(pal)} palabras")
    print("\n".join(avisos) if avisos else "Todo en orden.")
    print(f"Mira las hojas de fotogramas en {carpeta} para comprobar que ningún texto tapa la cara ni se pisa con otro.")

if __name__ == "__main__":
    main()
