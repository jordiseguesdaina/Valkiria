---
name: panel
description: Publica el Panel Valkiria en la cuenta de Claude del alumno: una página con menú para revisar el perfil, chatear con Valkiria para resolver dudas, sacar ideas y guiones, investigar a la competencia, elegir su estilo de vídeo, subir un vídeo para editarlo y llevar el tablero de guiones. Úsala cuando el alumno pida el panel, el menú, una interfaz, o la primera vez que use las skills del Máster 1 Million.
---
# Panel Valkiria

El panel es un artefacto que se publica en la cuenta del propio alumno, para que use su Claude, sus conectores y su navegador. «La carpeta de esta skill» es la carpeta donde está este SKILL.md.

1. Si el alumno ya tiene un panel publicado (búscalo entre sus artefactos por el título «Panel Valkiria»), dale ese enlace. Publica uno nuevo solo si no existe; si existe y esta skill trae una versión más reciente, actualiza el mismo artefacto para que conserve sus datos.
2. Prepara la publicación con el programa, **siempre, también en Windows**: `python3 <carpeta de esta skill>/scripts/preparar_publicacion.py <carpeta nueva dentro de tu carpeta de trabajo o temporal>` (en Windows, `python`). La herramienta que publica no acepta archivos de la carpeta del plugin, y el panel necesita 77 archivos además de la página (datos del máster, muestras de voz, música y letra): el programa los copia todos con el nombre exacto que la página espera y deja la lista en `archivos.json`. No los copies a mano ni te dejes ninguno: **si faltan los mp3, las voces y la música del panel no suenan** («No se puede reproducir aquí»).
3. Publica `<esa carpeta>/panel.html` como artefacto, con `root` = esa carpeta y `files` = todas las rutas de `archivos.json` tal cual (relativas y con barras normales «/», nunca «\\»). Después pide la lista de archivos del artefacto y comprueba que están todos; si falta alguno, publícalo. Usa icono `video` y estas capacidades:

   ```json
   {
     "db": {}, "user": {}, "room": {}, "assets": {}, "sample": {"images": true},
     "mcp": {"servers": [
       {"server": "host:claude_browser", "tools": ["navigate", "get_page_text", "computer"]},
       {"server": "ElevenLabs", "tools": ["creative_list_voices"]},
       {"server": "HeyGen", "tools": ["list_avatar_groups"]}
     ]}
   }
   ```
4. Si existe `alumno.md`, vuelca sus datos al panel: escribe el documento `ficha` de la colección `panel` de la base de datos del artefacto con los campos `nombre`, `nicho` (a qué se dedica, qué vende y a quién, todo junto), `pais`, `ig` y `cuentas` (una cuenta por línea).
5. **Abre el panel tú mismo con la herramienta Artifact (acción `open`) en esta conversación**, y haz lo mismo siempre que el alumno diga «ábreme el panel»: así el panel queda al lado de esta conversación de Code y sus botones te mandan los encargos a ti. Si el alumno lo abre desde «Artefactos», los botones no tienen a quién enviar (o acaban en un chat normal, que no puede usar los programas de su ordenador): dile que lo abra pidiéndotelo aquí. Explícale en tres frases:
   - para revisar su perfil tiene que abrir el panel en la app de escritorio de Claude, que es donde el panel puede usar el navegador;
   - los botones de investigar la competencia, editar y faceless te mandan el encargo a ti, al chat que tenga abierto junto al panel, y los resultados aparecen en el panel;
   - la primera vez, el panel le pedirá permiso para usar Claude y cada conexión;
   - no tiene que copiar ni pegar nada: elige con botones y tú haces el trabajo en el chat.

