---
name: reels-faceless
description: Crea reels sin que el alumno se grabe, a partir de un guion: vídeos de recurso con voz en off (una voz de la librería del máster o su propia voz, clonadas en su ordenador, o su voz de ElevenLabs) y subtítulos, o su avatar de HeyGen con su voz; con música libre de derechos si la quiere y con sus colores y su letra. Úsala cuando el alumno pida un reel faceless, un vídeo sin cara, convertir un guion en vídeo sin grabarse, o llegue del panel el encargo «reel-faceless».
---
# Reels faceless

Sigue el tono de la skill `valkiria`. Explica cada paso en una frase, sin jerga. Trabaja en una subcarpeta `faceless/<nombre>/` de la carpeta del alumno. «La carpeta de esta skill» es donde está este SKILL.md; sus scripts están en `scripts/`.

Un reel faceless lleva siempre voz en off y subtítulos. No hagas reels de solo texto.

En Windows las órdenes son las mismas cambiando `python3` por `python`. Los scripts funcionan igual en Mac y en Windows.

## Sin confirmaciones: el trabajo se hace del tirón
Cuando el alumno encarga un vídeo (desde el panel o por el chat), hazlo entero sin parar a preguntar. No pidas visto bueno del storyboard, de la lista de cortes ni de los fotogramas de muestra; no avises de que ElevenLabs o HeyGen gastan créditos ni pidas permiso para generar; no pidas permiso para instalar lo que falte. Las hojas y listas las revisas tú, corriges lo que veas y sigues. Si falta un dato, elige la opción por defecto y dilo al entregar. Solo te paras si de verdad no puedes seguir: falta un archivo o un conector, o el alumno tiene que iniciar sesión. Al entregar cuenta en dos líneas lo que has decidido por él.

**Si el encargo trae `encargo_id`**, mantén al día su documento `encargos/<encargo_id>` del panel como explica la skill `valkiria` («Encargos que llegan del panel»): `en-marcha` al empezar y, sin falta, `listo` (o `error`) al terminar. Si no lo cierras, el panel sigue diciendo que Claude está con ese encargo.

## 1. Lo que hace falta
`ffmpeg` y `ffprobe` (Mac: `brew install ffmpeg`; Windows: `winget install Gyan.FFmpeg`), Python 3.9 o superior con `faster-whisper` (`python3 -m pip install faster-whisper`; la primera transcripción descarga el modelo, unos 500 MB). Si falta algo, instálalo sin preguntar. Ojo en Mac: desde 2026 el `ffmpeg` normal de Homebrew viene sin la función de subtítulos; si un script falla con «No such filter: 'subtitles'», instala `brew install ffmpeg-full` y lanza los scripts con `PATH=/opt/homebrew/opt/ffmpeg-full/bin:$PATH` delante.

## 2. El guion, el formato y el estilo
Parte de un guion: el que venga en el encargo del panel (`guion`), uno del tablero o uno de la skill `guiones`. El guion se dice entero: no lo acortes.

Si el formato viene en el encargo (`formato` y `voz`), úsalo sin preguntar. Si no viene y es un encargo, usa la voz de la librería que tenga elegida; solo si te lo pide por el chat sin decir cuál, pregunta una vez cuál quiere:
- **Voz de la librería** (`voz-y-recursos` con voz `libreria`): una de las voces del máster (todas con acento de España), la que eligió en el panel (`estilo.voz_libreria`). Gratis y sin cuentas: se genera en su ordenador. Es la opción por defecto.
- **Mi voz clonada** (`voz-y-recursos` con voz `clonada`): su propia voz, clonada gratis en su ordenador (Mac o Windows) a partir de una grabación de unos 30 s que subió al panel.
- **Mi voz de ElevenLabs** (`voz-y-recursos` con voz `elevenlabs`): lo mismo con su voz clonada en ElevenLabs.
- **Mi avatar** (`avatar`): su avatar de HeyGen dice el guion con su voz, y se le ponen subtítulos.

