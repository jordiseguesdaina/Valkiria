---
name: investigar-competencia
description: Investiga la competencia de un alumno del Máster 1 Million en Instagram sin que él aporte nada: busca las cuentas más virales de su sector en español y en inglés, saca sus reels más vistos, los descarga y transcribe, detecta las temáticas, ganchos y formatos que mejor funcionan y vuelca todo en su Panel Valkiria. Úsala cuando el alumno pida investigar o analizar a su competencia, buscar vídeos virales de su sector o guiones basados en lo que ya funciona.
---
# Investigar a la competencia

Probada de principio a fin una vez, a escala reducida (17 cuentas, 8 reels). El detalle de lo probado está al final. Los fragmentos de JavaScript que se citan están en `scripts/navegador.js`.

Sigue el tono de la skill `valkiria`. Es el método del Módulo 3 - Clase 11 (cómo buscar vídeos virales), hecho entero por ti. El alumno no te da cuentas, no copia enlaces y no transcribe nada: lo único que puede tener que hacer es iniciar sesión en Instagram en el navegador.

**Si el encargo trae `encargo_id`**, mantén al día su documento `encargos/<encargo_id>` del panel como explica la skill `valkiria` («Encargos que llegan del panel»): `en-marcha` al empezar y, sin falta, `listo` (o `error`) al terminar. Si no lo cierras, el panel sigue diciendo que Claude está con ese encargo.

## 0. Lo que necesitas
- El nicho del alumno: en `alumno.md` o en la ficha de su panel (documento `ficha` de la colección `panel`). Si no hay, pregúntalo.
- Un navegador que puedas manejar y en el que puedas ejecutar JavaScript, con el alumno dentro de Instagram: la búsqueda por hashtag solo funciona con sesión iniciada. Sirve la extensión Claude en Chrome o el navegador de la app de Claude. Empieza abriendo tú Instagram, sin preguntarle antes si tiene sesión. Si no la tiene, deja abierta la página de inicio de sesión, dile en una frase «Entra con tu cuenta de Instagram en la ventana que te he abierto y dime "ya"» y sigue cuando te avise; nunca escribas tú su contraseña.
- El navegador de la app de Claude para el paso 4: la extensión de Chrome bloquea la salida de direcciones con parámetros, y sin esa dirección no se puede descargar el audio.
- Una carpeta de trabajo, `ffmpeg` y Python 3.9 o superior con `faster-whisper` (`python3 -m pip install faster-whisper`; en Windows, `python -m pip install faster-whisper`). Si falta algo, instálalo sin preguntar. La primera transcripción descarga el modelo `small` (unos 500 MB), una sola vez.
- Solo lees: no sigas, no des a me gusta, no comentes ni mandes mensajes. Ve despacio (2-3 segundos entre páginas). Si Instagram muestra un aviso de actividad inusual o deja de cargar, para y díselo al alumno.

## 1. Encontrar las cuentas (español e inglés)
1. Del nicho, saca 6-8 búsquedas: la mitad en español y la mitad en inglés, mezclando el oficio («nutricionista», «nutritionist»), el problema que resuelve («perder grasa», «fat loss») y la temática universal más cercana (salud, dinero, relaciones, desarrollo personal).
2. Reúne 20-30 cuentas candidatas combinando:
   - los hashtags de esas búsquedas (4 en español y 4 en inglés): abre `https://www.instagram.com/explore/search/keyword/?q=%23<hashtag>` y ejecuta el fragmento 1 de `scripts/navegador.js`, que devuelve los autores de las 24 publicaciones destacadas. La búsqueda con palabras sueltas, sin `#`, no devuelve nada. Con 8 hashtags salen más de 100 cuentas: quédate con las que aparecen varias veces o con reels;
   - una búsqueda web del tipo «mejores cuentas de Instagram de <nicho>» y «top <niche> Instagram creators», si tienes buscador: da pocos usuarios exactos, úsala solo para no dejarte a los grandes del sector.
   Añade las cuentas que el alumno haya apuntado en su ficha, si hay alguna.
3. Descarta marcas grandes, medios, famosos que no viven de ese sector y cuentas sin reels en los últimos 3 meses. Interesan creadores y negocios como el del alumno.

