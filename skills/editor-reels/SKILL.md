---
name: editor-reels
description: Edita vídeos de una persona hablando a cámara de forma sencilla: elige el mejor micro, limpia la voz (ruido y eco) en local, corta silencios, tomas repetidas y muletillas, y pone subtítulos de una palabra a la vez. Si el bruto es horizontal, lo pasa a vertical siguiendo la cara de lado a lado. Sin zooms, sin títulos, sin logo y sin efectos. Úsala cuando el alumno pase un vídeo en bruto para editar, pida subtítulos para un vídeo o llegue del panel el encargo «editar-reel».
---
# Editor de reels simple

Hace tres cosas: limpiar la voz, cortar y subtitular. No pongas zooms, acercamientos, títulos, logos, gráficos, llamadas a la acción ni cambios de color. El tamaño del encuadre es el mismo de principio a fin; solo si el bruto es horizontal, la ventana vertical se desplaza de lado a lado para seguir la cara (paso 7).

Todo se hace en este ordenador, con herramientas gratuitas. No subas el vídeo ni el audio a ningún servicio.

## Sin confirmaciones: el trabajo se hace del tirón
Cuando el alumno encarga un vídeo (desde el panel o por el chat), hazlo entero sin parar a preguntar. No pidas visto bueno del storyboard, de la lista de cortes ni de los fotogramas de muestra; no avises de que ElevenLabs o HeyGen gastan créditos ni pidas permiso para generar; no pidas permiso para instalar lo que falte. Las hojas y listas las revisas tú, corriges lo que veas y sigues. Si falta un dato, elige la opción por defecto y dilo al entregar. Solo te paras si de verdad no puedes seguir: falta un archivo o un conector, o el alumno tiene que iniciar sesión. Al entregar cuenta en dos líneas lo que has decidido por él.

## Cuando el encargo llega del Panel Valkiria
- Habla con el alumno en el tono de la skill `valkiria`: cada paso en una frase, sin jerga. Trabaja en una subcarpeta `edicion/` junto al vídeo. «La carpeta de esta skill» es donde está este SKILL.md.
- **El vídeo.** Si el encargo trae `video`, descárgalo del panel como explica la skill `panel` (apartado «Estilo de vídeo y archivos que sube al panel»); si viene en trozos, reconstrúyelo con `python3 <carpeta de esta skill>/scripts/del_panel.py`. Si no viene, el alumno lo arrastra al chat.
- **El formato.** `vertical` (1080×1920, por defecto) u `horizontal` (1920×1080): el que venga en el encargo (es el que el alumno eligió en el panel): úsalo tal cual, sin preguntar ni pedir que lo confirme, aunque el bruto esté grabado en el otro sentido. Si no viene, vertical. En horizontal no hay seguimiento de cara ni recorte: el bruto va entero a 1920×1080, y los subtítulos siguen las mismas reglas de abajo con el tamaño a escala (54 px sobre 1080 de alto, centro del texto hacia el 72 %).
- **La letra.** Si el `estilo` del encargo trae `letra_archivo`, descárgalo del panel y usa esa letra para los subtítulos; si trae una `letra` de la lista, está en `assets/fonts/` de esta skill. Sin estilo, Arial Bold como dice el paso 8. Los subtítulos van en el color `subtitulos` del estilo (blanco si no lo trae) y no hay título. El color `corporativo` solo se usa si en el vídeo se dice una llamada a la acción, y solo en ella: la palabra clave que se anuncia («comenta GUÍA») o la frase de la llamada («visita mi perfil»). Ninguna otra palabra se destaca.
- Solo sirve para vídeos de una persona hablando a cámara. No sirve para demostraciones, planos de manos, pantallas grabadas ni vídeos sin voz: si es de esos, dilo antes de empezar.
- Al entregar, no publiques nada: lo sube el alumno, y anímale a subirlo hoy. Si tiene Panel Valkiria, deja el vídeo apuntado allí como explica la skill `panel` («Entregar un vídeo terminado al panel», tipo `editado`, con el `guion_id` si el encargo lo traía): así lo encuentra en «Mis vídeos» y, si venía de un guion, en su tarjeta del tablero.