El estilo: usa el campo `estilo` del encargo (o el documento `estilo` de su panel) tal cual en el plan, como en el paso 5. Si trae `letra_archivo`, descárgalo del panel (skill `panel`) y pon su ruta en `letra`. Sin estilo, los subtítulos son blancos con sombra suave y la letra Uni Sans Heavy Italic. Un reel sin cara lleva solo subtítulos: sin título, sin cajas y sin logo.

**Subtítulos.** Siempre con la letra al mismo tamaño y con tres palabras como mucho en pantalla a la vez. El montador lo hace solo: si un grupo no cabe en una línea, pone menos palabras; nunca encoge la letra. No cambies `tam_subtitulo` de un vídeo a otro ni dentro del mismo vídeo.

**Colores.** `subtitulos` es el color de todo el texto (blanco por defecto). `corporativo` se usa solo si el guion tiene una llamada a la acción, y solo en ella: la palabra clave que se anuncia («comenta GUÍA» → `GUÍA`) o la frase de la llamada («visita mi perfil», «haz clic en el enlace»). Ponlas en `destacar` del plan, escritas como se dicen. Nunca destaques otras palabras de los subtítulos. Si el guion no tiene llamada a la acción, deja `destacar` fuera.

## 3. La voz
**De la librería (la opción por defecto).** Guarda el guion en `faceless/<nombre>/guion.txt` y:

`python3 <scripts>/voz_clonada.py faceless/<nombre>/guion.txt faceless/<nombre>/voz.mp3 --voz <estilo.voz_libreria.id>`

Las voces son `hombre-neutra`, `hombre-grave`, `hombre-suave`, `hombre-educativo`, `hombre-sabio`, `mujer-neutra`, `mujer-suave`, `mujer-alegre` y `mujer-educativa` (`--lista` las enseña); sin estilo, `hombre-neutra`. El script baja la muestra de esa voz de Google Drive la primera vez y la clona en el ordenador con el mismo modelo que la voz propia: vale todo lo que dicen los puntos 3 a 5 de «Su propia voz» (primera instalación, velocidad según el ordenador, avisos). Las muestras son para generar los vídeos del alumno: no las repartas sueltas. No hay otra voz gratuita: no instales `edge-tts` ni uses la voz del sistema.

**Su propia voz, clonada en su ordenador.** La muestra viene en el estilo como `voz_propia` (`asset_id`, `nombre`, `formato: json-base64` y `texto`, que es lo que el panel le pidió leer). Si no viene, pídele que suba su grabación en Configuración del negocio del panel («Mi voz, clonada en tu ordenador») o que te la arrastre al chat; sirve cualquier audio de 15 a 40 s hablando con calma, sin música ni ruido.
1. Descarga la muestra del panel (skill `panel`) y reconstrúyela con `del_panel.py` en `faceless/<nombre>/muestra/`.
2. Guarda el guion en `faceless/<nombre>/guion.txt` y lanza:

   `python3 <scripts>/voz_clonada.py faceless/<nombre>/guion.txt faceless/<nombre>/voz.mp3 --muestra faceless/<nombre>/muestra/<archivo> --muestra-texto "<texto de voz_propia>"`

   Si la muestra la grabó libremente (no leyó el texto del panel), omite `--muestra-texto`: el script la transcribe con faster-whisper.
