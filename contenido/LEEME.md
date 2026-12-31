# Cómo editar el contenido

Aquí están los textos, las soluciones y el vocabulario en documentos de texto sencillos.
**No hace falta tocar nada más.** Cuando guardas un cambio en GitHub, la web se reconstruye sola
en aproximadamente un minuto.

## Para cambiar algo

1. Entra en la carpeta `comentarios` o `vocabulario` y abre el tema que quieras (`tema-03.md`, etc.).
2. Pulsa el icono del **lápiz** (Edit this file), corrige el texto y pulsa **Commit changes**.
3. Espera un minuto y recarga la web.

Si te equivocas con el formato, la web **no se estropea**: se queda como estaba y GitHub te envía un
aviso con el motivo (también se puede ver en la pestaña *Actions* del repositorio).

> No edites a mano `index.html` ni las apps de `apps/` (comentario, vocabulario, redacciones, apuntes y exámenes): se generan
> automáticamente y tus cambios se perderían.
> Las páginas de instrucciones (`apps/ayuda-comentario.html`, `apps/ayuda-vocabulario.html` y
> `apps/ayuda-redaccion.html`) sí se editan directamente, porque no se generan.

## Los nombres de los temas

Están en `temas.md`, uno por línea y con su número. Los usan todas las apps.

## Comentario de texto: `comentarios/tema-NN.md`

Cada texto es un bloque así:

```
## Hesíodo: Trabajos y días
id: 1.1

### Texto
Aquí va el fragmento, tal cual aparece en el examen.
Cada línea nueva es un párrafo nuevo.

### 1.1 Tema y problema
El tema del texto.
¿El problema que plantea?

### 1.2 Tesis y estructura
La tesis y la estructura argumentativa.

### 1.3 Contexto y comparación
El contexto histórico-filosófico y la comparación con otro autor.
```

- La línea que empieza por `##` es la **fuente** (autor y obra): es la cita que se ve bajo el texto.
- La línea `id:` identifica el texto y sirve para guardar el progreso de cada alumno.
  **No la cambies en un texto que ya existe.**
- `pau:` es **opcional** y va justo debajo del `id:`. Marca los textos que ya han salido en un examen de la PAU y añade bajo el
  texto una nota discreta, «Salió en la PAU: Junio 2025, texto A», con enlace al PDF. Se escribe el nombre del archivo del
  examen (sin `.pdf`, tal como está en `examenes.md`) y la letra del texto: `pau: 2025-junio A`. Si un texto salió en dos exámenes,
  se separan con una coma: `pau: 2025-junio A, 2026-ordinaria B`.
- El número que ven los alumnos («Texto 2.3») se calcula solo según el orden: si cambias de sitio un bloque,
  se renumera. Los ids no cambian, así que el progreso de los alumnos no se pierde.
- Si todavía no tienes la solución 1.3, simplemente no escribas ese apartado: saldrá «Comentario pendiente».
- Si el texto tiene notas después de la cita, ponlas en un apartado `### Notas`.
- En los apartados 1.2 y 1.3, una línea en blanco separa un párrafo de otro.

### Añadir un texto nuevo

Copia un bloque completo, pégalo en el tema donde quieras que aparezca y cambia la fuente, el texto y las
soluciones. Dale un **id nuevo que no exista en ningún otro texto**, por ejemplo `nuevo-2025-01`.
Si repites un id, el aviso de error te dirá cuál es.

## Vocabulario: `vocabulario/tema-NN.md`

Cada entrada es un bloque así:

```
## Ápeiron
id: 2-apeiron
autor: Anaximandro

Primer párrafo: la definición.

Segundo párrafo: la contextualización.
```

- La línea `##` es el término tal como lo verá el alumno. Puedes poner cursiva con asteriscos: `*arjé*`.
- `autor:` es el autor, escuela o corriente. Si hay varias definiciones del mismo concepto con autores distintos,
  se agrupan solas cuando comparten `concepto:` (por ejemplo, «Logos en Heráclito» y «Logos en Parménides» con
  `concepto: Logos`). Si no pones `concepto:`, se entiende que es igual que el término.
- `progreso-antiguo: sí` aparece en algunas entradas: no lo toques, sirve para conservar el progreso que los
  alumnos ya tenían guardado.
- Entre la última línea de datos y el primer párrafo hay una línea en blanco. Un párrafo nuevo se separa con otra línea en blanco.
- Para una entrada nueva, copia un bloque y cámbiale el `id` por uno que no exista.