1. Comprueba que hay ffmpeg, whisper.cpp (`whisper-cli` con el modelo `ggml-small.bin`) y Python con Pillow. Para brutos horizontales hacen falta además `opencv-python-headless` y numpy, y el modelo de caras YuNet (`face_detection_yunet_2023mar.onnx`, 230 KB, del repositorio oficial `opencv/opencv_zoo`). Si falta algo, instálalo sin preguntar.

2. Elige el micro y deja la voz en mono dual:
   - mira cuántas pistas y canales de audio trae el vídeo (`ffprobe -select_streams a -show_entries stream=index,channels,channel_layout`);
   - si hay dos canales (o varias pistas), mide la sonoridad de cada uno por separado en un tramo donde se hable: `ffmpeg -i <vídeo> -af "pan=mono|c0=c0,ebur128" -f null -` y lo mismo con `c0=c1`;
   - si se diferencian en más de 3 LU, son micros distintos: quédate solo con el más alto (es el que está más cerca de la boca) y descarta el otro. Si se diferencian menos, usa el canal izquierdo;
   - trabaja a partir de aquí solo con ese canal: transcripción, silencios, limpieza y montaje;
   - el audio final lleva la misma voz en los dos lados: `pan=stereo|c0=cX|c1=cX` (X es el canal elegido). Comprueba al final que izquierda y derecha miden lo mismo;
   - dime qué canal has elegido y por cuánta diferencia.

3. Limpia la voz para que se acerque a un audio de estudio. Hazlo sobre el canal elegido entero, antes de cortar:
   - **Ruido, con DeepFilterNet** (gratuito, licencia MIT/Apache, funciona sin conexión). Si no existe `deep-filter`, descarga el binario de tu sistema desde `https://github.com/Rikorose/DeepFilterNet/releases` (versión 0.5.6):
     - Mac con Apple Silicon: `deep-filter-0.5.6-aarch64-apple-darwin`
     - Mac con Intel: `deep-filter-0.5.6-x86_64-apple-darwin`
     - Linux: `deep-filter-0.5.6-x86_64-unknown-linux-musl`
     - Windows: `deep-filter-0.5.6-x86_64-pc-windows-msvc.exe`
     Guárdalo en la carpeta de trabajo, dale permiso de ejecución (`chmod +x`) y, en Mac, quítale la cuarentena (`xattr -d com.apple.quarantine <archivo>`). Confirma las opciones con `--help`.
     Solo acepta WAV a 48 kHz:
     `ffmpeg -i <vídeo> -vn -af "pan=mono|c0=cX" -ar 48000 -c:a pcm_s16le voz.wav`
     `deep-filter -D -a 30 -o limpio voz.wav` (deja el resultado en `limpio/voz.wav`)
     - `-D` es obligatorio: compensa el retardo del filtro. Sin él, la voz se desincroniza de la imagen.
     - `-a 30` limita la reducción a 30 dB y deja un fondo natural. Sin límite, los silencios quedan en silencio digital absoluto y suena artificial.
     - Si aun así queda ruido, añade `--pf` (más fuerte).
   - **Si no se puede instalar**, usa solo ffmpeg para el ruido: `afftdn=nr=12:nf=-50`. Avísame de que el resultado será peor.
   - **Eco y acabado**, con ffmpeg, después del ruido:
     `highpass=f=80,equalizer=f=300:t=q:w=1:g=-2,equalizer=f=4500:t=q:w=1:g=2,agate=threshold=0.01:ratio=2:range=0.25:attack=5:release=150`
     El corte de graves quita retumbe, la ecualización quita el sonido «a caja» y da claridad, y la puerta suave baja la cola de eco entre palabras. El eco no se puede eliminar del todo con herramientas gratuitas: se atenúa.
   - No te pases: si la voz suena metálica, entrecortada o robótica, baja la limpieza (baja `-a` a 20, quita `--pf`, o reduce `range` de la puerta). Una voz natural con algo de sala es mejor que una voz limpia con artefactos.
   - Mide el ruido de fondo antes y después en un tramo sin voz (`astats`, nivel RMS) y dime cuántos dB ha bajado.
   - Guarda dos audios cortos de la misma frase, `voz-antes.mp3` y `voz-despues.mp3`, para que yo los compare de oído.
   - Usa esta voz limpia para el montaje. Para medir silencios y decidir los cortes, usa la voz sin limpiar.