## 2. Medir cada cuenta
Por cada candidata abre `https://www.instagram.com/<usuario>/reels/`, espera 4 segundos y ejecuta el fragmento 2 de `scripts/navegador.js`: devuelve los seguidores y, por cada reel visible, su identificador y sus visualizaciones. Salen 12 reels por cuenta; baja con el ratón antes de ejecutarlo si quieres más. Los primeros pueden ser reels fijados antiguos: cuentan como virales, pero no para la mediana. Encadena varias cuentas en una sola tanda de acciones para ir más rápido. Calcula por cuenta:
- la mediana de visualizaciones;
- cuántos reels pasan de 10 veces la mediana o de los seguidores de la cuenta (esos son sus virales);
- visualizaciones ÷ seguidores del mejor.

Quédate con las 8-10 mejores, al menos 3 en cada idioma, premiando las cuentas pequeñas con vídeos muy por encima de sus seguidores: son las que demuestran que el vídeo tiró por sí mismo.

## 3. Elegir los virales
Un vídeo es viral cuando tiene muchas más visualizaciones que seguidores tiene la cuenta. Niveles: viral (10.000-50.000 con pocos seguidores), hiperviral (100.000-500.000), unicornio (más de 1 millón). Entre todas las cuentas elegidas, quédate con los 15-20 mejores reels, sin que una cuenta ocupe más de un cuarto. Descarta sorteos y colaboraciones con famosos. Descarta también los reels que cuentan una historia o vivencia personal del autor (cómo empezó, su despido, su pareja, el lanzamiento de su empresa): no se pueden adaptar a otra persona. Sí valen las historias de terceros (una empresa conocida, un cliente) y las opiniones. Si al transcribir descubres que un reel es una vivencia personal, quítalo y coge el siguiente de la lista.

## 4. Descargar y transcribir
**La transcripción es obligatoria: no la sustituyas por la descripción del reel.** Antes de empezar comprueba que puedes ejecutar programas en el ordenador del alumno: `ffmpeg -version` y `python -c "import faster_whisper"` (en Mac, `python3`). Si falta algo, instálalo sin preguntar (Windows: `winget install --id Gyan.FFmpeg -e --accept-source-agreements --accept-package-agreements` y `python -m pip install faster-whisper`; después de instalar ffmpeg con winget hay que abrir una consola nueva o usar su ruta completa para que se encuentre). Si aun así no puedes —no tienes forma de ejecutar comandos en su ordenador, la instalación falla, o ffmpeg no consigue abrir la dirección del vídeo—, **para y dile exactamente qué ha fallado**, con el comando y el mensaje de error literal, y qué tiene que hacer él (por ejemplo, abrir el panel desde un chat de Claude que pueda ejecutar programas en su ordenador). No sigas en silencio guardando descripciones: una investigación sin transcripciones no sirve para sacar guiones.

Por cada viral:
1. Abre el reel en el navegador de la app de Claude (`https://www.instagram.com/reel/<id>/`, espera 4 segundos) y saca la dirección del vídeo con este JavaScript (fragmento 3):
   ```js
   (() => { const h = document.documentElement.innerHTML; const m = h.match(/"video_versions":\[\{[^\]]*?"url":"([^"]+)"/); return m ? JSON.parse('"' + m[1] + '"') : null; })()
   ```
   La dirección caduca en unas horas: úsala enseguida. Si devuelve `null`, recarga la página una vez; si sigue así, salta ese reel y apúntalo.
2. Descarga solo el audio a la carpeta `investigacion/audio/`, con el identificador del reel como nombre: `ffmpeg -hide_banner -loglevel error -y -i "<dirección>" -vn -ac 1 -ar 16000 investigacion/audio/<id>.wav`. Pon la dirección entre comillas: lleva muchos `&`. Son un par de segundos por reel.
3. Cuando tengas todos los audios, transcríbelos de una vez: `python3 <carpeta de esta skill>/scripts/transcribir.py investigacion/audio investigacion/transcripciones`. Detecta el idioma de cada uno, deja un `.txt` por reel e imprime una línea por audio con el idioma y las palabras. Un reel de minuto y medio tarda unos 15 segundos en un portátil normal; lanza el lote en segundo plano si son muchos.
4. Corrige a mano en las transcripciones los nombres propios que salgan mal escritos.
5. Borra los audios al terminar: solo se guardan las transcripciones, para estudiar la estructura, no para republicar nada.