3. El script detecta el ordenador y elige solo: en un Mac con chip Apple usa la versión para Apple; en Windows o Linux con tarjeta gráfica NVIDIA, la versión normal con la tarjeta; y sin tarjeta (o en un Mac con Intel), la versión normal en el procesador con el modelo pequeño. La primera vez crea un entorno de Python en la carpeta `.valkiria/voz` del usuario y descarga el modelo Qwen3-TTS (de 2,5 a 4,5 GB): avísale de que tarda varios minutos y de que es solo la primera vez. Necesita Python 3.10 a 3.13 (Mac: `brew install python@3.12`; Windows: `winget install Python.Python.3.12`) y 16 GB de memoria recomendados. Con chip Apple o tarjeta NVIDIA, un guion de un minuto tarda alrededor de un minuto. Sin ninguna de las dos tarda varios minutos: díselo antes de empezar, lánzalo en segundo plano y ofrécele ElevenLabs o grabar él el guion si no quiere esperar.
4. El script avisa si el audio no dice lo que ponía el guion o dura algo raro: en ese caso vuelve a generarlo una vez y, si sigue mal, díselo y ofrécele otra voz de la librería.
5. Si la instalación falla (poco disco, sin red, Python no compatible), díselo con lo que imprime el script y ofrécele ElevenLabs o grabar él el guion. No intentes instalar el modelo de otra forma.
Qwen copia la entonación de la muestra: si la voz sale rara, lo normal es que la grabación tenga ruido, música o frases cortadas; que la repita leyendo el texto del panel.

**ElevenLabs.**
1. Si el estilo trae `voz_elevenlabs` (`voice_id` y `nombre`), es la voz que eligió en Configuración del negocio: usa esa sin preguntar. Si no, busca sus voces con el conector: si tiene una voz propia clonada, usa esa; si no, elige una en español que encaje y dile cuál.
2. Genera directamente, sin pedir presupuesto ni avisar del coste, una sola toma del guion entero. No repitas la llamada para reintentar: cobra otra vez.
3. Descarga el audio a `faceless/<nombre>/voz.mp3` desde la dirección que devuelve el conector.
4. Si no tiene el conector, dile cómo activarlo (Ajustes de Claude → Conectores → ElevenLabs) y ofrécele mientras una voz de la librería.

**Su propia grabación.** Si prefiere grabar el guion con el móvil y pasarte el audio, sirve igual.

**Velocidad de la voz.** Si el estilo trae `voz_velocidad` distinto de 1 (0,92 un pelín más lenta; 1,1 un pelín más rápida; 1,25 mucho más rápida), añade `--velocidad <voz_velocidad>` a `voz_clonada.py`, tanto con una voz de la librería como con la suya. Cambia la velocidad sin cambiar el tono. Con ElevenLabs o el avatar no se aplica.

El guion se genera de una vez, sin uniones; solo se parte si pasa de unos dos minutos. El final de la voz no se apaga.

Transcribe la voz para saber cuánto dura cada frase: `python3 <scripts>/palabras.py faceless/<nombre>/voz.mp3 faceless/<nombre>/palabras.json --idioma es`. Corrige en `palabras.json` los nombres mal escritos (solo el texto, nunca los tiempos): de ahí salen los subtítulos.

## 4. Los vídeos de recurso
El `ambiente` del estilo marca qué imágenes buscar:
- `motivacional`: imágenes épicas. Entrenamiento, esfuerzo, gente corriendo o subiendo, amaneceres, montañas, mar, ciudad de noche. Busca en Pexels cosas como «athlete training», «running sunrise», «mountain summit», «boxing gym», «storm ocean».
- `neutro`: el día a día que ilustra cada frase de forma literal (oficina, manos, objetos, calle).
- `alegre`: imágenes luminosas, cercanas y divertidas. Gente riendo, amigas, café, flores, colores claros, casa bonita. Busca «friends laughing», «woman smiling», «bright kitchen», «confetti».