4. Transcribe palabra por palabra con el alineado fino, sobre el canal elegido a 16 kHz mono:
   `whisper-cli -m <modelo> -l es -ml 1 -sow --dtw small -ojf`
   - Sin `--dtw`, los tiempos fallan hasta 3 s cerca de las pausas.
   - Mide los silencios con `ffmpeg -af silencedetect=noise=-45dB:d=0.25` antes de cortar.
   - Whisper suele saltarse las tomas repetidas. Donde los tiempos den un salto raro o haya un silencio largo, vuelve a transcribir ese tramo por separado para ver qué se dice de verdad.
   - Whisper a veces inventa palabras en los silencios («Suscríbete», «Gracias»). Si una palabra cae en un tramo que silencedetect marca como silencio, no existe.
   - Corrige a mano los nombres propios y las palabras mal escritas (tildes incluidas).

5. Decide los cortes:
   - de cada frase, la última toma completa. Si una frase se repite y parece hecho a propósito para dar énfasis, déjala y dilo al entregar;
   - fuera los arranques fallidos, las frases repetidas y las muletillas;
   - fuera el silencio del principio y el del final;
   - **pausas: hay que distinguir la pausa voluntaria (se calla para dar peso a la idea) de la técnica (espera: busca el texto, mira el ordenador, se recoloca).** La voluntaria se deja; la técnica se corta a 0,3 s. **En la duda, se corta**: es preferible quitar una pausa reflexiva a dejar una espera, que se nota mucho más. Se decide por el **lenguaje no verbal**, no por la duración ni por la puntuación:
     - mide en todo el bruto, a unos 12 fotogramas por segundo, la malla facial de MediaPipe (`FaceLandmarker` con `output_face_blendshapes` y `output_facial_transformation_matrixes`; modelo `face_landmarker.task`, 3,7 MB, que hay que descargar de Google: descárgalo sin preguntar). Guarda por fotograma: mirada hacia abajo (`eyeLookDown`), hacia los lados, parpadeo, boca (`jawOpen`) y giro y cabeceo de la cabeza en grados (de la matriz de transformación);
     - **menos de 0,5 s**: es ritmo del habla; se queda;
     - **de 0,5 a 0,8 s**: se queda, salvo que baje la mirada 0,5 s seguidos o más (mira el teclado o el guion; un parpadeo dura menos de 0,3 s y no cuenta) o que la cara se pierda (se gira o se agacha);
     - **de 0,8 a 1,2 s**: solo se queda si la cabeza y la mirada siguen como estaban al hablar. Es técnica si: baja la mirada; la postura cambia más de unos 8° entre el medio segundo de antes y el de después (se ha ido a otra cosa y vuelve); la cabeza se aleja más de unos 9° de donde estaba al hablar; o se queda inmóvil (menos de 2° de variación durante 0,6 s) con la boca cerrada, que es la postura de quien espera;
     - **más de 1,2 s**: se corta siempre a 0,3 s, salvo que el usuario la marque como voluntaria;
     - **mide la pausa de sílaba a sílaba, no con lo que marca silencedetect**: desde el final de la última sílaba hasta el inicio de la siguiente (voz limpia, energía cada 10 ms, nivel de sílaba). Una respiración o un roce acortan la pausa que ve silencedetect, y una espera de 1,7 s se cuela como «natural» de 1,1 s. Si de sílaba a sílaba pasan más de 1,3 s, es técnica y se corta a 0,3 s;
     - compara siempre con la propia persona justo antes de la pausa, no con un valor fijo: hay quien habla mirando a un lado o hacia abajo, y lo que delata la espera es el cambio;
     - la mirada sola no basta (al hablar también se mueve mucho); las señales más fiables son el cambio de postura de la cabeza y la mirada baja sostenida;
     - apunta en `cortes.md` el motivo de cada pausa cortada («cambia de postura 14°», «baja la mirada 1,0 s») para que el usuario pueda devolver alguna a mano;
     - **antes de un corte** (lo que venía detrás era una toma repetida o un arranque fallido): 0,3 s. Esa pausa casi nunca es reflexiva: se ha parado porque va a repetir (mira el guion, el teclado, el teleprompter);
     - junto a una muletilla de duda («eh», «mmm»): 0,4 s;
     - **a mitad de frase** (la palabra de antes no lleva punto, coma ni signo) y de más de 1 s: es una espera (está buscando el texto: «El… [2 s] truco es este»); se deja en 0,4 s;
     - **un ruido suelto que no es palabra** (una respiración, un roce, un golpe) no parte una pausa en dos, **dure lo que dure**: si lo que suena entre dos silencios no llega a nivel de sílaba (unos 12 dB por debajo del nivel típico de la voz), es una sola pausa y se mide entera. Si no, una espera de 4 s con un golpe en medio se cuela como dos pausas «naturales» de 2 s. Pero una palabra corta entre dos silencios («vale», «mira», «y», «no») no es ruido aunque dure 0,2 s: si llega a nivel de sílaba, las pausas van separadas, o al recortarlas te comes la palabra;
     - **un ruido fuerte tampoco es palabra** (un golpe en la mesa, una tos, una tecla): llega a nivel de sílaba y, si lo das por palabra, queda como un tramo de 1 s sin decir nada entre dos cortes. Por eso el nivel solo no basta. Si entre dos silencios suena algo fuerte y la transcripción no tiene ninguna palabra ahí, transcribe ese trozo aislado (con 0,25 s de margen): si no sale nada, o sale lo que Whisper inventa en los silencios («Gracias», «Suscríbete», «Subtítulos…»), es ruido y las dos pausas son una sola; si sale una palabra de verdad, se queda;
     - **al final del vídeo, 1 s de silencio** después de la última palabra: suele ser reflexivo;
     - el silencio solo va detrás de lo dicho, nunca delante (ver el inicio de cada tramo, más abajo). **Esto vale también cuando recortas una pausa larga dentro de una toma buena**: si una pausa de 4 s se queda en 0,3 s, esos 0,3 s enteros van antes del corte y después del corte entra la primera sílaba ya. No repartas la pausa a medias: el corte empezaría con silencio.
   - **revisa con imagen las pausas que se quedan**, como lo haría una persona: los números (duración, puntuación, volumen) no distinguen una pausa reflexiva de una espera. Por cada pausa de 0,45 s o más que se deje, saca tres fotogramas (inicio, mitad y final) y júntalos en una hoja con la frase de antes y la de después. Míralos y decide:
     - **espera**: mira el teclado, el móvil o la pantalla, la mano va al ordenador, se ríe, se recoloca, busca el texto. Se recorta a 0,3 s (si es larga, quita el tramo entero y deja 0,3 s);
     - **reflexiva**: se queda en la idea, aunque mire abajo o a un lado. Se deja.
     - Si dudas, amplía la cara en varios fotogramas de esa pausa. No decidas por la mirada sola: hay quien no mira nunca a cámara.
     - Pon todas las pausas en `cortes.md` en una tabla (duración en el bruto, lo que se deja, tipo y motivo, frase de antes y de después) para que se puedan cambiar antes de montar;
   - en salas con eco o ruido, la cola de cada palabra tapa parte de la pausa y la voz sin limpiar la mide más corta de lo que es (o no la detecta). Si `silencedetect` a −45 dB apenas encuentra silencios, sube el umbral hasta unos 10-12 dB por encima del ruido de fondo y, además, contrasta con la voz limpia: una pausa que en la voz limpia pasa de 0,4 s también se recorta, aunque en la voz sin limpiar parezca más corta. Si en medio de una pausa hay un golpe o un ruido que no es voz, cuenta como una sola pausa;
   - no te fíes solo de los tiempos de Whisper para saber dónde empieza una palabra junto a una pausa: comprueba con el volumen que lo que suena ahí es voz y no un golpe o una respiración;
   - **inicio de cada tramo después de un corte: en la primera sílaba, sin silencio delante.** No uses el final del silencio que marca silencedetect: justo antes de hablar suele haber una respiración, un chasquido de labios o un golpe de teclado, y silencedetect los toma como voz, así que el tramo empezaría hasta 0,8 s antes de la primera palabra. Busca en la voz limpia (energía cada 10 ms) el primer sonido que llegue a nivel de sílaba (unos 12 dB por debajo del nivel típico de la voz) en sus primeros 150 ms; los sonidos que no llegan son respiraciones o ruido y se saltan. Desde ahí, retrocede mientras siga sonando por encima de unos −55 dB (hasta 0,2 s) para no comerte el arranque de una consonante suave («l», «s», «f»), y empieza 0,02 s antes;
   - el final de cada tramo, donde empieza el silencio; la pausa que se deja detrás va según las reglas de arriba. Nunca cortes a mitad de palabra. **Cuando lo que sigue se quita** (toma repetida, ruido, espera), el tramo acaba 0,3 s después de su última sílaba, no donde tú hayas puesto el límite del bloque: si entre la última palabra y ese límite hay respiraciones o ruidos, se quedarían 2 s de silencio antes del corte.
   Apunta cada corte con sus segundos y su motivo en `cortes.md`. Si no hay muletillas, dilo.