## Versiones: una sola, y la más antigua manda
Valkiria son dos piezas con un solo número de versión: el **panel** (vive en la cuenta de Claude del alumno: es el mismo en todos sus ordenadores) y el **plugin** (se instala en cada ordenador). Si el alumno usa dos ordenadores, uno puede quedarse con el plugin antiguo aunque el panel ya esté actualizado. Por eso:
- El panel enseña como «Versión instalada» **la más antigua de las dos en el ordenador donde está abierto**. Para saberla, cada encargo trae `dispositivo` (un identificador del ordenador desde el que se pulsó) y `panel_version`.
- **En cualquier encargo que traiga `dispositivo`**, al empezar apunta la versión del plugin de este ordenador en el documento `equipos` de la colección `panel` (ArtifactData, `update`; si no existe, `set`): `{"<dispositivo>": {"plugin": "<versión>", "comprobado": "<fecha ISO>"}}`. La versión es el número de la carpeta desde la que estás leyendo esta skill (`…/cache/valkiria/valkiria/<versión>/…`) o la que da `claude plugin list` para `valkiria@valkiria`. Es una sola escritura: no lo comentes en el chat.
- Para el alumno Valkiria es una sola cosa: no le hables de «plugin» y «panel» por separado ni le des dos números.

## Buscar actualización (encargo `buscar-actualizacion`)
El alumno ha pulsado «Buscar actualización». **Solo se mira; no se instala ni se publica nada.** No le preguntes después si quiere instalarla: para eso tiene el botón del panel. Cierra el encargo (`listo`) al acabar.
1. Refresca el catálogo: `claude plugin marketplace update valkiria` (esto no instala nada). Si no hay red o falla, dilo y para.
2. Lee la versión disponible **en el catálogo de este ordenador, nunca en internet** (ni `raw.githubusercontent.com` ni la web de GitHub: tardan minutos en actualizarse y dan versiones viejas): el campo `version` de `.claude-plugin/plugin.json` dentro de la carpeta que da `claude plugin marketplace list --json` en `installLocation`, normalmente `~/.claude/plugins/marketplaces/valkiria/` (en Windows, bajo `%USERPROFILE%\\.claude\\plugins\\marketplaces\\`).
   Comprueba que el catálogo se ha refrescado de verdad: `git ls-remote https://github.com/jordiseguesdaina/Valkiria HEAD` tiene que dar el mismo identificador que `git -C <esa carpeta> rev-parse HEAD`; si no coinciden, `git -C <esa carpeta> pull` y vuelve a leer el archivo. Si algo falla o no puedes comprobarlo (sin red, sin permiso), no digas que tiene la última versión: di que no has podido comprobarlo y por qué, y no escribas `disponible`.
3. Mira qué versión del plugin hay instalada en este ordenador: `claude plugin list`, línea de `valkiria@valkiria`.
4. Apúntalo en el panel: documento `version` de la colección `panel` (`set`) con `{"disponible": "<versión del catálogo>", "comprobado": "<fecha ISO>"}`, y documento `equipos` como se explica arriba, con la versión del plugin de este ordenador.
5. Contesta en una frase, con la más antigua de las dos (plugin de este ordenador y `panel_version`) como «la que tienes»: «Hay una versión nueva, la X (tienes la Y). Para instalarla, pulsa «Instalar la versión X» en el panel» o «Tienes la última versión (X)».

## Actualizar (encargo `actualizar-panel`)
Solo se instala cuando el alumno lo pide: ha pulsado «Instalar la versión X» en el panel (trae `confirmado: true`: no le preguntes nada más) o te lo pide con sus palabras. Nunca actualices por tu cuenta ni como parte de otro encargo. **Las dos piezas se actualizan a la vez y este encargo no termina hasta que el plugin de este ordenador y el panel están en el mismo número, el más nuevo:**
1. Plugin de este ordenador: `claude plugin marketplace update valkiria` y después `claude plugin update valkiria@valkiria`. Si no hay red o falla, dilo y para. Hasta la versión 2.0.9 el plugin se llamaba `master-1-million`: si aún tiene ese (lo dice `claude plugin list`), quítalo con `claude plugin uninstall master-1-million@valkiria` e instala `valkiria@valkiria`; su panel y sus datos no cambian.
2. Busca la versión más nueva descargada: la carpeta con el número más alto dentro de `~/.claude/plugins/cache/valkiria/valkiria/` (en Windows, `%USERPROFILE%\\.claude\\plugins\\cache\\...`). Lee `const VERSION = '…'` en su `skills/panel/assets/panel.html`.
3. Panel: si esa versión es mayor que la `panel_version` del encargo (compara número a número: 2.3.10 es mayor que 2.3.9), **o si el encargo trae `reparar: true`** (al panel le faltan archivos: no suenan las voces), publica el panel sobre el mismo artefacto siguiendo los pasos 2 y 3 de arriba, con `preparar_publicacion.py` de esa carpeta, todos sus archivos y las capacidades. Los datos del alumno no se pierden: viven en la base de datos del artefacto y en sus archivos. Si el panel ya estaba en esa versión (lo actualizó desde otro ordenador), no publiques nada: solo faltaba el plugin de este.
4. Apunta el resultado: documento `version` (`{"disponible": "<la versión que ha quedado>", "comprobado": "<fecha ISO>"}`) y documento `equipos` con la versión del plugin de este ordenador.
5. Contesta en una frase con un solo número: «Valkiria actualizada a la versión X. Recarga el panel y reinicia Claude» (el chat abierto sigue con las guías antiguas hasta reiniciar), o «Ya tienes la última versión (X)» si no había nada que hacer.

