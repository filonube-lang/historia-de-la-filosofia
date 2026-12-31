# Historia de la filosofía · PAU de la Comunitat Valenciana

## Punto de partida

- Repositorio de referencia [filonube-lang/historia-de-la-filosofia](https://github.com/filonube-lang/historia-de-la-filosofia), rama `main`. [Web pública](https://filonube-lang.github.io/historia-de-la-filosofia/).
- Es una web estática en castellano para preparar la PAU de Historia de la Filosofía de 2.º de Bachillerato. Responde en español y explica los cambios con ejemplos o enlaces directos.
- Antes de editar, comprueba el estado actual de GitHub y las modificaciones locales. El propietario también edita en GitHub. Si hay cambios simultáneos, consérvalos. No publiques una copia antigua ni fuerces la rama.
- Estas pautas recogen las decisiones de diseño y edición actuales. Atiende las nuevas preferencias del usuario cuando cambien.

## Segundo cerebro y búsqueda en internet

- Al investigar, crear, revisar o ampliar contenido filosófico, consulta tanto la biblioteca privada como internet, incluso si encuentras una respuesta suficiente en la primera fuente. Para cambios exclusivamente técnicos o de presentación no hace falta investigar.
- Busca `09 SEGUNDO CEREBRO` en la raíz de OneDrive de trabajo (`%OneDriveCommercial%` o la carpeta `OneDrive - *` del perfil de Windows). Lee `INSTRUCCIONES.md` y `CATALOGO.md`, revisa las notas de `Investigaciones/` y consulta los pasajes pertinentes de `Fuentes/`. Localízalos por autor y asunto, pues la numeración de los libros y la web puede diferir.
- Busca en internet textos originales en ediciones fiables y estudios académicos. Prioriza recursos como Stanford Encyclopedia of Philosophy e Internet Encyclopedia of Philosophy. Para la PAU verifica el curso y la convocatoria en fuentes oficiales valencianas. Para cuestiones de actualidad comprueba las fechas de los hechos y de publicación.
- Contrasta lo encontrado con el material del proyecto. Distingue las palabras del autor, las interpretaciones y las conclusiones propias. Explica las discrepancias y documenta las referencias en la propuesta al profesor (edición y página o sección, enlaces y fecha de consulta). Si alguna fuente resulta inaccesible, indícalo y continúa con las disponibles.
- Mantén la biblioteca fuera de GitHub. No envíes documentos, notas ni datos privados a servicios externos. Formula las búsquedas con términos públicos y evita incluir rutas personales en los materiales publicados.

## Qué archivo editar

Lee `contenido/LEEME.md` para conocer los formatos. Usa UTF-8 y conserva tildes, párrafos, citas, cursivas y numeración. Cuando la tarea sea de presentación, conserva el texto y su orden.

- La portada se edita en `plantillas/index.html`. La navegación común se genera en `scripts/construir.py`. Los estilos compartidos de las apps están en `plantillas/base.css` y el icono de las páginas generadas en `plantillas/favicon.html`. El generador los integra en el HTML mediante `{{ESTILOS_BASE}}` y `{{FAVICON}}`. La portada conserva su propio diseño.
- `plantillas/banco.html` se comparte entre Apuntes y Redacción. Comprueba ambas páginas al modificarla. Los textos están en `contenido/apuntes/`, `contenido/redacciones/` y `contenido/actualidad/`. Admite varias redacciones del mismo tema.
- Comentario y Vocabulario tienen plantillas propias y sus datos en `contenido/comentarios/` y `contenido/vocabulario/`. Conserva los identificadores, enlaces directos y progreso local de los estudiantes.
- Edita directamente las cuatro guías de `apps/` llamadas `instrucciones-pau.html`, `ayuda-comentario.html`, `ayuda-vocabulario.html` y `ayuda-redaccion.html`. El resto de las páginas de estudio y la portada se generan desde las fuentes.
- Los exámenes de la PAU de años anteriores están en `contenido/examenes/` (PDF) y se listan en `contenido/examenes.md`. La página `apps/examenes.html` se genera desde `plantillas/examenes.html` y la portada la enlaza. Comprueba que el archivo existe y que no contiene datos personales antes de publicarlo.
- Los cuestionarios de autoevaluación de los apuntes están en `contenido/tests/`. La carpeta `tests/` de la raíz contiene otros cuestionarios.

## Diseño y navegación

- Conserva la cabecera verde oscuro, el fondo marfil y la tipografía de lectura de Comentario de texto. Usa Georgia a 1 rem con interlineado 1,72 en los párrafos y Segoe UI en la interfaz. Aprovecha el ancho disponible con márgenes reducidos y adapta el diseño al móvil.
- La barra verde es igual en todas las páginas interiores: alto, tamaño del título y del antetítulo (`.topic`) y enlaces a 14 px, con la sección actual en dorado. Se define en `plantillas/base.css`, no en cada plantilla; las cuatro guías editadas a mano llevan su copia. Las portadas de 2.º y 1.º comparten medidas y colores entre sí.
- Apuntes, las unidades de 1.º y el manual son teoría y comparten el lateral (selector, índice, descarga, enlaces relacionados y buscador) y la tipografía del texto. Las unidades y el manual usan `plantillas/unidad.css`; Apuntes tiene sus estilos en `plantillas/banco.html`, que hay que cambiar a la vez. La portadilla (`plantillas/portadilla.css`) va solo encima del texto: con retrato en los capítulos y, en las unidades de 1.º, con el dibujo y los colores de su tarjeta de `plantillas/problemas.html`. En el lateral, el índice destaca más que los enlaces relacionados. El lateral no debe mostrar barra de desplazamiento. El índice marca el apartado que se está leyendo y las listas de más de tres enlaces van seguidas, separadas por puntos; ambas cosas dependen de `plantillas/lateral.js`. La página principal del manual conserva su diseño, con títulos más grandes (`plantillas/indice-manual.css`).
- Comentario, Vocabulario y Redacción son actividades y conservan su propio estilo. No los unifiques con la teoría.
- Mantén la portada compacta, sin ilustración de templo. Conserva las cuatro tarjetas pastel y, debajo, dos enlaces discretos en este orden, «Instrucciones del examen PAU» y «Simulador de examen PAU».
- Mantén el orden Apuntes, Comentario, Vocabulario, Redacción y ← Inicio. Las actividades incluyen un enlace a su guía. Usa enlaces de texto discretos para acciones auxiliares como elegir al azar o borrar el progreso. Conserva la confirmación de borrado. Comentario y Vocabulario tienen filtro de pendientes y contador global. Un concepto cuenta como estudiado cuando se han marcado todas sus variantes. Conserva las claves de almacenamiento y el borrado independiente de cada actividad.
- El modo pizarra (`plantillas/pizarra.*`, `boton-pizarra.html` y `ruta-pizarra.html`) está en Apuntes, las unidades de 1.º y el manual. Sus controles son iconos con nombre accesible: tamaño, letra para dislexia (Verdana), rotulador fluorescente para subrayar y salir. El subrayado se pinta sin modificar el texto, se borra al pulsarlo y se guarda en el navegador, por página y por tema (claves `subrayado:`). No lleva icono para borrarlo todo. No lleva lectura en voz alta, porque ya la ofrecen los navegadores.
- Las guías tienen índice superior, desplegables verdes independientes y criterios de corrección destacados en verde pastel claro. Al imprimir se despliegan todos los apartados. Conserva el regreso al ejercicio de origen.

## Apuntes y recursos de los 12 temas

- Mantén la lectura continua. El selector usa los nombres breves de `contenido/temas.md` y la cabecera de los apuntes muestra el título completo de `contenido/titulos-apuntes.md`.
- Usa el tema 6 como referencia. Agrupa el texto en unos cuatro a seis bloques `##` por tema. El índice lateral enlaza solo esos títulos. Los subtítulos `###` quedan visibles y se pueden buscar dentro del texto. No inventes una conclusión si no existe.
- Respeta el orden y el estilo uniforme de los enlaces laterales. Descargar tema en Word → Apuntes del libro → Ampliación → Materiales multimedia → Esquemas → Test de autoevaluación. Debajo va el índice del tema. El bloque plegable «Ampliación», con los capítulos relacionados del manual, va bajo los recursos en Apuntes y en las unidades de 1.º.
- Los destinos del libro y de ampliación se configuran por número de tema en `contenido/enlaces.md` con las etiquetas «Apuntes del libro» y «Ampliación» seguidas de una barra vertical y la URL HTTPS. Si falta una URL, el enlace no se muestra.
- Materiales multimedia y Esquemas comparten `plantillas/videos.html`. Los nombres de tema son los mismos breves de `contenido/temas.md` en todas las apps; el texto de los encabezados de `contenido/videos.md` es solo orientativo. El enlace de vuelta conserva el tema. Los vídeos de YouTube se reproducen dentro de la web. Añade una línea por vídeo con `Título | URL HTTPS | Descripción opcional`. Verifica el acceso sin iniciar sesión antes de dar por público un recurso externo.
- Guarda las imágenes originales en `contenido/esquemas/tema-NN/`, con dos dígitos. Se admiten PNG, JPG, JPEG y WebP, y también PDF, que se incrusta en la página con un enlace para abrirlo aparte. Las presentaciones HTML autónomas se integran en la misma página con pantalla completa y enlace independiente. Publica únicamente HTML propio revisado y sin el editor de texto. Usa nombres descriptivos. Se muestran en orden alfabético y se pueden abrir a tamaño completo. Incluye la carpeta de esquemas al preparar una copia descargable.
- Las presentaciones editables se guardan en `contenido/presentaciones/tema-NN/*.md`. La plantilla común es `plantillas/presentacion.html`. La compilación genera HTML autónomo en `apps/presentaciones/tema-NN/`. Conserva los enlaces anteriores, incluidos los fragmentos. El editor personal queda fuera del sitio. El HTML del alumnado se puede reabrir en el editor para generar otra copia.
- El sitio debe seguir siendo portátil. Usa rutas relativas, HTML estático y un generador local con la biblioteca estándar de Python. Comprueba el funcionamiento sin GitHub y documenta las dependencias externas.
- El test se abre dentro de la página de apuntes. Usa nombres `tema-NN.json` con dos cifras. Conserva por tema la última nota, la mejor, la fecha y el número de intentos finalizados. Basa las preguntas y explicaciones en los apuntes del tema. Mantén las rutas como `apps/apuntes.html#tema-2`, `#test-2`, `apps/videos.html#tema-2` y `apps/esquemas.html#tema-2`.

## Problemas filosóficos (1.º) y manual

- La portada los enlaza con discreción, bajo las tarjetas y antes de «Línea del tiempo», con los nombres «Historia de la filosofía» (índice del manual) y «Problemas filosóficos». Las cuatro tarjetas siguen siendo las de 2.º.
- Cuando cambies el título de un capítulo del manual, actualiza también su entrada en `contenido/manual/indice.md` en la misma revisión. Conserva su URL y comprueba el título en el índice y la cabecera.
- El índice del manual tiene un buscador que recorre el texto de los capítulos y las fichas y enlaza con cada apartado. Sus datos (`apps/manual-buscador.js`) los genera `scripts/buscador.py` y se cargan solo al buscar. El diseño y el funcionamiento están en `plantillas/buscador-manual.css` y `plantillas/buscador-manual.js`.
- Ambos usan `plantillas/lectura.html`. Las unidades de 1.º están en `contenido/problemas/` y el índice del manual, en `contenido/manual/indice.md`. El test de 1.º está en `plantillas/test.js`.
- Las unidades de 1.º tienen el aspecto de los apuntes de 2.º (selector, índice plegable, recursos y buscador) y conservan los resúmenes desplegables al final de cada apartado. Los estilos están en `plantillas/unidad.css` y el buscador, en `plantillas/buscador-unidad.js`.
- Son seis unidades, organizadas por problemas. No remiten a los temas de 2.º. Bajo el índice van Descargar unidad en Word, Materiales multimedia, Esquemas y Test de autoevaluación, en gris hasta que haya contenido.
- La redacción de la unidad 1 está terminada y humanizada con el visto bueno del profesor. No la reescribas sin que lo pida. Las negritas señalan conceptos clave y autores; los términos griegos van en negrita y cursiva.

## Simulador y comprobaciones

- Sigue la guía del examen aportada por el usuario en `apps/instrucciones-pau.html`. El simulador propone dos textos, cuatro conceptos y dos temas con su cuestión de actualidad. El alumno elige una opción de cada grupo. La puntuación es 4, 2 y 4. Conserva la separación entre examen y revisión, el temporizador opcional, el guardado local y la impresión.
- La plantilla es `plantillas/simulador.html`. Muestra los enlaces a modelos disponibles solo en la revisión. Mantén los avisos accesibles a los cinco minutos restantes y al agotarse el tiempo. En `contenido/simulador.txt` hay una cuestión de actualidad por tema, en orden. Si se actualizan las instrucciones, revisa la coherencia de las guías y el simulador.
- Ejecuta `python scripts/construir.py` desde la raíz tras cambiar fuentes. Revisa los archivos generados, ejecuta `git diff --check` y comprueba que una segunda compilación no produzca diferencias adicionales.
- Conserva el enlace «Saltar al contenido» y el borde que marca el foco al navegar con el teclado. Los estilos están en `plantillas/accesibilidad.css` y el generador los añade a la portada y a las páginas generadas. Las cuatro guías que se editan a mano llevan su propia copia, que hay que cambiar a la vez.
- `scripts/validaciones.py` comprueba los enlaces internos, con las mayúsculas exactas, y los apartados, temas, unidades, textos y conceptos a los que llevan. Si avisa de un error, corrige el enlace o el archivo. No desactives la comprobación. Si la modificas, pruébala con enlaces rotos a propósito en una copia temporal.
- Prueba las páginas afectadas en móvil y escritorio. Comprueba los enlaces, el cambio de tema, el regreso a los apuntes y los recursos que corresponda. Si solo se reorganizan títulos, compara los párrafos antes y después.
- Cuando se publique, comprueba la compilación y el despliegue de GitHub Pages. Verifica la URL pública afectada y distingue entre una prueba local, un cambio en el repositorio y una publicación efectiva.
