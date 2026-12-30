# Historia de la filosofía

Materiales de Historia de la Filosofía para 2.º de Bachillerato, pensados para preparar la PAU de la Comunitat Valenciana.
Incluye también una sección de Filosofía de 1.º, «Problemas filosóficos», y un manual de Historia de la Filosofía de 61 capítulos.
Web pública: <https://filonube-lang.github.io/historia-de-la-filosofia/>

## Qué hay

### Historia de la Filosofía (2.º)

- `index.html`: portada con las cuatro secciones y los enlaces a las instrucciones del examen, los exámenes anteriores, el simulador,
  el manual, los materiales de 1.º y la línea del tiempo.
- `apps/apuntes.html`: apuntes de los 12 temas, con buscador, test de autoevaluación, vídeos y esquemas de cada tema.
- `apps/comentario-texto-pau.html`: práctica de comentario de texto PAU (preguntas 1.1, 1.2 y 1.3).
- `apps/vocabulario-filosofia-pau.html`: vocabulario de filosofía por temas, autores y corrientes.
- `apps/platon.html`, `apps/kant.html` y otras diez fichas de autor: vida, pensamiento y valoración de los doce autores
  de la PAU. Se abren desde Apuntes y desde el manual. Sus textos están en `contenido/manual/`.
- `apps/redacciones.html`: redacciones modelo de cada tema y cuestiones de actualidad con su respuesta.
- `apps/simulador.html`: simulador de examen PAU con temporizador opcional.
- `apps/examenes.html`: exámenes de la PAU de años anteriores en PDF (los archivos están en `contenido/examenes/`).
- `apps/videos.html` y `apps/esquemas.html`: vídeos y esquemas de cada tema (se abren desde Apuntes).
- `apps/instrucciones-pau.html`, `apps/ayuda-comentario.html`, `apps/ayuda-vocabulario.html` y `apps/ayuda-redaccion.html`:
  guías del examen y de cómo se hace cada pregunta.
- `apps/esquemas-interactivos/`: un esquema desplegable por tema, que se abre desde Esquemas o suelto, sin conexión.
- `apps/word/`: los apuntes de cada tema, el temario completo, las fichas de autor y las unidades de 1.º en Word.
- `tests/`: cuestionarios antiguos de 1.º de Bachillerato. Los tests actuales de cada tema están integrados en Apuntes
  (por ejemplo, `apps/apuntes.html#test-2`).
- `apps/presentaciones/` contiene las presentaciones HTML de los 12 temas.
- `apps/linea-del-tiempo.html` permite recorrer los temas y comparar vidas. También se abre dentro de Esquemas.

### Problemas filosóficos (1.º)

- `apps/problemas.html`: lista de las seis unidades. Por ahora está publicada la primera, «Qué es la filosofía»
  (`apps/problemas-01.html`), con resumen, test, presentación, esquemas y descarga en Word.
- `apps/problemas-comentario.html` y `apps/problemas-vocabulario.html`: comentario y vocabulario de 1.º, con su propia guía
  y un progreso independiente del de 2.º.
- Los textos están en `contenido/problemas/`.

### Manual de Historia de la Filosofía

- `apps/manual.html`: índice por épocas, con buscador. Los 61 capítulos se editan en `contenido/manual/capitulo-NN.md` y usan una misma plantilla.
  Las doce páginas de autor conservan sus direcciones originales.
  El índice se edita en `contenido/manual/indice.md`.

## Cómo se edita

Los textos, las soluciones, el vocabulario y los apuntes se escriben en documentos de texto en `contenido/`
(lee `contenido/LEEME.md`). Al guardar un cambio en GitHub, una automatización (`.github/workflows/construir.yml`)
ejecuta `scripts/construir.py`, que reconstruye las apps, los Word y la portada a partir de `contenido/` y de las
plantillas de `plantillas/`.

- `contenido/`: lo que se edita a mano (textos, soluciones, vocabulario, apuntes, redacciones, fichas de autor, tests, vídeos, esquemas,
  exámenes, unidades de 1.º e índice del manual).
- `plantillas/`: el diseño y el código de cada app, con marcas que el generador sustituye por los datos y recursos comunes.
- `index.html`, `apps/apuntes.html`, `apps/comentario-texto-pau.html`, `apps/vocabulario-filosofia-pau.html`,
  `apps/redacciones.html`, `apps/simulador.html`, `apps/examenes.html`, `apps/videos.html`, `apps/esquemas.html`, `apps/linea-del-tiempo.html`, `apps/manual.html`,
  las fichas de autor, `apps/problemas*.html`, `apps/esquemas-interactivos/`, `apps/presentaciones/` y `apps/word/`:
  **se generan solos; no se editan a mano.** Cada app es un archivo independiente que se puede abrir con doble clic
  o repartir suelto.
- Las cuatro guías (`instrucciones-pau.html` y las tres `ayuda-*.html`) **sí se editan a mano** en `apps/`.

Para probarlo en el ordenador: `python3 scripts/construir.py` (solo necesita Python 3).

Al terminar, el generador comprueba los enlaces entre páginas y archivos de la web. Si alguno está roto, lo indica y la
automatización se detiene sin guardar las apps. No comprueba los enlaces a otras webs, como YouTube o SharePoint.

## Accesibilidad y comprobaciones

Pulsa Tab al abrir una página y después Intro para saltar al contenido sin cambiar el tema o ejercicio.
Los estilos de foco están en `plantillas/accesibilidad.css`. Las cuatro guías manuales llevan una copia integrada.

Al construir, `scripts/validaciones.py` revisa identificadores, enlaces HTML internos, rutas de tema y test,
referencias a entradas y recursos generados (Word, mapas y presentaciones). No ejecuta JavaScript ni consulta
servicios externos. Para comprobar los mapas, abre Esquemas, elige «Esquema interactivo» y vuelve al mismo
tema de Apuntes. Prueba también el HTML suelto sin red. Los mapas incorporan las bibliotecas necesarias.

## Publicación

Con GitHub Pages (Settings → Pages → Deploy from a branch → `main` / root) la portada queda en
`https://<usuario>.github.io/<repositorio>/`. Si cambia la dirección, actualiza `SITIO` en `scripts/construir.py` y las etiquetas
`og:url` y `og:image` de las cuatro guías: es la dirección que se usa en la vista previa al compartir un enlace. La imagen
de esa vista previa es `contenido/vista-previa.png`.

## Presentaciones, cronología y enlaces

- Edita las presentaciones en `contenido/presentaciones/tema-NN/`. El generador combina cada Markdown con `plantillas/presentacion.html`, `formato.js` y `favicon.html`. El editor personal permanece fuera de la web.
- La cronología usa `contenido/linea-del-tiempo/` y `plantillas/linea-del-tiempo.html`. Comparte `plantillas/base.css`, el icono de `plantillas/favicon.html` y el generador de navegación. Conserva los accesos a Esquemas e Inicio.
- Cambia los enlaces a materiales externos en `contenido/enlaces.md` y los vídeos en `contenido/videos.md`. Consulta [la guía de edición](contenido/LEEME.md).

Para trasladar el sitio, ejecuta `python scripts/construir.py` en la raíz y copia `index.html`, `apps/`, `contenido/` y `tests/` con sus rutas relativas al alojamiento estático. Conserva aparte el repositorio completo para futuras ediciones. La cronología y cada presentación incluyen sus imágenes y se pueden abrir sin conexión. Los enlaces a otras páginas requieren conservar la estructura del sitio. YouTube y SharePoint requieren conexión y, cuando corresponda, permisos.