## Redacción: `redacciones/tema-NN.md`

Cada tema admite una o varias redacciones modelo en el mismo archivo. Empieza cada redacción con su propio
encabezado `## Título` y separa los párrafos con una línea en blanco.

```
## La asimilación de la filosofía griega por el cristianismo

Primer párrafo de la redacción.

Segundo párrafo, con una palabra en *cursiva* si hace falta.
```

## Cuestiones de actualidad: `actualidad/tema-NN.md`

Varias por tema. El título (`##`) es la pregunta y debajo va la respuesta modelo. Se ven en la misma app que la
redacción, pero en un apartado aparte («Cuestiones de actualidad»):

```
## ¿Puede la inteligencia artificial razonar como lo hace un ser humano?

Primer párrafo de la respuesta.

Segundo párrafo de la respuesta.
```

## Apuntes: `apuntes/tema-NN.md`

Al guardar cambios en los apuntes, GitHub genera el Word de cada tema y el temario completo con índice. Edita el Markdown y los títulos en `titulos-apuntes.md`. Los documentos de `apps/word/` se generan automáticamente y cualquier edición directa se perderá al reconstruirlos.

El índice lateral recoge solo los bloques principales marcados con `##`. Para mantener un índice breve, agrupa el tema en cuatro a seis bloques y usa `###` para los subtítulos internos. Los subtítulos se ven en la lectura continua y se pueden buscar.

«Ampliación» enlaza a los capítulos publicados en el orden de `manual/indice.md`.
La relación funciona en ambos sentidos. Para cambiarla, edita `temas` en `manual/portadas.json`. Por ejemplo, el tema 3 enlaza a «Los sofistas» y «Sócrates» porque ambos capítulos incluyen el 3 en `temas`.

```
## Del mito al logos

Primer párrafo del apunte.

### Los primeros filósofos

Otro párrafo, ya bajo un subtítulo.
```

En estos tres tipos de documento:
- La línea `id:` es **opcional**. Si la omites, se genera sola. Solo la necesitas si quieres un enlace fijo a esa entrada.
- El tema lo decide el nombre del archivo (`tema-07.md` es el tema 7). Para añadir contenido a un tema, crea ese archivo
  o añade bloques al que ya existe.
- Hasta que una sección tenga contenido, la portada la muestra como «Próximamente»; en cuanto subes el primer documento,
  la tarjeta se activa sola.

## Errores frecuentes

| El aviso dice… | Qué ha pasado |
| --- | --- |
| «falta la línea id» | Falta `id:` justo debajo del título `##`. |
| «no tiene ningún párrafo de texto» | Un bloque de redacción, actualidad o apuntes tiene título pero nada escrito debajo. |
| «apartado … no reconocido» | Un título `###` está mal escrito. Solo valen `### Texto`, `### Notas`, `### 1.1 …`, `### 1.2 …`, `### 1.3 …`. |
| «el id … está repetido» | Dos textos tienen el mismo id. Cambia uno. |
| «el tema N no existe» | Hay un archivo `tema-13.md` pero `temas.md` solo tiene 12 temas. Añade el tema en `temas.md`. |

## Si quieres probarlo en tu ordenador

Con Python instalado, ejecuta `python3 scripts/construir.py` en la carpeta del proyecto. Reconstruye las apps
y te avisa de cualquier error.

Los nombres cortos del selector se editan en `temas.md`. El encabezado de cada tema en Apuntes se edita en `titulos-apuntes.md`, con la misma numeración.

## Tests de autoevaluación

Los tests se integran en Apuntes. Para añadir uno, crea `contenido/tests/tema-NN.json` siguiendo el ejemplo del tema 01.
Cada pregunta contiene `q` (enunciado), `o` (cuatro opciones), `a` (posición correcta de 0 a 3 antes de barajar) y `e` (explicación).
El enlace aparece automáticamente en el tema. Para compartir el test directamente, usa por ejemplo `apps/apuntes.html#test-2`.

## Problemas filosóficos (1.º de Bachillerato)