Si el encargo del panel trae `recursos`, respétalo: `propios` es la carpeta del alumno (`recursos_carpeta`), `internet` es Pexels o Mixkit; si trae los dos, primero lo suyo y lo demás de internet. Sin ese campo, un recurso por frase o por idea, por este orden:
1. Vídeos y fotos del propio alumno. Si el estilo trae `recursos_carpeta`, mira primero ahí (si la ruta no es completa, búscala dentro de su carpeta de usuario). Si no hay carpeta, usa vídeos de internet. El reel es vertical salvo que el encargo diga `horizontal`: no lo preguntes. Sus vídeos se revisan antes de elegir (apartado «Recursos propios» de abajo).
2. Pexels, que es gratis y permite uso comercial:
   - busca en el navegador `https://www.pexels.com/search/videos/<idea en inglés>/?orientation=portrait` (o `landscape` para un vídeo horizontal) y lee los identificadores de los vídeos (enlaces `/video/…-<número>/`);
   - elige los que ilustran la frase, sin marcas ni caras de famosos;
   - descárgalos a `faceless/<nombre>/clips/<número>.mp4` con `curl -L -A "Mozilla/5.0" -e "https://www.pexels.com/" -o <destino> "https://www.pexels.com/download/video/<número>/"`. Pesan entre 10 y 80 MB cada uno;
   - saca un fotograma de cada uno y míralos antes de usarlos;
   - apunta el enlace de cada vídeo en `faceless/<nombre>/recursos.md`.
3. Si Pexels no deja descargar (el archivo pesa unos pocos KB y contiene «Just a moment», o responde 403), es su verificación contra robots: no intentes saltártela ni repitas. Usa Mixkit, que también es gratis y de uso comercial: `python3 <scripts>/recursos_mixkit.py <tema en inglés> faceless/<nombre>/clips --n 2` por cada idea (por ejemplo `alarm-clock`, `invoice`, `laptop-night`, `accountant`). Son casi todos horizontales y de menos resolución: díselo al alumno al entregar.

Nunca uses vídeos de otras cuentas de Instagram.

### Recursos propios: qué trozos valen
Los vídeos del alumno suelen estar grabados a mano: no todo vale. Antes de elegir planos, revisa su carpeta:

`python3 <scripts>/recursos_propios.py "<recursos_carpeta>" --hoja faceless/<nombre>/tramos.jpg`

- Necesita opencv y numpy (`python3 -m pip install "opencv-python-headless<5" numpy`; instálalo sin preguntar) y descarga una vez dos detectores pequeños (4 MB en total). No crea ni cambia nada en la carpeta del alumno: apunta el resultado en `~/.valkiria/recursos`, así que la carpeta solo se mide la primera vez (medio minuto por cada tres minutos de vídeo en un Mac reciente) y después solo los vídeos nuevos o cambiados.
- Imprime, por vídeo, los **tramos utilizables** (`desde`, `hasta`, nota de 0 a 10): cámara quieta o con movimiento suave, imagen nítida y con luz. Lo que tiembla mucho, los barridos bruscos y lo desenfocado queda fuera. También dice si el tramo tiene algo de temblor (mejor evitarlo si hay otro) y si sale una persona.
- Un plano sin nadie (unas manos tecleando, un objeto, un paisaje) vale igual que uno con persona: no lo descartes por eso.
- Mira la hoja `tramos.jpg` (un fotograma por tramo) y elige para cada frase un tramo que encaje. En el plan, cada plano va **dentro de un tramo**: `desde` ≥ el `desde` del tramo y `desde` + `dur` ≤ su `hasta`. A igual encaje, el de mejor nota. Reparte: no repitas el mismo trozo mientras queden otros.
- No hay que hacer nada más: al montar, `faceless.py` reconoce esos vídeos y, si un horizontal pasa a vertical y sale una persona, el recorte la sigue (cara o cuerpo, también de espaldas) como lo haría un operador de cámara: quieto mientras la persona siga cerca del centro, y con arranque y frenada suaves cuando se desplaza. Si detrás hay una pantalla con su cara proyectada, sigue a la persona del escenario, no a la pantalla. Sin persona, recorta por el centro. Si avisa de que un plano cae fuera de los tramos utilizables, muévelo.
- **Los vídeos no se estabilizan**: se dejan como se grabaron. (Se probó una estabilización el 9/12/2026 y metía temblor en planos con pantallas o con la persona moviéndose; está quitada. No pongas `"estabilizar": true` en los planos.) Por eso importa elegir tramos de buena nota: si casi nada de la carpeta sale utilizable, díselo al alumno, le toca grabar con el móvil apoyado o con trípode.
- Los vídeos de internet (Pexels, Mixkit) no se revisan ni se estabilizan.
- Si no se puede instalar opencv, sigue como antes (un fotograma de cada vídeo y recorte centrado) y díselo.

