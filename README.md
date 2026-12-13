# Historia de la filosofía

Materiales de filosofía para Bachillerato, con la preparación de la PAU de la Comunidad Valenciana en 2.º.

## Qué hay

- `index.html`: portada con enlaces a todo.
- `apps/comentario-texto-pau.html`: práctica de comentario de texto PAU (preguntas 1.1, 1.2 y 1.3).
- `apps/vocabulario-filosofia-pau.html`: vocabulario de filosofía PAU.
- `apps/ayuda-comentario.html` y `apps/ayuda-vocabulario.html`: páginas de instrucciones de cada app.
- `tests/`: tests de 1.º de Bachillerato (`cuestionarios.html` es el índice).

## Cómo se edita

Los textos, las soluciones y el vocabulario se escriben en documentos de texto en `contenido/`
(lee `contenido/LEEME.md`). Al guardar un cambio en GitHub, una automatización (`.github/workflows/construir.yml`)
ejecuta `scripts/construir.py`, que reconstruye los dos archivos de `apps/` a partir de `contenido/` y de las
plantillas de `plantillas/`.

- `contenido/`: lo que se edita a mano (textos, soluciones, vocabulario, nombres de los temas).
- `plantillas/`: el diseño y el código de cada app, con una marca `{{DATOS}}` donde se insertan los datos.
- `apps/comentario-texto-pau.html` y `apps/vocabulario-filosofia-pau.html`: **se generan solos; no se editan a mano.**
  Cada uno sigue siendo un archivo independiente que se puede abrir con doble clic o repartir suelto.

## Publicación

Con GitHub Pages (Settings → Pages → Deploy from a branch → `main` / root) la portada queda en
`https://<usuario>.github.io/<repositorio>/`.