6. Antes de montar, repasa tú la lista de cortes (qué se quita, cuánto dura el resultado) y un fotograma de muestra con un subtítulo puesto, corrige lo que veas y monta. No pidas el visto bueno.

7. Monta con ffmpeg a 1080×1920 y 30 fps:
   - pon `fps=30` antes de cortar y ajusta cada corte a un fotograma exacto (múltiplos de 1/30 s), con los mismos tiempos para vídeo y audio; si no, se desincronizan;
   - corta cada tramo por separado (`trim` / `atrim`) y únelos con `concat`; añade un fundido de audio de 8 ms en cada corte para que no haga clic;
   - respeta el giro que trae el vídeo del móvil;
   - si el bruto va a 50 fps, monta a 25 fps (la mitad exacta) en vez de a 30, y ajusta los cortes a múltiplos de 1/25 s: pasar de 50 a 30 da tirones;
   - si el vídeo es horizontal, recórtalo a 9:16 con **seguimiento de cara** y dilo al entregar. La ventana vertical ocupa toda la altura del bruto (en 4K, 1216×2160, que se reduce a 1080×1920) y solo se mueve en horizontal. No hagas zoom: si el bruto mide menos de 1920 px de alto, sigue igualmente ampliando lo justo y dilo al entregar, porque se pierde algo de nitidez.
     - **Detecta la cara** en todo el bruto con YuNet (`cv2.FaceDetectorYN`, umbral 0,5), sobre el vídeo reducido a 960×540 y 25 fps (`ffmpeg … -vf fps=25,scale=960:540 -pix_fmt rgb24 -f rawvideo -`). Apunta el centro horizontal de la cara en cada fotograma. Si hay varias caras, quédate con la más cercana a la del fotograma anterior. Si en algún fotograma no hay cara, interpola entre los vecinos y dime cuántos han sido.
     - **Trayectoria de cámara**, en este orden: mediana de 5 fotogramas (quita saltos sueltos del detector); zona muerta de 70 px del bruto 4K (la cámara no se mueve mientras la cara no se aleje más que eso de su centro, así no reacciona a gestos pequeños); suavizado gaussiano de 0,45 s (arranque y frenada suaves); y límite para que la ventana no se salga del bruto. Calcula la trayectoria **después de decidir los cortes y solo con los fotogramas que se quedan**, puestos uno detrás de otro como en el montaje: si la suavizas sobre el bruto entero, la cámara se adelanta hacia posiciones de tomas que se han quitado. La cámara sigue de forma continua a través de un corte, salvo que la cara salte más de 120 px del bruto de un lado al otro del corte: ahí empieza una trayectoria nueva, para que no haga un barrido justo después del corte.
     - **Recorte**: escribe la posición de cada fotograma en un archivo de órdenes (`<tiempo> crop x <posición>;`, una línea por fotograma) y aplícalo con `sendcmd=f=<archivo>,format=yuv444p10le,crop=<ancho>:<alto>:<x inicial>:0:exact=1,scale=1080:1920:flags=lanczos,format=yuv420p`. El paso a 4:4:4 antes de recortar es obligatorio: sin él el recorte avanza de dos en dos píxeles y los movimientos lentos tiemblan. El seguimiento va antes de cortar y antes de los subtítulos, que no se mueven.
     - Dime cuánto recorre la cámara (píxeles del bruto) y cuánto llega a separarse la cara del centro como máximo.
     - Si la cara casi no se mueve (menos de unos 150 px del bruto en todo el vídeo), no hace falta seguimiento: usa un recorte fijo centrado en la cara, con más aire delante de la cara que detrás de la cabeza.
     - Antes de montar, mira tú fotogramas ya recortados de varios momentos (no solo uno), y en la revisión final comprueba en la hoja de un fotograma por segundo que la cara queda cerca del centro y no toca el borde en ningún momento;
   - quita los datos del archivo con `-map_metadata -1` (si no, el vídeo publicado lleva el GPS);
   - si es HDR de iPhone (HLG o Dolby Vision), pásalo a SDR: `zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p`.
   No cambies el color ni el tamaño del encuadre.