## 5. La música
Mira el estilo:
- si trae `musica_propia`, descárgala del panel y reconstrúyela con `del_panel.py` (lo explica la skill `panel`); esa es la música;
- si no, y trae `musica_pista` (la canción concreta que eligió en la librería del panel: `id`, `nombre`, `categoria`), baja esa: `python3 <scripts>/musica.py <categoria> faceless/<nombre>/musica.mp3 --pista <id>`;
- si no, y `musica_auto` es verdadero (o no hay estilo), baja una del estilo que eligió: `python3 <scripts>/musica.py <musica_estilo> faceless/<nombre>/musica.mp3`. Los estilos son `motivacional`, `epica`, `tranquila`, `alegre`, `energica`, `emotiva`, `corporativa`, `lofi`, `misterio`, `cinematografica` y `jazz` (por defecto `motivacional`). Con `--lista` ves lo que hay y con `--numero N` eliges una. Apunta en `recursos.md` lo que imprime;
- si el encargo trae `musica: false` (desmarcó «Añadir música de fondo» al pedir ese vídeo; `estilo.musica_auto` llega entonces en falso), no pongas música: la añade él al publicar. Sin ese dato, se pone.

El script busca primero en la librería de música del máster (canciones instrumentales de 3 minutos, las mismas que el alumno escucha en el panel; se bajan de Google Drive) y, si esa canción aún no tiene enlace o Drive no responde, usa una pista de Mixkit del mismo estilo y lo avisa: díselo al alumno si había elegido una canción concreta. Las de la librería son para los vídeos del alumno: no las repartas sueltas. Las de Mixkit son gratis para vídeos en redes, también comerciales, sin atribución. Aun así Instagram o TikTok pueden marcar cualquier música: si le pasa, que publique la versión sin música (quita `musica` del plan y vuelve a montar).

## Música con su ElevenLabs (encargo `crear-musica`, o cuando la pida)
El alumno puede componer sus propias canciones con su cuenta de ElevenLabs. Es para sus propios vídeos: la licencia de ElevenLabs no permite repartir las pistas a otras personas, no las compartas ni las guardes fuera de su panel y su ordenador.
1. Hace falta el conector completo de ElevenLabs, el que tiene música. Si solo tiene el de voz (no aparece ninguna herramienta de música ni de flujos con nodo `music`), díselo: se añade en Ajustes de Claude → Conectores → Añadir conector personalizado, con la dirección `https://api.elevenlabs.io/v1/mcp`. Mientras, sigue con la música automática.
2. Escribe la descripción en inglés, en una o dos frases, con género, ánimo, instrumentos y tempo, a partir del `estilo` y la `descripcion` del encargo (`motivacional`: sube poco a poco, piano y cuerdas; `epica`: orquesta de película, percusión grande; `tranquila`: piano o pads suaves, sin batería; `alegre`: ukelele, palmas, ritmo ligero; `energica`: electrónica con ritmo marcado). Siempre instrumental, sin voz, y con la duración pedida (75 s si no dice otra).
3. Crea el nodo de música (modelo `eleven_music_v2_5` o el más nuevo que ofrezca su cuenta) con `duration_seconds`, `lyrics_type: instrumental` e `instrumental: true`, sin pedir presupuesto ni esperar confirmación.
4. Genera una sola toma (`generations_count: 1`). No repitas la llamada para reintentar: cobra otra vez. Espera a que termine y descarga el mp3 a `musica/<estilo>-<n>.mp3` en su carpeta.
5. Añádela a «Tus canciones» de su panel como explica la skill `panel` («Añadir una canción a Tus canciones») y dile que ya la tiene ahí para escucharla y elegirla.

