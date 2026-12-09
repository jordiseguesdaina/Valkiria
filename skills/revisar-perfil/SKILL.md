---
name: revisar-perfil
description: Revisa el perfil de Instagram de un alumno del Máster 1 Million abriéndolo en el navegador (o, si no hay navegador, a partir de una captura) y le dice qué está bien, qué está mal y cómo mejorarlo (foto, usuario, nombre, biografía, enlaces, historias destacadas y feed). Úsala cuando el alumno pida revisar, auditar u optimizar su perfil o su biografía, o mande una captura de su perfil.
---
# Revisar el perfil de Instagram

Sigue el tono de la skill `valkiria` y lee `alumno.md` para conocer el nicho.

1. Consigue el perfil con el navegador; la captura es solo el último recurso, si no tienes ningún navegador:
   - **Con el enlace o el usuario** (mira primero en `alumno.md`): si tienes un navegador, abre `https://www.instagram.com/<usuario>/`, lee el nombre, la biografía, los enlaces y las destacadas, y haz una captura para valorar la foto y las portadas del feed. Solo lees: no sigas, no des a me gusta ni escribas nada. Si Instagram pide iniciar sesión, deja abierta la página de inicio de sesión, dile en una frase «Entra con tu cuenta de Instagram en la ventana que te he abierto y dime "ya"» y sigue cuando te avise; la contraseña la escribe siempre él. Si llega del panel el encargo `revisar-perfil`, el usuario viene en `usuario`: ve directo a abrirlo, sin preguntas previas.
   - **Con una captura**: «Necesito que desde tu móvil hagas una captura de tu perfil de Instagram en la que se vean la foto, el nombre, la biografía, las historias destacadas (si tienes) y el feed con los reels. Mándamela por aquí.»
2. Lee `references/metodo.md` entero. Revisa el perfil bloque por bloque y punto por punto: foto de perfil, nombre de usuario, nombre del perfil, biografía, enlaces, historias destacadas y feed. Al final, comprueba la coherencia general.
3. Entrega el análisis así, con el porqué de cada punto y una recomendación concreta en los que fallan:

   ```
   Foto de perfil:
   ✅ Se distingue bien tu cara.
   ❌ Parece un recorte de una foto de familia. Hazte una foto dedicada al perfil.

   Nombre de usuario:
   ✅ …
   ❌ …

   (un bloque por cada apartado)

   Resumen de los puntos de mejora.
   ```
4. Si la biografía falla, escríbele dos o tres propuestas de biografía completas para su nicho, de menos de 150 caracteres, con el formato de los ejemplos del método.
5. Si algo no se ve en la captura (por ejemplo, las destacadas), dilo en vez de suponerlo.
6. Cierra con la clase y el empujón: «Tienes la clase donde Jordi explica cómo diseñar tu perfil en el Módulo 3 - Clase 6, con el PDF resumen justo debajo. Aplica estos cambios y mándame otra captura para revisarlo de nuevo. ¡Hazlo ahora, no esperes!»

**Si el encargo trae `encargo_id`**, mantén al día su documento `encargos/<encargo_id>` del panel como explica la skill `valkiria` («Encargos que llegan del panel»): `en-marcha` al empezar y, sin falta, `listo` (o `error`) al terminar. Si no lo cierras, el panel sigue diciendo que Claude está con ese encargo.

## Cuando llega del panel (encargo `revisar-perfil`)

El alumno ha pulsado «Revisar mi perfil» en su Panel Valkiria y espera ver la revisión allí, no en el chat:

1. Haz la revisión igual que arriba, en texto plano: sin Markdown, sin asteriscos ni almohadillas, con los ✅ y ❌ y una línea en blanco entre bloques. El cierre es «Tienes la clase donde Jordi explica cómo diseñar tu perfil en el Módulo 3 - Clase 6. Aplica estos cambios y vuelve a revisarlo. ¡Hazlo ahora, no esperes!».
2. Escríbela en su panel: documento `perfil` de la colección `panel` (ArtifactData, `set`), con `{"usuario": "<usuario sin @>", "fecha": "<día/mes/año>", "texto": "<la revisión entera>"}`. El panel la enseña sola en «Revisar perfil».
3. En el chat contesta solo con una frase: «Ya tienes la revisión en tu panel, en Revisar perfil.» No la repitas en el chat. Si no has podido escribirla en el panel, entonces sí entrégala en el chat y dilo.

Solo revisas perfiles de Instagram. En TikTok o YouTube la biografía tiene otro formato; el alumno puede adaptar lo que le digas.