8. Subtítulos, una palabra a la vez:
   - la letra va siempre al mismo tamaño, en todo el vídeo y de un vídeo a otro: si algo no cabe, se ponen menos palabras, nunca se encoge la letra. Tres palabras como mucho a la vez;
   - el vídeo termina en seco: sin fundido de salida de la voz ni de la música;
   - cada palabra aparece cuando se dice y se queda hasta que empieza la siguiente (1,2 s como mucho);
   - una palabra cortísima pegada a la siguiente («a», «y», «de») puede salir junto a ella. Y cualquier palabra que fuera a verse menos de 0,12 s (3 fotogramas) sale junto a la siguiente, porque sola no se llega a leer;
   - las correcciones de subtítulos hechas a mano o por el control (palabras retranscritas) tienen que aplicarse sea cual sea la transcripción de la que partes; comprueba en el vídeo montado que han entrado;
   - en mayúsculas, sin comas ni puntos; se mantienen los signos de pregunta y exclamación;
   - **precios**: cuando se dice una cifra seguida de «euros», se escribe la cifra con el símbolo pegado, sin espacio: «199€», nunca «199 EUROS».;
   - **cifras siempre en número, nunca en palabra**: «100», «1.000», «10.000», no «cien», «mil». Whisper a veces las escribe en palabra; pásalas a número, también las compuestas («dos mil quinientos» → «2.500», «treinta y cinco» → «35», «un millón» → «1.000.000»), y una cifra de varias palabras sale como un solo subtítulo. Punto de millar a partir de 1.000; los años van sin punto («2027»). Se quedan en palabra «un», «una» cuando son artículo y las expresiones que no son cantidades («le da mil vueltas», «desde cero», «un cero patatero»);
   - una palabra que en el bruto empieza dentro de una pausa que se recorta no se pierde: sale al principio del tramo siguiente. Pero una palabra de una toma que se ha quitado no puede aparecer: si Whisper la sitúa cerca del corte, bórrala. Lo mismo con la primera palabra del vídeo: Whisper suele situarla unas décimas antes de donde empieza el primer tramo, y no puede quedarse sin subtítulo;
   - color blanco, sin palabras destacadas en ningún color;
   - sombreado negro suave (desplazado unos 6 px hacia abajo y difuminado unos 18 px), sin contorno;
   - **tamaño fijo: 72 px** sobre 1080×1920, igual para todas las palabras. Solo si una palabra no cabe en 1000 px de ancho, redúcela lo justo para que quepa;
   - posición: centrada en horizontal y un poco por debajo de la mitad de la pantalla (centro del texto hacia el 65 % del alto, y ≈ 1250). Esta posición no cambia aunque tape la boca o la barbilla;
   - **tipografía:** si el usuario adjunta una, usa esa. Si no adjunta ninguna, usa Arial Bold (si el sistema no la tiene, Liberation Sans Bold o DejaVu Sans Bold);
   - dibuja cada palabra con Pillow como PNG transparente y ponla encima con `overlay=enable='between(t,inicio,fin)'`. No uses una lista de imágenes con duraciones (`concat`): los textos salen retrasados.