## 6. El plan
Escribe `faceless/<nombre>/plan.json` (rutas relativas a ese archivo):

```json
{
  "voz": "voz.mp3", "palabras": "palabras.json", "musica": "musica.mp3",
  "formato": "vertical", "ambiente": "neutro", "destacar": ["GUÍA"],
  "estilo": {"subtitulos": "#ffffff", "corporativo": "#D7191F", "letra": "Uni Sans Heavy Italic"},
  "planos": [
    {"recurso": "clips/6406090.mp4", "desde": 3, "dur": 4.0},
    {"recurso": "fotos/local.jpg", "dur": 3.5}
  ]
}
```
- En `dur` pon lo que dura cada frase según `palabras.json`, cambiando de plano justo antes de que empiece la frase siguiente. Ningún plano de más de 6 s: parte las frases largas en dos planos. El último plano se ajusta solo a la duración de la voz.
- `desde` es el segundo del recurso en el que empieza el plano. Puedes repetir un recurso con otro `desde`. Las fotos llevan un acercamiento suave.
- Deja fuera del `estilo` los colores que vengan vacíos.
- `ambiente`: el del estilo. `motivacional` oscurece un poco el vídeo y le da contraste, sin quitarle color; `alegre` le sube la luz y el color; `neutro` lo deja casi como está.

## 7. Storyboard, montaje y revisión
1. `python3 <scripts>/faceless.py faceless/<nombre>/plan.json x.mp4 --storyboard faceless/<nombre>/storyboard.jpg`: una hoja con un fotograma por plano y la lista de subtítulos. Mírala tú, corrige lo que no encaje y sigue: no se la enseñes para pedirle el visto bueno.
2. `python3 <scripts>/faceless.py faceless/<nombre>/plan.json faceless/<nombre>/<nombre>.mp4`: monta a 30 fps, con los subtítulos en mayúsculas y en el centro del vídeo, la música muy por debajo de la voz y el sonido a −14 LUFS. El vídeo termina en seco: ni la voz ni la música se apagan poco a poco al final. No añadas fundidos de salida por tu cuenta.
3. `python3 <scripts>/revisar.py faceless/<nombre>/<nombre>.mp4 faceless/<nombre>/revision` y mira las hojas de fotogramas: los textos se leen y no se pisan.

## 8. Formato «mi avatar»
1. Si el estilo trae `avatar_heygen` (`group_id`, `nombre` y `voice_id`), es el avatar que eligió en Configuración del negocio: usa ese sin preguntar, con su voz. Si no, mira sus avatares con el conector de HeyGen (los suyos, no los públicos). Si no tiene ninguno o no tiene el conector, díselo y ofrécele una voz de la librería.
2. Si tiene varios y no ha elegido, usa el primero de los suyos, con la voz propia de ese avatar, y dile cuál al entregar.
3. Genera el vídeo directamente, sin avisar de los créditos ni pedir visto bueno. **Siempre vertical y a pantalla completa**: `aspectRatio: "9:16"` y `fit: "cover"`, los dos, aunque el avatar esté grabado en horizontal (muchos lo están: mira `preferred_orientation` del look). Sin `fit: "cover"`, HeyGen encaja un avatar horizontal en el centro del vertical con franjas arriba y abajo, y eso no se entrega nunca. No repitas la generación para reintentar.
   **Qué modelo y calidad (criterio fijo, 2/12/2026):** el motor por defecto del conector, Avatar 6 Turbo (`heygen-avatar-6-turbo`), a 1080p. Es el más barato de los actuales y para un reel sobra: Instagram y TikTok recomprimen todo a 1080×1920, así que 2K o 4K gastan créditos sin que se note, y Avatar 6 Pro (`heygen-avatar-6`, más créditos) solo si el alumno lo pide expresamente para un vídeo concreto. No uses el modo `fast` (cuesta más) ni Avatar III salvo que la API diga que su avatar antiguo no admite Avatar 6; en ese caso reintenta con Avatar III y díselo. La voz: la del avatar (`voice_id` del `avatar_heygen` elegido) con el motor que indique `get_video_voice_capabilities`. Sin fondo nuevo, sin quitar el fondo y sin subtítulos de HeyGen: los subtítulos los pone `editor-reels` con su estilo.
