// Fragmentos de JavaScript para ejecutar en la página de Instagram con la herramienta de JavaScript del navegador.
// Probados en noviembre de 2026. Instagram cambia su web: si uno deja de devolver datos, mira la página y adáptalo.

// 1) CUENTAS DE UN HASHTAG. Página: https://www.instagram.com/explore/search/keyword/?q=%23<hashtag>
//    (la búsqueda con palabras sueltas no devuelve nada; con # delante, sí). Devuelve {usuario: nº de publicaciones}.
(() => {
  const a = document.querySelector('main a[href*="/p/"],main a[href*="/reel/"]');
  if (!a) return 'sin publicaciones';
  const k = Object.keys(a).find(k => k.startsWith('__reactFiber'));
  let f = a[k], d = 0, items = null;
  while (f && d < 40 && !items) { const p = f.memoizedProps; if (p && Array.isArray(p.items) && p.items.length) items = p.items.flat(); f = f.return; d++; }
  if (!items) return 'sin datos';
  const out = {};
  for (const it of items) if (it.username) out[it.username] = (out[it.username] || 0) + 1;
  return out;
})();

// 2) MEDIR UNA CUENTA. Página: https://www.instagram.com/<usuario>/reels/
//    Devuelve seguidores (redondeados si Instagram los enseña como «2 M») y los reels visibles con sus visualizaciones.
//    Salen 12 reels; para más, baja con el ratón antes de ejecutarlo. Los primeros pueden ser reels fijados antiguos.
(() => {
  const num = s => { const m = String(s).trim().toLowerCase().replace(/ /g, ' ').match(/^([\d.,]+)\s*(mil|k|m|mm|mill\.?|millones)?$/); if (!m) return null; if (!m[2]) { const n = parseInt(m[1].replace(/[.,]/g, ''), 10); return isFinite(n) ? n : null; } return Math.round(parseFloat(m[1].replace(',', '.')) * ((m[2] === 'mil' || m[2] === 'k') ? 1e3 : 1e6)); };
  let seg = null;
  const t = document.querySelector('a[href$="/followers/"] span[title]'); if (t) seg = num(t.getAttribute('title'));
  if (seg == null) { const d = (document.querySelector('meta[name="description"]') || {}).content || ''; const m = d.match(/([\d.,]+\s?(?:mil|k|m)?)\s+(?:seguidores|followers)/i); if (m) seg = num(m[1]); }
  const reels = [], vistos = new Set();
  for (const a of document.querySelectorAll('a[href*="/reel/"]')) {
    const id = (a.getAttribute('href').match(/\/reel\/([^\/]+)/) || [])[1]; if (!id || vistos.has(id)) continue; vistos.add(id);
    let v = null; for (const x of a.innerText.split('\n')) { const n = num(x); if (n != null) { v = n; break; } }
    reels.push({ id, v });
  }
  return { seguidores: seg, reels };
})();

// 3) DIRECCIÓN DEL VÍDEO DE UN REEL. Página: https://www.instagram.com/reel/<id>/
//    Devuelve la dirección del vídeo o null. La dirección caduca en unas horas.
//    La extensión de Chrome bloquea las direcciones con parámetros: este paso hay que hacerlo en el navegador de la app de Claude,
//    donde los reels públicos se abren sin iniciar sesión.
(() => { const h = document.documentElement.innerHTML; const m = h.match(/"video_versions":\[\{[^\]]*?"url":"([^"]+)"/); return m ? JSON.parse('"' + m[1] + '"') : null; })();

// ---------- Imágenes de perfiles y reels ----------
// Desde cualquier página de instagram.com. Cambia las dos listas. Devuelve «nombre dirección» por línea, listo para miniaturas.py.
(async () => {
  const cuentas = ['cuenta1', 'cuenta2'], reels = ['IDREEL1', 'IDREEL2'];
  const og = async ruta => { try { const h = await (await fetch(ruta, { credentials: 'include' })).text(); const m = h.match(/property="og:image" content="([^"]+)"/); return m ? m[1].replace(/&amp;/g, '&') : ''; } catch { return ''; } };
  const out = [];
  for (const c of cuentas) out.push('u_' + c + ' ' + await og('/' + c + '/'));
  for (const r of reels) out.push('r_' + r + ' ' + await og('/reel/' + r + '/'));
  return out.join('\n');
})()