8b. **Música de fondo, siempre**, salvo que el encargo traiga `musica: false` (el alumno desmarcó «Añadir música de fondo» al pedir ese vídeo; `estilo.musica_auto` llega entonces en falso). No lo preguntes. Se elige igual que en los reels sin cara (apartado 5 de la skill `reels-faceless`): su canción propia (`musica_propia`) si la tiene, si no la pista de la librería que eligió (`musica_pista`), si no una del estilo marcado (`musica_estilo`). Los programas están en la carpeta de scripts de `reels-faceless`, junto a `montar.py`: baja la canción con `musica.py` y ponla en el vídeo ya montado con `python3 <scripts>/musica_fondo.py <vídeo montado> musica.mp3 <vídeo final>`. Va muy por debajo de la voz, se repite si el vídeo es más largo y termina en seco. El control de calidad se hace sobre el vídeo final, ya con música.

9. **Control de calidad obligatorio antes de entregar.** No entregues ningún vídeo que no lo haya pasado entero. Si algo falla, corrige, vuelve a montar y vuelve a pasar el control completo. Hazlo con un script que se ejecute siempre al final del montaje y que escriba un informe `qc.md` por vídeo con cada fallo y su segundo. No te fíes de la transcripción con la que has decidido los cortes: Whisper junta las frases repetidas en una sola y sitúa palabras en tomas que has quitado, así que esa misma transcripción no puede detectar sus propios errores. El control comprueba sobre el vídeo ya montado:
   - **repeticiones**: transcribe de nuevo el audio final en trozos cortos (unos 8 s, sin texto previo) y busca grupos de 3-4 palabras que se repitan en menos de 15 s. Si Whisper oye una frase una sola vez donde se dijo dos, en el audio final se nota en lo siguiente;
   - **voz sin subtítulo**: marca cada trozo del audio final con voz a nivel de sílaba que no tenga un subtítulo encima, incluidas las primeras palabras. Suele ser una toma repetida que se ha quedado y que Whisper no transcribió, o palabras que Whisper situó en una toma quitada. Escucha qué es: si es una repetición, quítala; si es buena, transcribe ese trozo y pon sus subtítulos;
   - **subtítulo sin voz**: un subtítulo sin voz debajo es una palabra inventada o desplazada;
   - **tramo sin palabra**: cada trozo que queda entre dos cortes tiene que llevar al menos un subtítulo. Si no lleva ninguno, es un ruido que se ha tomado por voz (o una palabra sin transcribir): míralo y quítalo o subtitúlalo;
   - **subtítulos apilados**: dos subtítulos que empiezan con menos de 0,1 s de diferencia. El primero no se ve; suele ser una frase que Whisper ha repetido con duración cero o palabras con el tiempo comprimido;
   - **voz quitada que no era una toma repetida**: transcribe cada trozo con voz que hayas quitado del bruto y compáralo con lo que se queda justo después. Si no se repite después, probablemente has cortado una palabra buena (un «sí», un «vale» que tomaste por ruido);
   - **empalmes**: en cada corte, la primera sílaba suena en menos de 0,15 s, y antes del corte quedan como mucho 1,5 s de silencio;
   - **silencios**: ninguno de más de 1,5 s (salvo una pausa que el usuario haya marcado como voluntaria);
   - **sonoridad**: −14 LUFS;
   Además:
   - transcribe el vídeo terminado y busca palabras o frases repetidas;
   - mide las pausas con silencedetect sobre la voz sin limpiar ni nivelar, ya cortada (con la voz limpia o nivelada, el ruido de fondo cambia y la medida no vale). Si la sala tiene eco, mide también la voz limpia ya cortada, sin nivelar, a −45 dB: sirve para descubrir pausas que el eco tapa;
   - corrige y repite hasta que no quede ninguna repetición, ninguna espera vista en imagen (mirar el teclado, buscar el texto) y ningún silencio de más de 1,5 s;
   - **en el audio final ya montado**, mide en cada corte cuánto tarda en sonar la primera sílaba: tiene que ser menos de 0,1 s. Si hay más, mira qué suena ahí (casi siempre una respiración) y vuelve a ajustar el inicio del tramo;
   - compara la lista de subtítulos con las palabras que se oyen: ni falta ninguna ni sale ninguna de una toma quitada;
   - saca fotogramas en varios instantes concretos y comprueba que la palabra en pantalla es la que se dice en ese momento;
   - saca una hoja con un fotograma por segundo y comprueba posición, tamaño y que no hay nada más en pantalla;
   - mide el audio final por separado en izquierda y derecha: tienen que dar lo mismo.