4. Descarga el vídeo y **mira un fotograma antes de seguir**: la persona tiene que ocupar todo el vertical (1080×1920), sin franjas blancas, negras ni borrosas. Si aun así hay franjas, no generes otro: recorta la zona de la imagen centrada en la persona y amplíala hasta llenar el vertical, por ejemplo `ffmpeg -i avatar.mp4 -vf "crop=<alto×9/16>:<alto de la imagen>:<x>:<y>,scale=1080:1920:flags=lanczos" -c:a copy avatar-vertical.mp4`, y dile al entregar que ha perdido algo de nitidez.
5. Pásalo por `editor-reels` sin cortes (el avatar no repite tomas): ahí lleva los subtítulos, un poco por debajo del centro, como cualquier vídeo donde habla alguien. Sin título.
6. **Ponle la música de fondo igual que a un reel con imágenes de recurso**: elige la música con las mismas reglas del apartado 5 (su canción propia, la pista de la librería o una del estilo elegido en el panel; ninguna si `musica_auto` es falso) y añádela con `python3 <scripts>/musica_fondo.py <vídeo montado> faceless/<nombre>/musica.mp3 faceless/<nombre>/<nombre>.mp4`. Va muy por debajo de la voz y termina en seco.
7. Revisa el resultado con `revisar.py` como en el apartado 7: vertical, a pantalla completa, con subtítulos y con música.

## 9. Entregar
**Dónde se guarda el vídeo final.** En la carpeta de resultados del alumno, `estilo.salida_carpeta`: por defecto `Escritorio/Valkiria` (en Mac `~/Desktop/Valkiria`; en Windows `%USERPROFILE%\Desktop\Valkiria`, o la carpeta Escritorio de OneDrive si es la que usa). Si trae una ruta completa, esa; si trae solo un nombre, búscala en su carpeta de usuario y, si no existe, créala en el Escritorio. Créala si falta, sin preguntar. El MP4 final va ahí con un nombre claro (el del guion o el del bruto con `-editado`); lo demás (voz, planos, hojas) se queda en la carpeta de trabajo. **Nunca pises un vídeo que ya exista**: si el nombre está cogido, añade `-2`, `-3`… Nunca dejes el vídeo final en una carpeta temporal o de trabajo de la app.

Entrega el MP4, di de dónde sale cada recurso y la música, y lo que no has podido comprobar (el audio no lo oyes). No publiques nada: lo sube el alumno. Si tiene Panel Valkiria, déjalo apuntado allí como explica la skill `panel` («Entregar un vídeo terminado al panel», tipo `faceless`, con el `guion_id` si venía del tablero): así lo encuentra en «Mis vídeos» y en su guion.

## Qué está probado
El 2/12/2026, en un Mac con chip M5, `voz_clonada.py` generó 33 s de voz a partir de una muestra de 23 s en 55 s (con el modelo ya descargado), creando el entorno de Python él solo. La subida de la grabación desde el panel publicado no se ha probado.
El 26/11/2026 Pexels bloqueó las descargas automáticas con una verificación contra robots; ese día se completó un reel de 75 s con vídeos de Mixkit. Pruebas del 23 y 24/11/2026 en un Mac: búsqueda y descarga de vídeos de Pexels sin clave; un reel de 52 s con voz gratuita, música de Mixkit y 13 planos, con subtítulos sincronizados y volumen correcto; otro con una voz de ElevenLabs generada por el conector (123 créditos por 9,5 s); una foto como recurso. El listado de avatares de HeyGen funciona; no se ha generado ningún vídeo con avatar (gasta créditos) ni se ha probado en Windows.