Si ffmpeg responde «Error opening output files: Invalid argument», el vídeo llega sin pista de audio. Pasa mucho con los más vistos: o es un reel de texto en pantalla con música, o Instagram lo sirve silenciado por los derechos de la música aunque alguien esté hablando. En los dos casos el mensaje está escrito en pantalla, así que se lee de los fotogramas:
1. Baja el vídeo sin audio: `ffmpeg -hide_banner -loglevel error -y -i "<dirección>" -an -c copy investigacion/audio/<id>.mp4`.
2. Saca la vista general y mírala: `python3 <carpeta de esta skill>/scripts/fotogramas.py investigacion/audio/<id>.mp4 investigacion/hojas/<id>.jpg`. Te dice el formato (a cámara, texto sobre imágenes…) y a qué altura salen los subtítulos o el texto.
3. Saca la franja de texto a 3 fotogramas por segundo: añade `--banda <arriba> <abajo>` con la altura que has visto, de 0 a 1 (por ejemplo `--banda 0.68 0.82` si los subtítulos van a la altura del pecho, `--banda 0.08 0.19` si van arriba). Salen una o varias hojas de tiras.
4. Lee las hojas como un texto, de izquierda a derecha y de arriba abajo, y escribe lo que se dice sin las repeticiones (los subtítulos van apareciendo palabra a palabra). Guárdalo en `investigacion/transcripciones/<id>.txt` con una primera línea «(leído de los subtítulos en pantalla)».
5. Borra el vídeo y las hojas.
Si el reel no tiene ni voz ni texto en pantalla, apúntalo como no transcrito. Si un reel devuelve `null` en el navegador de la app, es que no se deja ver sin sesión: apúntalo igual.

## 5. Traducir y desmontar cada viral
El alumno habla español. Todo lo que venga del mercado en inglés se le entrega traducido: traduce cada transcripción en inglés a un castellano natural del país del alumno (no palabra por palabra; los términos que no tienen traducción asentada, como «effort mismatch», se traducen y se deja el original entre paréntesis la primera vez) y guarda las dos versiones. Los comentarios sobre cuentas en inglés también van en español.

De cada transcripción apunta: el gancho (la primera frase), la temática y a qué problema o deseo apunta, la estructura frase a frase y cuál de los 7 tipos de la skill `guiones` es, el formato (a cámara, voz sobre imágenes, texto en pantalla…), el factor de viralidad que tira de él (debate, reflexión, utilidad práctica, tema de alto interés, gancho o tema de masas) y la duración.

## 6. Volcar en el panel
Si el alumno tiene su Panel Valkiria (skill `panel`), escribe en la base de datos del artefacto, en la colección `panel`:
- documento `cuentas`: `{items: [{cuenta, idioma, seguidores, mediana, virales, por_que, foto}]}`, ordenado de mejor a peor, con `por_que` en español;
- documento `virales`: `{items: [{id, cuenta, url, views, seguidores, idioma, texto, texto_original, miniatura}]}`. `texto` va siempre en español: la transcripción si el vídeo es en español, la traducción si es en inglés. `texto_original` solo se rellena en los vídeos en inglés, con la transcripción original. `idioma` es `es` o `en`;
- documento `informe`: `{fecha, texto}`, con las 3-5 temáticas que más tiran, los patrones de gancho que se repiten, los formatos ganadores y lo que nadie está haciendo y podría hacer el alumno. Texto plano, sin Markdown.

**Fotos y portadas.** El panel enseña la foto de cada cuenta y la portada de cada reel, para reconocerlos sin abrirlos:
1. Con el navegador en cualquier página de instagram.com, saca de una vez la imagen de cada perfil y de cada reel elegidos (el fragmento está en `scripts/navegador.js`, «Imágenes de perfiles y reels»): no hace falta abrir cada página.
2. Guarda el resultado en `investigacion/imagenes.txt`, una línea por imagen: `u_<cuenta> <dirección>` o `r_<id del reel> <dirección>`. Las direcciones caducan en unas horas.
3. `python3 <carpeta de esta skill>/scripts/miniaturas.py investigacion/imagenes.txt investigacion/miniaturas`: las descarga y las deja pequeñas (120×120 las fotos, 270×480 las portadas).
4. Súbelas al panel como archivos del artefacto, todas en una sola llamada, y apunta el identificador que devuelve cada una en `foto` (cuentas) o `miniatura` (virales). Si una imagen falla, deja el campo sin poner: el panel la omite.

