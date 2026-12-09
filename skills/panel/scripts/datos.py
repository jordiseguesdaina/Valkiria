"""Genera assets/data.json del panel a partir de las referencias de las demás skills."""
import json, os, sys
if os.name == "nt" and __name__ == "__main__" and not sys.flags.utf8_mode:      # Windows: se relanza con todo en UTF-8 (consola, archivos y ffmpeg)
    import subprocess as _sp; sys.exit(_sp.call([sys.executable, "-X", "utf8"] + sys.argv))
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
base = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
fuentes = {
    'perfil': 'revisar-perfil/references/metodo.md',
    'clases': 'tutor-master/references/clases-resumen.md',
    'enlaces': 'tutor-master/references/enlaces.md',
    'faq': 'tutor-master/references/preguntas-frecuentes.md',
    'soporte': 'tutor-master/references/soporte.md',
    **{f'tipo{i}': f'guiones/references/tipo-{i}.md' for i in range(1, 8)},
}
filas = [json.dumps({'id': k, 'texto': open(os.path.join(base, v), encoding='utf-8').read().strip()}, ensure_ascii=False) for k, v in fuentes.items()]
out = os.path.join(base, 'panel', 'assets', 'data.json')
open(out, 'w', encoding='utf-8').write('[\n' + ',\n'.join(filas) + '\n]\n')
print(len(filas), 'registros,', os.path.getsize(out), 'bytes')
