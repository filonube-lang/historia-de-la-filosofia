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

> No edites los archivos de la carpeta `apps/`: se generan automáticamente y tus cambios se perderían.
> Las páginas de instrucciones (`apps/ayuda-comentario.html` y `apps/ayuda-vocabulario.html`) sí se editan
> directamente, porque no se generan.

## Los nombres de los temas

Están en `temas.md`, uno por línea y con su número. Los usan las dos apps.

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

## Errores frecuentes

| El aviso dice… | Qué ha pasado |
| --- | --- |
| «falta la línea id» | Falta `id:` justo debajo del título `##`. |
| «apartado … no reconocido» | Un título `###` está mal escrito. Solo valen `### Texto`, `### Notas`, `### 1.1 …`, `### 1.2 …`, `### 1.3 …`. |
| «el id … está repetido» | Dos textos tienen el mismo id. Cambia uno. |
| «el tema N no existe» | Hay un archivo `tema-13.md` pero `temas.md` solo tiene 12 temas. Añade el tema en `temas.md`. |

## Si quieres probarlo en tu ordenador

Con Python instalado, ejecuta `python3 scripts/construir.py` en la carpeta del proyecto. Reconstruye las apps
y te avisa de cualquier error.
