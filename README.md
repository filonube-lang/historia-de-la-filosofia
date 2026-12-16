# Historia de la filosofía

Materiales de Historia de la Filosofía para 2.º de Bachillerato, pensados para preparar la PAU de la Comunitat Valenciana.
Web pública: <https://filonube-lang.github.io/historia-de-la-filosofia/>

## Qué hay

- `index.html`: portada con las cuatro secciones y los enlaces a las instrucciones del examen y al simulador.
- `apps/apuntes.html`: apuntes de los 12 temas, con buscador, test de autoevaluación, vídeos y esquemas de cada tema.
- `apps/comentario-texto-pau.html`: práctica de comentario de texto PAU (preguntas 1.1, 1.2 y 1.3).
- `apps/vocabulario-filosofia-pau.html`: vocabulario de filosofía por temas, autores y corrientes.
- `apps/redacciones.html`: una redacción modelo por tema y cuestiones de actualidad con su respuesta.
- `apps/simulador.html`: simulador de examen PAU con temporizador opcional.
- `apps/examenes.html`: exámenes de la PAU de años anteriores en PDF (los archivos están en `contenido/examenes/`).
- `apps/videos.html` y `apps/esquemas.html`: vídeos y esquemas de cada tema (se abren desde Apuntes).
- `apps/instrucciones-pau.html`, `apps/ayuda-comentario.html`, `apps/ayuda-vocabulario.html` y `apps/ayuda-redaccion.html`:
  guías del examen y de cómo se hace cada pregunta.
- `apps/word/`: los apuntes de cada tema y el temario completo en Word.
- `tests/`: cuestionarios antiguos de 1.º de Bachillerato. Los tests actuales de cada tema están integrados en Apuntes
  (por ejemplo, `apps/apuntes.html#test-2`).

## Cómo se edita

Los textos, las soluciones, el vocabulario y los apuntes se escriben en documentos de texto en `contenido/`
(lee `contenido/LEEME.md`). Al guardar un cambio en GitHub, una automatización (`.github/workflows/construir.yml`)
ejecuta `scripts/construir.py`, que reconstruye las apps, los Word y la portada a partir de `contenido/` y de las
plantillas de `plantillas/`.

- `contenido/`: lo que se edita a mano (textos, soluciones, vocabulario, apuntes, redacciones, tests, vídeos, esquemas, exámenes).
- `plantillas/`: el diseño y el código de cada app, con una marca `{{DATOS}}` donde se insertan los datos.
- `index.html`, `apps/apuntes.html`, `apps/comentario-texto-pau.html`, `apps/vocabulario-filosofia-pau.html`,
  `apps/redacciones.html`, `apps/simulador.html`, `apps/examenes.html`, `apps/videos.html`, `apps/esquemas.html` y `apps/word/`:
  **se generan solos; no se editan a mano.** Cada app es un archivo independiente que se puede abrir con doble clic
  o repartir suelto.
- Las cuatro guías (`instrucciones-pau.html` y las tres `ayuda-*.html`) **sí se editan a mano** en `apps/`.

Para probarlo en el ordenador: `python3 scripts/construir.py` (solo necesita Python 3).

## Publicación

Con GitHub Pages (Settings → Pages → Deploy from a branch → `main` / root) la portada queda en
`https://<usuario>.github.io/<repositorio>/`.