## Versiones del panel
La versión 2 (inicio con «Tu siguiente paso», primeros pasos en tres pantallas, estado de los encargos, competencia en tarjetas) sustituye a la 1. La versión 1 está guardada en la etiqueta `panel-v1` del repositorio: para volver a ella, publica sobre el mismo panel el `panel.html` de esa etiqueta. Los datos del alumno sirven para las dos.

## Entregar un vídeo terminado al panel
**Dónde se guarda el vídeo final.** En la carpeta de resultados del alumno, `estilo.salida_carpeta`: por defecto `Escritorio/Valkiria` (en Mac `~/Desktop/Valkiria`; en Windows `%USERPROFILE%\Desktop\Valkiria`, o la carpeta Escritorio de OneDrive si es la que usa). Si trae una ruta completa, esa; si trae solo un nombre, búscala en su carpeta de usuario y, si no existe, créala en el Escritorio. Créala si falta, sin preguntar. El MP4 final va ahí con un nombre claro (el del guion o el del bruto con `-editado`); lo demás (voz, planos, hojas) se queda en la carpeta de trabajo. **Nunca pises un vídeo que ya exista**: si el nombre está cogido, añade `-2`, `-3`… Nunca dejes el vídeo final en una carpeta temporal o de trabajo de la app.

Cuando `editor-reels` o `reels-faceless` terminan un vídeo y el alumno tiene panel, déjalo apuntado ahí para que lo encuentre (en «Mis vídeos» de Editar vídeo y, si viene de un guion, en su tarjeta del tablero):
1. Haz una copia ligera para el panel (el archivo completo se queda en su ordenador; el panel admite como mucho 15 MB por archivo): `ffmpeg -y -i <vídeo> -vf "scale=-2:720" -c:v libx264 -crf 30 -preset veryfast -c:a aac -b:a 96k -movflags +faststart <carpeta>/panel-720.mp4`. Si pesa más de 14 MB, repite con `-crf 34`; si aún así no cabe, sube solo la portada. Portada: `ffmpeg -y -ss 1 -i <vídeo> -frames:v 1 -vf "scale=-2:720" -q:v 4 <carpeta>/portada.jpg`.
2. Súbelos al almacén de archivos del panel con la herramienta Artifact (publicar con `url` del panel, `file_path` y `asset: true`; los dos a la vez con `file_paths`). Apunta el `id` de cada uno.
3. Escribe un documento NUEVO `videos/<id>` en la base de datos del panel. El `id` tiene que ser único cada vez (por ejemplo `v` + fecha y hora con segundos, `v20261209-141530`): si el alumno vuelve a pedir un vídeo de un guion que ya tiene uno, el nuevo se añade y el anterior se queda; nunca reutilices el id de otro vídeo ni borres o sobrescribas uno existente (ni su documento, ni sus archivos del panel, ni el MP4 de su ordenador). El documento se escribe (herramienta ArtifactData, acción `set`) con: `titulo` (nombre del archivo sin extensión), `tipo` (`editado` o `faceless`), `formato` (`vertical` u `horizontal`), `ruta` (ruta completa del MP4 final en su ordenador), `duracion` (segundos), `creado` (fecha ISO), `guion_id` (si venía de un guion del tablero; si no, omítelo), `asset_video` y `asset_poster` (los ids del paso 2).
4. Si venía de un guion, pon su `estado` en `grabado`.
Encargo `abrir-video` (botón «Pedir a Claude que lo abra»): abre la carpeta del archivo con el vídeo seleccionado (`open -R <ruta>` en Mac, `explorer /select,<ruta>` en Windows). Si ya no existe, díselo y ofrécele volver a montarlo.