- `problemas/unidades.md` tiene la lista de unidades: `1. Nombre | Descripción | 1, 2`. Los números del final son los capítulos del manual que se enlazan en «Ampliación», bajo los recursos de la unidad. El título sale de `manual/indice.md`; si se omiten, no aparece el bloque. Las que no tienen archivo salen como «Próximamente».
- `problemas/unidad-NN.md` es el texto de cada unidad. `##` abre un apartado del índice y `###`, un subtítulo. Cada línea es un párrafo, y las que empiezan por `- ` forman una lista. Las que empiezan por `|` forman una tabla (`| p | q |`), y la primera es la cabecera. `**concepto**` es negrita, `_obra_` es cursiva y `**_logos_**`, las dos. El Word de la unidad se genera con ese texto.
- `problemas/tests/unidad-NN.json` es su test, con el mismo formato que los de los temas. La explicación (`e`) es opcional.
- `problemas/esquemas/unidad-NN/` guarda las láminas (PNG, JPG, JPEG, WebP o SVG propio revisado). Salen por orden alfabético. La pestaña usa el nombre del archivo o el título interno del SVG. `problemas/esquemas/unidad-NN.md` es el esquema interactivo, con el mismo formato que los de los temas. El visor es el mismo que en Apuntes de 2.º.
- `problemas/presentaciones/unidad-NN/` guarda las presentaciones, con el mismo formato que las de los temas.
- Los recursos sin contenido se ven en gris.

### Comentario y Vocabulario de 1.º

- En `problemas/comentarios/unidad-NN.md` escribe un bloque por fragmento. Usa `## Autor`, una línea `id:` con una clave única y estable y el apartado `### Texto`. Cada párrafo ocupa una línea. Las cursivas se marcan con asteriscos. No añadas `pau:`. El comentario resuelto de 1.º tiene solo dos apartados, `### 1.1 Tema y problema` y `### 1.2 Tesis y estructura`. Deja una línea en blanco entre la tesis y la explicación de los argumentos.
- En `problemas/vocabulario/unidad-NN.md` usa el formato de Vocabulario descrito arriba, con `## Término`, `id:`, `autor:` y, si hay variantes, `concepto:`. Separa los datos de la definición con una línea en blanco. Los conceptos se ordenan solos alfabéticamente. La línea `autor:` es obligatoria, pero en 1.º solo se ve cuando un concepto tiene varias definiciones; si no hay autor, pon el apartado de la unidad. La unidad puede quedar sin entradas hasta que haya material.
- Las guías se editan en `problemas/ayuda-comentario.md` y `problemas/ayuda-vocabulario.md`. El primer párrafo sirve de introducción. Cada `##` abre un desplegable y `> ` destaca una recomendación.
- Las dos actividades comparten plantillas con 2.º, pero tienen bancos y progreso independientes. Ejemplos de enlaces locales: `apps/problemas-comentario.html#texto-popper-prejuicios` y `apps/problemas-vocabulario.html#unidad-1`.

## Índice del manual: `manual/indice.md`

Un capítulo por línea, con su número. El número identifica el Markdown. El nombre tras la barra fija la dirección pública. Por ejemplo, `5. Platón | platon` convierte `manual/capitulo-05.md` en `apps/platon.html`. Conserva este nombre al cambiar un título.
Sin barra, el capítulo enlaza a su portada en preparación. `##` es una época y `###`, un bloque.

## Exámenes de años anteriores

Los PDF se guardan en `contenido/examenes/` con un nombre sencillo, sin espacios ni tildes (por ejemplo `2026-ordinaria.pdf`).
Para añadir uno: sube el PDF a esa carpeta (**Add file → Upload files**) y escribe una línea en `examenes.md`, bajo el año
que corresponda, con el formato `Título | archivo.pdf | Descripción opcional`. Si falta el año, crea un encabezado `## 2027`.
Los años y los exámenes salen en el orden en que están escritos. Si el nombre del archivo no coincide, el aviso de error te lo dice.
Como el repositorio es público, sube solo enunciados oficiales o material propio, nunca trabajos de alumnos.

## Presentaciones editables

Para cambiar una frase abre `presentaciones/tema-07/Agustín de Hipona.md`. En el editor personal puedes usar «Guardar texto editable» y sustituir ese archivo por el descargado. Para una presentación nueva, usa un nombre diferente en la carpeta de su tema. No publiques el editor ni datos privados.

```markdown
# Agustín de Hipona
Tema: TEMA 7 / FILOSOFÍA MEDIEVAL
Fechas: 354–430

## 2.3. Metafísica
### El problema del mal

- El mal es **privación de bien**.
  - El mal moral procede del uso desordenado de la voluntad.
```