Ve escribiendo `cuentas` y `virales` según avances, para que el alumno vea el progreso. Sin panel, deja lo mismo en `investigacion/informe.md`.

## 7. Guiones
Dile que en el panel, en Competencia, tiene el botón «Sacar guiones adaptados a mí». Si los pide en el chat, escribe 10 con las reglas de la skill `guiones`:
- mantén el gancho lo más parecido posible al original, traducido de forma natural si era en inglés;
- el resto, adaptado al alumno: sus palabras, su nicho, sus ejemplos. Se toma la idea y la estructura, no el texto;
- descarta los que el alumno no firmaría;
- en cada uno, di de qué viral sale y si recomiendas grabarlo a cámara o hacerlo faceless.
Guárdalos en la colección `guiones` del panel (`texto`, `etiqueta`, `origen: "Competencia"`, `estado: "por-grabar"` o `"faceless"`, `creado`). Pregúntale qué día graba el primero.

## Qué está probado y qué no
Prueba del 23/11/2026 con el nicho «psicóloga especializada en relaciones de pareja», en un Mac:
- Búsqueda: 8 hashtags (4 en español, 4 en inglés) dieron 133 cuentas en menos de un minuto, con sesión iniciada en Chrome.
- Medición: 17 cuentas en unos 2 minutos, 12 reels por cuenta.
- Vídeos: de los 8 reels más vistos, 7 dieron dirección en el navegador de la app y 1 no se dejó ver sin sesión. De esos 7, 4 traían audio y se transcribieron bien (2 en español, 2 en inglés; 49 segundos los cuatro) y 3 llegaron sin pista de audio.
- Instagram no mostró ningún aviso durante la prueba.
- Reels sin audio: probado con dos reels silenciados por derechos de música, uno con los subtítulos a la altura del pecho (`--banda 0.68 0.82`) y otro con los subtítulos arriba (`--banda 0.08 0.19 --fps 2`). Las hojas se generan en menos de un segundo y se leen enteras sin errores. Con eso, 6 de los 8 reels más vistos quedaron transcritos.
- Prueba a tamaño completo del 3/12/2026, nicho «formación de negocio y marca personal para emprendedores»: 8 hashtags dieron 167 cuentas, se midieron 23 y se eligieron 10; de 20 reels, 19 dieron dirección y los 19 traían audio. La transcripción de los 19 tardó unos 4 minutos. Dos no tenían voz y se leyeron de la vista general de fotogramas, sin necesidad de sacar la franja.
- Trucos que salieron en esa prueba: (1) para no repetir un fragmento largo en cada página, guárdalo una vez en `sessionStorage` y ejecútalo con `eval(sessionStorage.getItem(...))`; los resultados también se acumulan ahí entre páginas. (2) Las direcciones de vídeo miden más de 1.200 caracteres: en vez de leerlas una a una, levanta un servidor local que guarde lo que reciba y envíaselas desde la página con un formulario (`form.method = 'POST'`, `form.action = 'http://127.0.0.1:<puerto>/'`, `form.submit()`); `fetch` no sirve porque Instagram lo bloquea. (3) Las imágenes de perfiles y reels sí se pueden sacar con `fetch` desde la página, pero la dirección del vídeo no: hay que abrir cada reel. (4) Si falta `faster-whisper`, instálalo en un entorno propio (`python3 -m venv ~/.valkiria/transcribir`) con una versión de Python que tenga paquetes disponibles; con la más nueva puede no haberlos. (5) Descarta los reels que no son del sector aunque tengan muchas vistas (promociones de locales, colaboraciones).
- Sin probar: reels sin audio cuyo texto cambia de sitio durante el vídeo, una investigación a tamaño completo (25 cuentas, 15-20 reels) y todo el proceso en Windows.