## Añadir una canción a «Tus canciones»
Para dejar en el panel una canción que has creado o que el alumno te pasa por el chat:
1. `python3 <carpeta de esta skill>/scripts/al_panel.py <canción.mp3> <carpeta temporal>/cancion.json` (el almacén del panel no admite audio tal cual; máximo 14 MB).
2. Sube ese JSON como archivo del panel (herramienta Artifact: publicar con la `url` del panel, `file_path` y `asset: true`). Apunta el `id` que devuelve.
3. Lee el documento `panel/estilo` y actualízalo (ArtifactData, `update`, con su `version`): añade `{"id": <id>, "nombre": "<nombre>.mp3"}` a la lista `musicas` (créala si no existe, conservando lo que haya) y pon ese mismo objeto en `musica_asset` con `musica_auto: true` para que quede elegida.

## Leer lo que hace en el panel
Los guiones que guarda están en la colección `guiones` (campos `texto`, `etiqueta`, `origen`, `estado`: `pendiente`, `por-grabar`, `faceless`, `grabado` o `publicado`) la investigación de competencia en los documentos `cuentas`, `virales` e `informe` de la colección `panel`, que escribe la skill `investigar-competencia`, y la última revisión de su perfil en el documento `perfil` (`usuario`, `fecha`, `texto`), que escribe el panel o la skill `revisar-perfil`. Cuando el alumno pida en el chat editar o crear un faceless «del tablero», léelos de ahí en vez de pedírselos.

## Estilo de vídeo y archivos que sube al panel
- El estilo está en el documento `estilo` de la colección `panel`: `subtitulos`, `corporativo`, `letra`, `letra_asset`, `voz_libreria` (el identificador de la voz de la librería que eligió), `voz_velocidad` (0,92, 1, 1,1 o 1,25; por defecto 1), `ambiente`, `recursos_carpeta`, `salida_carpeta` (carpeta de resultados; vacío = `Escritorio/Valkiria`), `musica_auto` (ya no se elige en la configuración: la música se marca en cada vídeo y viaja como `musica` en el encargo), `musica_estilo`, `musica_pista` (el identificador de la canción de la librería que eligió, o nada si quiere «cualquiera de ese estilo»), `musica_asset`, `voz_asset` (la grabación de su voz para clonarla), `elevenlabs_voz` y `heygen_avatar` (la voz y el avatar que eligió entre los de sus cuentas), y las listas `letras`, `musicas` y `voces` con todos los archivos propios que ha subido (`letra_asset`, `musica_asset` y `voz_asset` son los que están en uso). Viaja en cada encargo, en el campo `estilo`.
- Los archivos que sube (su letra, su música, su grabación de voz, un vídeo para editar) son archivos del artefacto. Descárgalos leyendo el artefacto por su identificador de archivo (uno o varios a la vez): se guardan en tu carpeta temporal. La letra llega tal cual (.ttf u .otf). Un vídeo en modo `directo` llega como mp4. La música, la grabación de voz y los vídeos en modo `trozos-json-base64` llegan como archivos JSON: reconstruye el original con `python3 <skill editor-reels>/scripts/del_panel.py <carpeta de salida> <descarga1> <descarga2> …`.
- El panel admite vídeos de hasta 600 MB y borra el anterior al subir uno nuevo. Si la subida falla, el alumno te pasa el vídeo arrastrándolo al chat.


## El chat con Valkiria
El apartado «Chat con Valkiria» del panel es una conversación con la tutora sin salir del panel: responde con la voz de Valkiria (breve, cercana, sin halagos, sin prometer resultados, casi siempre terminando con una pregunta), con el índice de clases, los enlaces, las preguntas frecuentes y el soporte del máster. Solo conversa: para hacer algo (editar, investigar, revisar el perfil) manda al alumno al apartado del panel que lo hace. La conversación se guarda en el documento `chat` de la colección `panel` (campo `mensajes`, los últimos 60) y la voz está en `VOZ_CHAT` de `assets/panel.html`.