Cada título con tres almohadillas abre una diapositiva. Los apartados con dos forman el índice. Escribe una viñeta por línea y usa dos espacios de sangría para el segundo nivel. Cada diapositiva necesita al menos una viñeta con texto. Usa `**concepto**` para destacar y `*arjé*` o `_arjé_` para cursiva. El editor personal ofrece «Subrayar» y «Cursiva». La línea final `[portada]` guarda el retrato y se puede omitir. Para sustituirlo usa el editor.

Al compilar con `python scripts/construir.py` desde la raíz, el archivo de texto y `plantillas/presentacion.html` generan una presentación independiente en `apps/presentaciones/tema-NN/`. Los cambios guardados en la rama principal también activan la compilación. Evita editar los archivos generados. Para retirar una presentación elimina explícitamente su fuente, la copia generada y cualquier enlace antiguo que la redirija.

## Esquemas por tema

Guarda cada imagen en la carpeta de su tema, por ejemplo `contenido/esquemas/tema-02/`. También puedes guardar un PDF: se muestra incrustado en la página, con un enlace para abrirlo en otra pestaña. En el móvil muchos navegadores solo enseñan la primera página dentro de la web, por eso conviene ese enlace.
Usa dos cifras para el número del tema. Se admiten PNG, JPG, JPEG y WebP. Procura que no pasen de unos 350 KB, porque se descargan enteras en el móvil. Si aligeras una imagen ya publicada, conserva su nombre para no romper los enlaces.
Las presentaciones HTML autónomas de elaboración propia se guardan en la misma carpeta, con extensión `.html`. Usa una versión para el alumnado sin editor y prueba la navegación y la pantalla completa antes de publicarla.
Los recursos aparecen en orden alfabético y el nombre del archivo sirve de texto alternativo.

## Apuntes del libro y ampliación

Abre [enlaces.md](enlaces.md), busca el número del tema y cambia solo lo que hay después de la barra vertical.
Conserva el enlace HTTPS completo, incluidos los parámetros que siguen a `?`. Por ejemplo, si aún falta la ampliación, deja esa línea así:

```markdown
## 3. La Ilustración griega

Apuntes del libro | https://ejemplo.org/tema-3
Ampliación |
```

Si dejas la URL vacía o quitas la línea, el enlace no aparece en la web. Usa una sola línea por recurso y tema.
Comprueba que el alumnado puede abrir el documento. Cambiar la dirección aquí no modifica los permisos de SharePoint.
Al guardar los cambios en `main`, GitHub reconstruye la web.

## Vídeos por tema

En `contenido/videos.md`, escribe una línea por vídeo bajo el encabezado del tema. Lo que importa del encabezado es el número; el nombre del tema se cambia en `temas.md`.
Usa `Título | Enlace HTTPS | Breve explicación`. Puedes omitir la última barra y la explicación.
Los vídeos aparecen en el orden de las líneas. Para compartir la página de un tema, usa por ejemplo `apps/videos.html#tema-3`.

## Línea del tiempo

1. Edita la ficha correspondiente en `linea-del-tiempo/autores.json`. Para añadir una, copia una existente y asígnale una clave única en minúsculas, por ejemplo `tales`. Usa años negativos antes de Cristo y positivos después. Para una persona viva escribe `null` en muerte. Usa `aproximada` para mostrar «c.». Deja `fecha` vacía salvo en figuras sin un intervalo comparable, como Homero.
2. En `temas` indica los números de los apuntes relacionados. En `alias` puedes añadir palabras para la búsqueda. Conserva un color del 0 al 13.
3. Para añadir un retrato, guarda un WebP en `linea-del-tiempo/retratos/` y escribe su nombre en `retrato`, por ejemplo `tales.webp`. Usa letras minúsculas sin tildes, números y guiones. Sin retrato, deja una cadena vacía. Para compartir una ilustración, usa ese mismo nombre de archivo en `manual/portadas.json`. La ficha enlaza automáticamente al primer capítulo publicado que utiliza ese retrato. Tienen prioridad los capítulos con un solo retrato y, por encima de ellos, las páginas propias de autor.
4. En `linea-del-tiempo/temas.json` hay una lista por tema en orden del 1 al 12. Añade la clave al grupo correspondiente. Puede aparecer en varios temas. Mantén los grupos existentes, que tienen sus títulos en la plantilla.
5. Ejecuta `python scripts/construir.py` desde la raíz y abre `apps/linea-del-tiempo.html` para revisar las fichas y la comparación. El archivo publicado se reconstruye automáticamente.