10. Entrega. **Dónde se guarda el vídeo final.** En la carpeta de resultados del alumno, `estilo.salida_carpeta`: por defecto `Escritorio/Valkiria` (en Mac `~/Desktop/Valkiria`; en Windows `%USERPROFILE%\Desktop\Valkiria`, o la carpeta Escritorio de OneDrive si es la que usa). Si trae una ruta completa, esa; si trae solo un nombre, búscala en su carpeta de usuario y, si no existe, créala en el Escritorio. Créala si falta, sin preguntar. El MP4 final va ahí con un nombre claro (el del guion o el del bruto con `-editado`); lo demás (voz, planos, hojas) se queda en la carpeta de trabajo. **Nunca pises un vídeo que ya exista**: si el nombre está cogido, añade `-2`, `-3`… Nunca dejes el vídeo final en una carpeta temporal o de trabajo de la app.
   Además:
   - un MP4 H.264 (CRF 20-23, `-movflags +faststart`) con el audio a −14 LUFS (±0,3) y el pico real por debajo de −1,5 dB;
   - para nivelar, después de la limpieza: `acompressor=threshold=0.0316:ratio=2:attack=5:release=100:knee=4,volume=<ganancia>dB,alimiter=limit=0.70:attack=3:release=50:level=disabled`. Mide con `ebur128=peak=true` sobre el MP4 ya codificado y ajusta la ganancia;
   - guarda también `<nombre>-limpio.mp4`: el mismo montaje sin subtítulos;
   - **stories de Instagram**: cada archivo tiene que durar menos de 60 s (Instagram no las divide sola). Si el montaje dura más, pártelo en archivos consecutivos (`_1de2`, `_2de2`…) de duración parecida, cortando en mitad de un silencio entre frases que cierre una idea, nunca a mitad de frase; la música sigue sin salto de una parte a otra. Haz lo mismo con la versión sin subtítulos;
   - junto al vídeo, un resumen de lo que has cortado y por qué, qué canal has usado y cuánto ha bajado el ruido;
   - el informe del control de calidad de cada vídeo: qué ha comprobado y qué avisos has revisado a mano;
   - dime lo que no has podido comprobar. El audio no lo oyes: di siempre que conviene escuchar la voz limpia antes de publicar.
