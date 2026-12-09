"""Pone música de fondo, muy por debajo de la voz, a un vídeo ya montado (por ejemplo el del avatar).

Uso: python musica_fondo.py <vídeo.mp4> <música.mp3> <salida.mp4>

El vídeo no se vuelve a codificar. La música se repite si hace falta, va unos 16 dB por debajo de la voz, termina en
seco con el vídeo (sin fundido) y el conjunto queda a −14 LUFS, igual que los reels con imágenes de recurso.
"""
import os, subprocess, sys
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import montar as M

def main():
    if len(sys.argv) != 4: sys.exit(__doc__)
    video, musica, salida = (os.path.abspath(x) for x in sys.argv[1:])
    for f in (video, musica):
        if not os.path.exists(f): sys.exit(f"No encuentro {f}")
    dur = M.duracion_video(video)
    fc = (f"[0:a]aresample=48000,apad=whole_dur={dur}[voz];"
          f"[1:a]aresample=48000,loudnorm=I=-30:TP=-3:LRA=11,atrim=duration={dur}[mus];"
          "[voz][mus]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.80:attack=3:release=50:level=disabled[af]")
    r = subprocess.run(["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", "-i", video, "-stream_loop", "-1", "-i", musica, "-filter_complex", fc,
                        "-map", "0:v", "-map", "[af]", "-t", f"{dur:.3f}", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", salida])
    if r.returncode != 0: sys.exit("ffmpeg ha fallado al poner la música.")
    l, pk = M.ajusta_volumen(salida)
    print(f"{salida}: {dur:.1f} s con música de fondo, {l} LUFS, pico {pk} dB")

if __name__ == "__main__":
    main()