## Esquemas interactivos

En `contenido/esquemas-interactivos/` hay un Markdown por tema. Para editar el tema 2, abre `tema-02.md` en el generador personal con **Abrir**, modifica el texto y pulsa **Guardar Markdown**. Sustituye el archivo del mismo nombre por la descarga. Si el navegador añade «(1)», quítalo. También puedes editar el texto en GitHub.

Usa un título con `#`, ramas con `##` y listas con dos espacios por nivel. Para añadir una nota escribe `[[concepto|explicación]]`. El comentario final opcional conserva los ajustes de letra, color, ancho y profundidad. Las imágenes externas necesitan conexión.

Al guardar en main se ejecuta la construcción habitual. En local ejecuta `python scripts/construir.py` y abre `apps/esquemas.html#tema-2-esquema`. El enlace aparece solo para temas con Markdown. Para retirar un esquema elimina la fuente y el HTML correspondiente en `apps/esquemas-interactivos/`.

El visor autónomo se construye con `plantillas/esquema.html`, `esquema.js`, `notas-esquema.css` y las bibliotecas locales del generador en `markmap.json` (Markmap, D3, KaTeX, resaltado de código y DOMPurify). Mantén el editor personal fuera de la web.

## Capítulos del manual

Los 61 capítulos se editan en `contenido/manual/capitulo-NN.md`, con dos dígitos. La cabecera, los retratos, las fechas y los temas relacionados se configuran en `contenido/manual/portadas.json`. Todos usan `plantillas/capitulo.html` y los estilos de `plantillas/lectura-manual.css`.

El capítulo de Aristóteles se edita en `capitulo-06.md` y conserva las direcciones `apps/aristoteles.html` y `apps/word/aristoteles.docx`. El buscador, la línea del tiempo y Apuntes usan los nombres públicos de `indice.md`.

Cada apartado admite párrafos, listas con `- `, subtítulos y un resumen desplegable. La línea opcional `Referencia | identificador` se conserva en el Markdown y se omite de la lectura y del Word.

Formato del texto en el manual:

| Se escribe | Se ve |
|---|---|
| `**texto**` | Negrita |
| `_texto_` o `*texto*` | Cursiva |
| `==texto==` | Resaltado verde en una frase |
| `::: verde` … `:::` | Recuadro verde pastel |

Las marcas del recuadro van solas en su línea, antes y después de los párrafos o de la lista. Cierra el recuadro antes del resumen (`> `) o del apartado siguiente. Las listas sin recuadro no llevan fondo y el beige queda para los resúmenes. Los dos resaltados se ven solo en la web: en el Word sale el texto normal, sin fondo ni marcas. El de frase sirve además en las unidades de 1.º. Por ejemplo:

```
::: verde
- **Lógica.** Los tratados del _Órganon_.
- **Naturaleza.** La _Física_ y otros tratados.
:::
```

Las citas entre comillas son breves y llevan la obra y el lugar entre paréntesis. Si reproducen una edición, se indica el traductor. Las demás son versiones en castellano preparadas para esta web.

El generador crea `apps/capitulo-NN.html` con aviso de preparación y `noindex` mientras no se marque como aprobado en el índice.
El repositorio y las direcciones directas son públicos. Mantén fuera de él todos los borradores.

Cuando se apruebe, por ejemplo, el capítulo 4, incorpora el texto a `capitulo-04.md` y cambia la línea
del índice a `4. Sócrates | capitulo-04` en la misma revisión. Usa `#` para el título, `##` para cada
apartado seguido de sus párrafos, `###` para subtítulos y `> ` para resúmenes. Comprueba el índice,
la lectura y el regreso al manual. Los HTML se regeneran con `python scripts/construir.py`.

En `portadas.json`, `temas` indica los apuntes de la PAU relacionados con el capítulo, por ejemplo
`"temas": [8, 10]`. Salen en la columna lateral. Pon solo los temas que tratan
el autor o el problema del capítulo. Sin `temas`, el bloque no aparece.

Las imágenes PNG de `manual/retratos/` son ilustraciones generadas con IA. Las láminas reúnen nueve
dibujos numerados de 0 a 8 por filas. Los WebP se reutilizan de la línea del tiempo.
