#!/usr/bin/env python3
"""Construye las apps a partir de los documentos de texto de contenido/.

Lee:
  contenido/temas.md                  nombres de los temas
  contenido/comentarios/tema-NN.md    textos y soluciones del comentario
  contenido/vocabulario/tema-NN.md    conceptos del vocabulario
  contenido/redacciones/tema-NN.md    redacción (texto modelo) de cada tema
  contenido/actualidad/tema-NN.md     cuestiones de actualidad de cada tema
  contenido/presentaciones/tema-NN/*.md  presentaciones para el alumnado
  contenido/apuntes/tema-NN.md        apuntes de cada tema
  contenido/manual/indice.md          capítulos del manual de Historia de la Filosofía
  contenido/problemas/unidad-NN.md    unidades de Problemas filosóficos (1.º de Bachillerato)
  contenido/examenes.md y examenes/   exámenes de la PAU de años anteriores (lista y PDF)
  plantillas/*.html                   diseño de cada app (con la marca {{DATOS}})

Escribe:
  apps/comentario-texto-pau.html
  apps/vocabulario-filosofia-pau.html
  apps/redacciones.html
  apps/apuntes.html
  apps/examenes.html
  apps/manual.html                    índice del manual
  apps/manual-buscador.js             texto de los capítulos para el buscador del índice
  apps/problemas.html y problemas-NN.html  Problemas filosóficos (1.º de Bachillerato)
  apps/presentaciones/tema-NN/*.html
  apps/word/*.docx                    apuntes individuales y temario completo
  index.html                          (la portada solo enlaza lo que ya tiene contenido)

Si algo está mal escrito, explica dónde y no cambia ningún archivo.
No necesita instalar nada: solo Python 3.
"""
import base64
import html
import json
import re
import sys
from pathlib import Path
from urllib.parse import quote, urlsplit

import buscador
import capitulos as manual_capitulos
from validaciones import comprobar_enlaces, comprobar_recursos
from apuntes_word import exportar, exportar_unidad

RAIZ = Path(__file__).resolve().parent.parent
CONTENIDO = RAIZ / "contenido"
SITIO = "https://filonube-lang.github.io/historia-de-la-filosofia/"  # si cambia el alojamiento, actualízalo aquí
errores = []
EXAMENES = {}  # «2025-junio» -> (nombre para el alumno, enlace al PDF); lo rellena main()


def error(archivo, linea, mensaje):
    donde = str(Path(archivo).relative_to(RAIZ)) if archivo else ""
    if linea:
        donde += f", línea {linea}"
    errores.append(f"  · {donde}: {mensaje}" if donde else f"  · {mensaje}")


def leer(ruta):
    texto = Path(ruta).read_text(encoding="utf-8-sig")
    return texto.replace("\r\n", "\n").replace("\r", "\n")


def recortar_vacias(lineas):
    """Quita las líneas vacías del principio y del final (no toca la sangría)."""
    lineas = list(lineas)
    while lineas and not lineas[0].strip():
        lineas.pop(0)
    while lineas and not lineas[-1].strip():
        lineas.pop()
    return lineas


def trocear(lineas, marca):
    """Divide en bloques que empiezan en una línea con la marca ('## ' o '### ').

    Devuelve (lineas_antes_del_primer_bloque, [(numero_de_linea, titulo, lineas)]).
    """
    antes, bloques, actual = [], [], None
    for i, linea in enumerate(lineas, 1):
        if linea.startswith(marca):
            actual = (i, linea[len(marca):].strip(), [])
            bloques.append(actual)
        elif actual is None:
            antes.append((i, linea))
        else:
            actual[2].append(linea)
    return antes, bloques


def numero_de_tema(ruta, n_temas, prefijo="tema"):
    m = re.fullmatch(rf"{prefijo}-(\d+)\.md", ruta.name)
    if not m:
        error(ruta, None, f"el nombre debe ser {prefijo}-01.md, {prefijo}-02.md, etc.")
        return None
    n = int(m.group(1))
    if not 1 <= n <= n_temas:
        error(ruta, None, f"{prefijo} {n} fuera del intervalo 1–{n_temas}")
        return None
    return n


def leer_temas(archivo="temas.md"):
    ruta = CONTENIDO / archivo
    temas = []
    for i, linea in enumerate(leer(ruta).split("\n"), 1):
        if not re.match(r"\s*\d", linea):
            continue  # títulos y explicaciones: solo cuentan las líneas que empiezan por un número
        m = re.fullmatch(r"(\d+)\.\s+(.+?)\s*", linea)
        if not m:
            error(ruta, i, "cada tema debe escribirse como «1. Nombre del tema»")
            continue
        if int(m.group(1)) != len(temas) + 1:
            error(ruta, i, f"los temas deben numerarse seguidos (se esperaba el {len(temas) + 1})")
        temas.append(m.group(2))
    if not temas:
        error(ruta, None, "no hay ningún tema")
    return temas


def metadatos(lineas_con_numero, ruta, permitidas):
    """Lee líneas «clave: valor». Devuelve un diccionario."""
    datos = {}
    for i, linea in lineas_con_numero:
        if not linea.strip():
            continue
        m = re.fullmatch(r"([A-Za-záéíóúñ-]+):\s*(.*?)\s*", linea)
        if not m or m.group(1).lower() not in permitidas:
            error(ruta, i, f"no se entiende «{linea.strip()[:50]}». Aquí solo se admiten: "
                  + ", ".join(f"{k}:" for k in permitidas))
            continue
        datos[m.group(1).lower()] = m.group(2)
    return datos


# ---------------------------------------------------------------- comentarios

RESPUESTAS = ("1.1", "1.2", "1.3")
SECCIONES_COMENTARIO = ("texto", "notas") + RESPUESTAS


def leer_comentarios(ruta, tema):
    _, bloques = trocear(leer(ruta).split("\n"), "## ")
    entradas = []
    for linea_inicio, fuente, cuerpo in bloques:
        if not fuente:
            error(ruta, linea_inicio, "falta la fuente después de «##» (autor y obra del texto)")
            continue
        sueltas = []
        for i, l in enumerate(cuerpo, linea_inicio + 1):
            if l.startswith("### "):
                break
            sueltas.append((i, l))
        meta = metadatos(sueltas, ruta, ("id", "pau"))
        if not meta.get("id"):
            error(ruta, linea_inicio, f"«{fuente[:40]}»: falta la línea «id: …» justo debajo del título")
            continue
        pau = []
        for marca in filter(None, (m.strip() for m in meta.get("pau", "").split(","))):
            m = re.fullmatch(r"(\S+)\s+([AB])", marca)
            if not m or m.group(1) not in EXAMENES:
                error(ruta, linea_inicio, f"«pau: {marca}» no se entiende. Escribe «pau: archivo-del-examen A» "
                      "(o B), con un archivo que esté en contenido/examenes.md, por ejemplo «pau: 2025-junio B»")
                continue
            nombre, enlace = EXAMENES[m.group(1)]
            pau.append({"label": f"{nombre}, texto {m.group(2)}", "url": enlace})
        _, secciones = trocear(cuerpo, "### ")
        partes = {}
        for n_linea, nombre, lineas in secciones:
            clave = nombre.split()[0].lower() if nombre else ""
            if clave not in SECCIONES_COMENTARIO:
                error(ruta, linea_inicio + n_linea, f"apartado «### {nombre}» no reconocido. "
                      "Usa: ### Texto, ### Notas, ### 1.1 …, ### 1.2 …, ### 1.3 …")
                continue
            if clave in partes:
                error(ruta, linea_inicio + n_linea, f"el apartado «{nombre}» está repetido")
                continue
            partes[clave] = "\n".join(recortar_vacias(lineas))
        if not partes.get("texto"):
            error(ruta, linea_inicio, f"«{fuente[:40]}»: falta el apartado «### Texto» o está vacío")
            continue
        texto = partes["texto"]
        original = texto + "\n\t" + fuente
        if partes.get("notas"):
            original += "\n" + partes["notas"]
        respuestas = [partes.get(k, "") for k in RESPUESTAS]
        while respuestas and not respuestas[-1].strip():
            respuestas.pop()
        entrada = {
            "id": meta["id"],
            "topics": [tema],
            "original": original,
            "referenceIndex": texto.count("\n") + 1,
            "source": fuente,
            "answer": respuestas,
        }
        if pau:
            entrada["pau"] = pau
        entradas.append(entrada)
    return entradas


# ----------------------------------------------------------------- vocabulario

def leer_vocabulario(ruta, tema):
    _, bloques = trocear(leer(ruta).split("\n"), "## ")
    entradas = []
    for linea_inicio, termino, cuerpo in bloques:
        if not termino:
            error(ruta, linea_inicio, "falta el término después de «##»")
            continue
        cuerpo_n = list(enumerate(cuerpo, linea_inicio + 1))
        pos = 0
        while pos < len(cuerpo_n) and not cuerpo_n[pos][1].strip():
            pos += 1
        meta_lineas = []
        while pos < len(cuerpo_n) and cuerpo_n[pos][1].strip():
            meta_lineas.append(cuerpo_n[pos])
            pos += 1
        resto = pos
        meta =metadatos(meta_lineas, ruta, ("id", "autor", "concepto", "progreso-antiguo"))
        for obligatoria in ("id", "autor"):
            if not meta.get(obligatoria):
                error(ruta, linea_inicio, f"«{termino}»: falta la línea «{obligatoria}: …» debajo del título")
        if not meta.get("id") or not meta.get("autor"):
            continue
        parrafos, actual = [], []
        for _, l in cuerpo_n[resto:]:
            if l.strip():
                actual.append(l.strip())
            elif actual:
                parrafos.append("\n".join(actual))
                actual = []
        if actual:
            parrafos.append("\n".join(actual))
        if not parrafos:
            error(ruta, linea_inicio, f"«{termino}»: no hay ningún párrafo de definición")
            continue
        entrada = {
            "id": meta["id"],
            "topics": [tema],
            "term": termino,
            "concept": meta.get("concepto") or termino,
            "attribution": meta["autor"],
            "paragraphs": parrafos,
        }
        if meta.get("progreso-antiguo", "").lower() in ("sí", "si", "true", "1"):
            entrada["legacyKey"] = True
        entradas.append(entrada)
    return entradas


# --------------------------------------------------------------------- común

def reunir(carpeta, lector, temas, prefijo="tema"):
    entradas = []
    for ruta in sorted((CONTENIDO / carpeta).glob("*.md")):
        if ruta.name.upper().startswith("LEEME") or ruta.name.startswith("_"):
            continue
        n = numero_de_tema(ruta, len(temas), prefijo)
        if n:
            entradas.append((n, lector(ruta, n)))
    entradas.sort(key=lambda par: par[0])
    todas = [e for _, lista in entradas for e in lista]
    comprobar_ids(todas, carpeta)
    return todas


def comprobar_ids(todas, donde):
    vistos = {}
    for e in todas:
        if e["id"] in vistos:
            error(None, None, f"el id «{e['id']}» está repetido en {donde} "
                  f"(tema {vistos[e['id']]} y tema {e['topics'][0]}). Cada entrada necesita un id distinto.")
        vistos[e["id"]] = e["topics"][0]


# ------------------------------------------- fichas sencillas (redacción, actualidad, apuntes)

def leer_fichas(ruta, tema, tipo):
    """Bloques «## Título», un «id:» opcional y párrafos separados por líneas en blanco.

    Dentro de un párrafo se admiten **negrita** y *cursiva*. Una línea «### Subtítulo» crea un subtítulo.
    """
    _, bloques = trocear(leer(ruta).split("\n"), "## ")
    fichas = []
    for linea_inicio, titulo, cuerpo in bloques:
        if not titulo:
            error(ruta, linea_inicio, "falta el título después de «##»")
            continue
        cuerpo_n = list(enumerate(cuerpo, linea_inicio + 1))
        pos = 0
        while pos < len(cuerpo_n) and not cuerpo_n[pos][1].strip():
            pos += 1
        ident = None
        if pos < len(cuerpo_n):
            m = re.fullmatch(r"id:\s*(\S.*?)\s*", cuerpo_n[pos][1])
            if m:
                ident = m.group(1)
                pos += 1
        parrafos, actual = [], []
        for _, linea in cuerpo_n[pos:]:
            if linea.startswith("### "):
                if actual:
                    parrafos.append("\n".join(actual))
                    actual = []
                parrafos.append("### " + linea[4:].strip())
            elif linea.strip():
                actual.append(linea.strip())
            elif actual:
                parrafos.append("\n".join(actual))
                actual = []
        if actual:
            parrafos.append("\n".join(actual))
        if not any(not p.startswith("### ") for p in parrafos):
            error(ruta, linea_inicio, f"«{titulo[:50]}»: no tiene ningún párrafo de texto debajo del título")
            continue
        fichas.append({"id": ident, "kind": tipo, "topics": [tema], "title": titulo, "paragraphs": parrafos})
    # Si no se escribe «id:», se genera uno a partir del tipo, el tema y la posición.
    for n, ficha in enumerate(fichas, 1):
        if not ficha["id"]:
            ficha["id"] = f"{tipo}-{tema:02d}-{n}"
    return fichas


CUANTOS = {}  # cuántas entradas tiene cada sección; lo rellena main()


def aplicar_condicionales(texto, primero=False):
    """<!--SI nombre-->…<!--SINO nombre-->…<!--FIN nombre--> deja un bloque u otro según haya contenido."""
    def elegir(m):
        activo = primero if m.group(1) == "primero" else CUANTOS.get(m.group(1))
        return m.group(2) if activo else m.group(3)
    return re.sub(r"<!--SI (\w+)-->(.*?)<!--SINO \1-->(.*?)<!--FIN \1-->", elegir, texto, flags=re.S)


def vista_previa(ruta, texto):
    """Título y descripción que se ven al compartir el enlace (etiquetas Open Graph)."""
    titulo = re.search(r"<title>(.*?)</title>", texto)
    descripcion = re.search(r'<meta name="description" content="(.*?)">', texto)
    if not titulo or not descripcion:
        return texto
    datos = {"type": "website", "locale": "es_ES", "site_name": "Historia de la filosofía",
             "title": titulo[1].replace('"', "&quot;"), "description": descripcion[1],
             "url": SITIO + quote(ruta.relative_to(RAIZ).as_posix()).removesuffix("index.html"),
             "image": SITIO + "contenido/vista-previa.png", "image:width": "1200", "image:height": "630",
             "image:alt": "Historia de la filosofía"}
    etiquetas = "".join(f'\n<meta property="og:{k}" content="{v}">' for k, v in datos.items())
    return texto[:titulo.end()] + etiquetas + texto[titulo.end():]


def accesibilidad(texto):
    # Las actividades usan el fragmento de la URL para conservar la selección.
    salto = ('<a class="salto-contenido" href="#contenido-principal" '
             'onclick="document.getElementById(&quot;contenido-principal&quot;).focus(); return false">'
             'Saltar al contenido</a>')
    css = leer(RAIZ / "plantillas/accesibilidad.css")
    texto = texto.replace("</style>", "\n" + css + "</style>", 1)
    texto = texto.replace("<header>", salto + "\n<header>", 1)
    return texto.replace("<main>", '<main id="contenido-principal" tabindex="-1">', 1)


def guardar(ruta, nuevo):
    nombre = ruta.relative_to(RAIZ)
    if ruta.suffix == ".html" and ruta.parent in (RAIZ, RAIZ / "apps"):
        nuevo = vista_previa(ruta, nuevo)
        nuevo = accesibilidad(nuevo)
    if not ruta.exists() or ruta.read_text(encoding="utf-8") != nuevo:
        ruta.write_text(nuevo, encoding="utf-8")
        print(f"  actualizado: {nombre}")
    else:
        print(f"  sin cambios: {nombre}")


SECCIONES = (
    ("apuntes.html", "Apuntes"),
    ("comentario-texto-pau.html", "Comentario"),
    ("vocabulario-filosofia-pau.html", "Vocabulario"),
    ("redacciones.html", "Redacción"),
)
SECCIONES_PRIMERO = (
    ("problemas.html", "Apuntes"),
    ("problemas-comentario.html", "Comentario"),
    ("problemas-vocabulario.html", "Vocabulario"),
)
GUIAS = {
    "problemas-comentario.html": ("problemas-ayuda-comentario.html", "Cómo se hace un comentario"),
    "problemas-vocabulario.html": ("problemas-ayuda-vocabulario.html", "Cómo se define un concepto"),
    "comentario-texto-pau.html": ("ayuda-comentario.html", "Cómo se hace un comentario"),
    "vocabulario-filosofia-pau.html": ("ayuda-vocabulario.html", "Cómo se define un concepto"),
    "redacciones.html": ("ayuda-redaccion.html", "Cómo se hace una redacción"),
}


# Las instrucciones se editan a mano y llevan su copia de esta navegación.
PAGINAS_EXAMEN = (
    ("instrucciones-pau.html", "Instrucciones"),
    ("examenes.html", "Exámenes anteriores"),
    ("simulador.html", "Simulador"),
)


def insertar_examen(texto, destino):
    enlaces = "\n".join(f'  <a href="{ruta}"{" aria-current=" + chr(34) + "page" + chr(34) if ruta == destino else ""}>{nombre}</a>'
                        for ruta, nombre in PAGINAS_EXAMEN)
    texto = texto.replace("{{NAV_EXAMEN_CSS}}", leer(RAIZ / "plantillas" / "nav-examen.css").strip())
    return texto.replace("{{NAV_EXAMEN}}", f'<nav class="nav-examen" aria-label="Preparación del examen">\n{enlaces}\n</nav>')


def navegacion(destino, prefijo=""):
    enlaces = []
    if destino in GUIAS:
        guia, titulo = GUIAS[destino]
        enlaces.append(f'<a class="action guia" href="{guia}">{titulo}</a>')
    secciones = SECCIONES_PRIMERO if destino == "problemas.html" or destino.startswith("problemas-") else SECCIONES
    if destino == "linea-del-tiempo.html":
        enlaces.append(f'<a class="action guia" href="{prefijo}esquemas.html#tema-1">Esquemas · T1</a>')
    for ruta, nombre in secciones:
        # Los vídeos y los esquemas pertenecen a Apuntes.
        seccion = "apuntes.html" if destino in ("videos.html", "esquemas.html") else None
        atributo = ' aria-current="page"' if ruta == destino else ' aria-current="true"' if ruta == seccion else ''
        enlaces.append(f'<a class="action" href="{prefijo}{ruta}"{atributo}>{nombre}</a>')
    if destino == "index.html":
        enlaces.append('<a class="action" href="index.html" aria-current="page">← Inicio</a>')
    else:
        enlaces.append('<a class="action" href="../index.html">← Inicio</a>')
    return "\n      ".join(enlaces)


def insertar_pizarra(texto, actual=None, inicio="../index.html", seccion=None):
    """Solo las páginas de lectura llevan controles de proyección y ruta."""
    carpeta = RAIZ / "plantillas"
    partes = {"PIZARRA_CSS": "pizarra.css", "BOTON_PIZARRA": "boton-pizarra.html",
              "RUTA_PIZARRA": "ruta-pizarra.html", "PIZARRA_JS": "pizarra.js"}
    for marca, archivo in partes.items():
        valor = leer(carpeta / archivo) if actual is not None else ""
        if marca == "RUTA_PIZARRA" and valor:
            medio = (f'<a href="{seccion[0]}">{seccion[1]}</a><span aria-hidden="true">›</span>'
                     if seccion else "")
            valor = valor.replace("{{INICIO}}", inicio).replace("{{SECCION_RUTA}}", medio)
            valor = valor.replace("{{ACTUAL}}", actual)
        texto = texto.replace("{{" + marca + "}}", valor)
    return texto


def leer_plantilla(nombre):
    carpeta = RAIZ / "plantillas"
    texto = leer(carpeta / nombre)
    texto = texto.replace("{{FAVICON}}", leer(carpeta / "favicon.html").strip())
    if nombre == "capitulo.html":
        texto = insertar_pizarra(texto, "{{NUMERO}}. {{TITULO}}", seccion=("manual.html", "Manual"))
    if "{{LECTURA_CSS}}" in texto:
        texto = texto.replace("{{TITULO_MANUAL_JS}}", leer(carpeta / "titulo-manual.js").strip())
        for marca, archivo in (("UNIDAD_CSS", "unidad.css"), ("PORTADILLA_CSS", "portadilla.css"), ("BUSCADOR_CSS", "buscador-manual.css"), ("BUSCADOR_JS", "buscador-manual.js")):
            texto = texto.replace("{{" + marca + "}}", leer(carpeta / archivo).strip())
        texto = texto.replace("{{LECTURA_CSS}}", leer(carpeta / "lectura-manual.css").strip())
        texto = texto.replace("{{LECTURA_JS}}", leer(carpeta / "lectura-manual.js").strip())
    if "{{ESTILOS_MANUAL}}" in texto:
        texto = texto.replace("{{ESTILOS_MANUAL}}", leer(carpeta / "pie-manual.css").strip())
    texto = texto.replace("{{LATERAL_JS}}", leer(carpeta / "lateral.js").strip())
    return texto.replace("{{ESTILOS_BASE}}", leer(carpeta / "base.css").strip())


def titulo_cabecera(titulo):
    return re.sub(r" filosofía$", ' <em style="color:#f1ce96">filosofía</em>', html.escape(titulo))


def escribir_app(plantilla, destino, datos, extra=None):
    texto = leer_plantilla(plantilla)
    if "{{DATOS}}" not in texto:
        error(RAIZ / "plantillas" / plantilla, None, "la plantilla no contiene la marca {{DATOS}}")
        return False
    texto = texto.replace("{{FORMATO}}", leer(RAIZ / "plantillas" / "formato.js"))
    texto = texto.replace("{{MENU_TEMA}}", leer(RAIZ / "plantillas" / "menu-tema.js"))
    cargado = json.dumps(datos, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    texto = texto.replace("{{NAV}}", navegacion(destino))
    if plantilla == "simulador.html":
        texto = insertar_examen(texto, destino)
    if plantilla == "banco.html":
        texto = insertar_pizarra(texto, "" if destino == "apuntes.html" else None, seccion=("apuntes.html", "Apuntes"))
        texto = texto.replace("{{CABECERA}}", titulo_cabecera(extra.get("CABECERA", extra["TITULO"])))
    if plantilla in ("comentario-texto-pau.html", "vocabulario-filosofia-pau.html"):
        primero = destino.startswith("problemas-")
        comentario = plantilla.startswith("comentario")
        titulo = "Comentario de texto" if comentario else "Vocabulario de filosofía"
        prefijo = "banco-filosofico" if comentario else "vocabulario-pau"
        extra = {
            **(extra or {}),
            "TITULO": titulo if primero else titulo + " PAU",
            "GRUPO": "Unidad" if primero else "Tema",
            "DEL_GRUPO": "de la unidad" if primero else "del tema",
            "TODOS": "Todas las unidades" if primero else "Todos los temas",
            "PROGRESO": destino[:-5] if primero else prefijo,
            "NAVEGACION_UNIDAD": leer(RAIZ / "plantillas" / "actividad-unidad.js") + "\n" if primero else "",
        }
    for marca, valor in (extra or {}).items():
        texto = texto.replace("{{" + marca + "}}", valor)
    guardar(RAIZ / "apps" / destino, aplicar_condicionales(texto, destino.startswith("problemas-")).replace("{{DATOS}}", cargado))
    return True


def escribir_portada():
    """La portada enlaza una app solo si ya tiene contenido; si no, muestra «Próximamente»."""
    portada = aplicar_condicionales(leer_plantilla("index.html"))
    guardar(RAIZ / "index.html", portada.replace("{{NAV}}", navegacion("index.html", "apps/")))


def leer_problemas():
    """Unidades de 1.º. Las que aún no tienen archivo se anuncian como próximas."""
    ruta = CONTENIDO / "problemas" / "unidades.md"
    unidades = []
    for i, linea in enumerate(leer(ruta).splitlines(), 1):
        m = re.match(r"(\d+)\. ([^|]+?) \| ([^|]+?)(?: \| (\d+(?:, *\d+)*))?$", linea.strip())
        if not m:
            if re.match(r"\d", linea):
                error(ruta, i, "Escribe «1. Nombre | Descripción | 1, 2», con los números de los capítulos del manual")
            continue
        if int(m[1]) != len(unidades) + 1:
            error(ruta, i, "los números de las unidades deben ir seguidos")
        unidades.append({"n": int(m[1]), "nombre": m[2], "descripcion": m[3], "apartados": [],
                         "manual": [int(n) for n in (m[4] or "").split(",") if n]})
    for u in unidades:
        ruta = CONTENIDO / "problemas" / f"unidad-{u['n']:02d}.md"
        if not ruta.is_file():
            continue
        for i, linea in enumerate(leer(ruta).splitlines(), 1):
            linea = linea.strip()
            if not linea or linea.startswith("# "):
                continue
            if linea.startswith("## "):
                u["apartados"].append((linea[3:], []))
            elif not u["apartados"]:
                error(ruta, i, "hay texto antes del primer apartado «##»")
            elif linea.startswith("### "):
                u["apartados"][-1][1].append(("h3", linea[4:]))
            elif linea.startswith("- "):
                u["apartados"][-1][1].append(("li", linea[2:]))
            elif linea.startswith("|"):
                u["apartados"][-1][1].append(("tr", linea.strip("|").strip()))
            else:
                u["apartados"][-1][1].append(("p", linea))
        if not u["apartados"]:
            error(ruta, None, "la unidad no tiene ningún apartado «##»")
    return unidades


def tabla_html(m):
    """Une las filas seguidas («| a | b |») en una tabla. La primera es la cabecera."""
    filas = [f[4:-5].split("|") for f in m[0].strip().splitlines()]
    return ('<div class="tabla"><table>\n' + "\n".join(
        "<tr>" + "".join(f'<th scope="col">{c.strip()}</th>' if i == 0 else f"<td>{c.strip()}</td>" for c in fila) + "</tr>"
        for i, fila in enumerate(filas)) + "\n</table></div>\n")


def con_formato(texto):
    """Escapa el texto y convierte **negrita**, *cursiva*, _cursiva_ y ==resaltado verde==."""
    texto = html.escape(texto, quote=False)
    texto = re.sub(r"==([^=\n]+)==", r"<mark>\1</mark>", texto)
    texto = re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", texto)
    return re.sub(r"\*([^*]+)\*|(?<!\w)_([^_]+)_(?!\w)", lambda m: f"<em>{m[1] or m[2]}</em>", texto)


def enlazar_unidades(unidades, publicados):
    """Cambia los números de capítulo de cada unidad por sus títulos y páginas, en el orden del manual."""
    numeros = {n for n, _, _ in publicados}
    for u in unidades:
        for n in u["manual"]:
            if n not in numeros:
                error(CONTENIDO / "problemas" / "unidades.md", None,
                      f"Unidad {u['n']}: el capítulo {n} del manual no existe o no está publicado")
        u["manual"] = [(titulo, archivo + ".html") for n, titulo, archivo in publicados if n in u["manual"]]


def escribir_lectura(destino, titulo, rotulo, seccion, enlaces, cuerpo, estilos="", ruta_unidad=None):
    """Página de lectura con índice lateral. La usan Problemas filosóficos y el manual."""
    nav = navegacion(destino) if enlaces is None else "".join(f'<a class="action" href="{h}"' + (' aria-current="true"' if t == "Apuntes" else "")
                  + f">{t}</a>" for h, t in enlaces)
    texto = insertar_pizarra(leer_plantilla("lectura.html"), ruta_unidad, seccion=("problemas.html", "Problemas filosóficos"))
    descripcion = ("Índice del manual de Historia de la Filosofía, por épocas y autores." if destino == "manual.html" else
                   f"{titulo.partition(' · ')[0]}. Materiales de Filosofía para 1.º de Bachillerato.")
    for marca, valor in {"TITULO": html.escape(titulo), "DESCRIPCION": html.escape(descripcion), "ROTULO": f'<span class="topic">{rotulo}</span>' if rotulo else "", "SECCION": seccion, "NAV": nav,
                         "CUERPO": cuerpo}.items():
        texto = texto.replace("{{" + marca + "}}", valor)
    if estilos:
        texto = texto.replace("</style>", estilos + "</style>", 1)
    guardar(RAIZ / "apps" / destino, texto)


def leer_manual():
    """Índice del manual: épocas (##), bloques (###) y capítulos, con enlace si ya tienen página."""
    ruta = CONTENIDO / "manual" / "indice.md"
    epocas, siguiente = [], 1
    destinos = set()
    for i, linea in enumerate(leer(ruta).splitlines(), 1):
        linea = linea.strip()
        m = re.match(r"(\d+)\. ([^|]+?)(?: \| ([\w-]+))?$", linea)
        if linea.startswith("## "):
            epocas.append((linea[3:], []))
        elif linea.startswith("### ") and epocas:
            epocas[-1][1].append((linea[4:], []))
        elif m and epocas:
            if int(m[1]) != siguiente:
                error(ruta, i, f"se esperaba el capítulo {siguiente}")
            siguiente = int(m[1]) + 1
            destino = m[3] or f"capitulo-{int(m[1]):02}"
            if destino.casefold() in destinos:
                error(ruta, i, f"Destino repetido en el manual: {destino}")
            destinos.add(destino.casefold())
            if not epocas[-1][1]:
                epocas[-1][1].append(("", []))
            epocas[-1][1][-1][1].append((int(m[1]), m[2], m[3]))
        elif re.match(r"\d", linea):
            error(ruta, i, "Escribe «5. Platón» o «5. Platón | platon» bajo una época «##»")
    return epocas


# Apartados de las fichas que conservan su dirección anterior.
ANCLAS = {"platon": {"Biografía de Platón": "socrates", "Política": "politica",
                     "Antropología": "antropologia", "Epistemología": "epistemologia",
                     "Metafísica y ontología": "metafisica", "Pedagogía": "pedagogia", "Ética": "etica"}}


def escribir_manual(epocas):
    indice, secciones = [], []
    pendientes = False
    for k, (epoca, bloques) in enumerate(epocas, 1):
        indice.append(f'<a href="#epoca-{k}">{html.escape(epoca)}</a>')
        partes = [f'<section id="epoca-{k}">', f"<h2>{html.escape(epoca)}</h2>"]
        for bloque, capitulos in bloques:
            if bloque:
                partes.append(f"<h3>{html.escape(bloque)}</h3>")
            partes.append(f'<ol class="capitulos" start="{capitulos[0][0]}">' if capitulos else "<ol>")
            for n, nombre, archivo in capitulos:
                pendientes |= not archivo
                nombre = html.escape(nombre)
                contenido = f'<a href="{archivo}.html">{nombre}</a>' if archivo else (
                    f'<a href="capitulo-{n:02}.html" style="text-decoration-style:dotted" '
                    f'aria-label="{nombre} (en preparación)">{nombre}</a>')
                partes.append(f"<li><span>{n}</span><span>{contenido}</span></li>")
            partes.append("</ol>")
        secciones.append("\n".join(partes + ["</section>"]))
    escribir_lectura("manual.html", "Manual · Historia de la Filosofía", "", titulo_cabecera("Historia de la filosofía"),
                     None,
                     '<h1>Índice</h1>\n'
                     + ('<p class="nota">El subrayado de puntos indica que el capítulo está en preparación. Puedes abrir su portada.</p>\n' if pendientes else '')
                     + '<div class="layout"><aside>\n<p>Épocas</p>\n'
                     f'<nav id="indice" aria-label="Épocas">{"".join(indice)}</nav>\n'
                     '<div class="buscador" hidden><label for="buscar">Buscar en el manual</label>'
                     '<input id="buscar" type="search" placeholder="Concepto, autor u obra" autocomplete="off" spellcheck="false">'
                     '<p id="estado" role="status"></p></div>\n</aside>\n<article>\n<div id="resultados" hidden></div>\n'
                     + "\n".join(secciones) + "\n</article></div>\n<script>\n"
                     + leer(RAIZ / "plantillas" / "buscador-manual.js") + "</script>",
                     leer(RAIZ / "plantillas" / "buscador-manual.css") + leer(RAIZ / "plantillas" / "indice-manual.css"))
    guardar(RAIZ / "apps" / "manual-buscador.js", buscador.datos(epocas, CONTENIDO, ANCLAS))


def esquemas_de_unidad(n, mapas, presentaciones):
    """Presentaciones, láminas y esquema interactivo de la unidad, cada uno en una pestaña: (id, título, HTML)."""
    carpeta = CONTENIDO / "problemas" / "esquemas" / f"unidad-{n:02d}"
    vistas = []

    def marco(titulo, url, enlace):
        return (f'<iframe title="{html.escape(titulo)}" src="{url}" loading="lazy" allowfullscreen></iframe>'
                f'<a class="abrir" href="{url}" target="_blank" rel="noopener noreferrer">{enlace} ↗</a>')

    fuentes = sorted(presentaciones.get(n, {}))
    for k, nombre in enumerate(fuentes, 1):
        titulo = nombre.removesuffix(".html")
        vistas.append(("presentacion" + (f"-{k}" if k > 1 else ""), "Presentación" if len(fuentes) == 1 else titulo,
                       marco("Presentación · " + titulo, f"presentaciones/unidad-{n:02d}/{quote(nombre)}",
                             "Abrir la presentación en otra pestaña")))
    def lamina(f, titulo):
        url = "../" + quote(f.relative_to(RAIZ).as_posix())
        descarga = "data:image/svg+xml;base64," + base64.b64encode(f.read_bytes()).decode() if f.suffix == ".svg" else url
        return (f'<a class="lamina" href="{url}" target="_blank" rel="noopener noreferrer">'
                f'<img src="{url}" alt="{html.escape(titulo)}"><span>Ver a tamaño completo ↗</span></a>'
                f'<a class="abrir" href="{descarga}" download="{html.escape(f.name)}">Descargar esquema ↓</a>')

    k = 0
    for f in sorted(carpeta.glob("*")):
        if f.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".svg"}:
            k += 1
            if n == 1 and k == 4:
                k += 1  # Reservado para el enlace original del mapa.
            titulo = f.stem
            if f.suffix == ".svg" and (m := re.search(r"<title>([^<]+)</title>", leer(f))):
                titulo = html.unescape(m[1])
            vistas.append((f"esquema-{k}", titulo, lamina(f, titulo)))
    if n in mapas:
        url = f"esquemas-interactivos/unidad-{n:02d}.html"
        # La primera unidad tenía tres láminas antes del mapa. Conservamos su enlace.
        vistas.append(("esquema-4" if n == 1 else f"esquema-{k + 1}", "Esquema interactivo",
                       marco("Esquema interactivo", url, "Abrir el esquema en otra pestaña")))
    return vistas


def escribir_guia_primero(actividad, destino):
    archivo, nombre = GUIAS[destino]
    ruta = CONTENIDO / "problemas" / f"ayuda-{actividad}.md"
    inicio, bloques = trocear(leer(ruta).splitlines(), "## ")
    indice, paneles = [], []
    for n, (_, titulo, lineas) in enumerate(bloques, 1):
        etiqueta = f"{n}. {html.escape(titulo)}"
        indice.append(f'<a href="#paso-{n}">{etiqueta}</a>')
        parrafos = []
        for linea in filter(None, lineas):
            clase = ' class="criterio"' if linea.startswith("> ") else ""
            parrafos.append(f'<p{clase}>{con_formato(linea.removeprefix("> "))}</p>')
        paneles.append(f'<section id="paso-{n}"><h2>{etiqueta}</h2>'
                       + "\n".join(parrafos) + '</section>')
    texto = leer_plantilla("guia-problemas.html")
    for marca, valor in {
        "TITULO": nombre, "DESTINO": destino,
        "VOLVER": "Volver al comentario" if actividad == "comentario" else "Volver al vocabulario",
        "NAV": navegacion(archivo),
        "INTRO": "".join(f"<p>{con_formato(l)}</p>" for _, l in inicio if l),
        "INDICE": "\n".join(indice), "PASOS": "\n".join(paneles),
    }.items():
        texto = texto.replace("{{" + marca + "}}", valor)
    guardar(RAIZ / "apps" / archivo, texto)


def escribir_portada_problemas(unidades):
    portada = leer_plantilla("problemas.html")
    tarjetas = []
    for u in unidades:
        numero = f'{u["n"]:02d}'
        dibujo = f"unidad-{numero}" if u["n"] <= 6 else "unidad-01"
        interior = (
            f'<svg class="dibujo" viewBox="0 0 72 64" aria-hidden="true"><use href="#{dibujo}"/></svg>'
            f'<span class="numero">{numero}</span>'
            f'<h3>{html.escape(u["nombre"])}</h3><p>{html.escape(u["descripcion"])}</p>'
        )
        if u["apartados"]:
            tarjetas.append(f'<li><a href="problemas-{numero}.html">{interior}</a></li>')
        else:
            tarjetas.append(f'<li><div>{interior}<small>Próximamente</small></div></li>')
    portada = portada.replace("{{NAV}}", navegacion("problemas.html"))
    guardar(RAIZ / "apps" / "problemas.html", portada.replace("{{UNIDADES}}", "\n".join(tarjetas)))


def portadilla_unidad(u):
    """Cabecera de la unidad con el dibujo y los colores de su tarjeta en la portada de 1.º."""
    portada = leer(RAIZ / "plantillas" / "problemas.html")
    n = u["n"] if u["n"] <= 6 else 1
    dibujo = re.search(rf'<g id="unidad-{n:02d}">(.*?)</g>', portada, re.S)[1].strip()
    colores = re.search(rf'\.unidades li{"" if n == 1 else rf":nth-child\({n}\)"} \{{ (--fondo:[^}}]+?) \}}', portada)[1]
    return (f'<div class="hero" style="{colores}"><div class="retratos"><span>'
            f'<svg class="dibujo" viewBox="0 0 72 64" aria-hidden="true">{dibujo}</svg></span></div>'
            f'<div><small>Unidad {u["n"]}</small><h1>{html.escape(u["nombre"])}</h1>'
            f'<span class="fechas">{html.escape(u["descripcion"])}</span></div></div>\n')


def escribir_problemas(unidades, tests, mapas, presentaciones):
    estilos = leer(RAIZ / "plantillas" / "unidad.css") + leer(RAIZ / "plantillas" / "portadilla.css") + leer(RAIZ / "plantillas" / "pie-manual.css") + leer(RAIZ / "plantillas" / "movil-unidad.css")
    publicadas = [(u["n"], u["nombre"], f'problemas-{u["n"]:02d}') for u in unidades if u["apartados"]]
    pies = manual_capitulos.pies_lectura(publicadas, "Unidades de Problemas filosóficos")

    busqueda = []
    for unidad in unidades:
        for k, (titulo, bloques) in enumerate(unidad["apartados"], 1):
            texto = " ".join(x for e, x in bloques if e != "tr").replace("*", "").replace("_", "").replace("==", "")
            busqueda.append([unidad["n"], unidad["nombre"], k, titulo, texto])
    guardar(RAIZ / "apps" / "problemas-buscador.js",
            "const apartadosPrimero = " + json.dumps(busqueda, ensure_ascii=False) + ";\n"
            + leer(RAIZ / "plantillas" / "titulo-manual.js") + leer(RAIZ / "plantillas" / "buscador-unidad.js"))

    def pagina(destino, titulo, cuerpo, rotulo="", seccion="Problemas de filosofía", css=""):
        unidad = re.match(r"problemas-(\d+)", destino)
        enlaces = [(ruta + (f"#unidad-{int(unidad[1])}" if unidad and ruta != "problemas.html" else ""), nombre)
                   for ruta, nombre in SECCIONES_PRIMERO]
        if unidad and destino != f"problemas-{unidad[1]}.html":  # Los esquemas vuelven a su unidad.
            enlaces[0] = (f"problemas-{unidad[1]}.html", "Apuntes")
        escribir_lectura(destino, f"{titulo} · Problemas de filosofía", rotulo,
                         html.escape(seccion) if rotulo else titulo_cabecera(seccion),
                         [*enlaces, ("../index.html", "← Inicio")], cuerpo, css,
                         f"Unidad {int(unidad[1])}. {html.escape(titulo)}" if unidad and not rotulo else None)

    escribir_portada_problemas(unidades)

    for u in unidades:
        if not u["apartados"]:
            continue
        indice, secciones = [], []
        ruta = CONTENIDO / "problemas" / f"unidad-{u['n']:02d}-resumenes.md"
        resumenes = [l.strip() for l in leer(ruta).splitlines() if l.strip()] if ruta.exists() else []
        if resumenes and len(resumenes) != len(u["apartados"]):
            error(ruta, None, "Se necesita un resumen por apartado")
        for k, (titulo, bloques) in enumerate(u["apartados"], 1):
            indice.append(f'<a href="#apartado-{k}">{html.escape(titulo)}</a>')
            contenido = "\n".join(f"<{e}>{con_formato(x)}</{e}>" for e, x in bloques)
            contenido = re.sub(r"(?:^<tr>.*</tr>\n?)+", tabla_html, contenido, flags=re.M)
            contenido = re.sub(r"(?:^<li>.*</li>\n?)+", lambda m: f"<ul>\n{m[0].rstrip()}\n</ul>\n", contenido, flags=re.M)
            if resumenes:
                contenido += (f'\n<details><summary>{html.escape(titulo)}</summary>'
                              f'<p>{con_formato(resumenes[k-1])}</p></details>')
            secciones.append(f'<section id="apartado-{k}">\n<h2>{html.escape(titulo)}</h2>\n{contenido}\n</section>')
        clave = f'problemas-{u["n"]:02d}'
        exportar_unidad(RAIZ / "apps" / "word" / f"{clave}.docx", f'Unidad {u["n"]}. {u["nombre"]}', u["apartados"])
        vistas = esquemas_de_unidad(u["n"], mapas, presentaciones)
        if vistas:
            pestanas = "".join(f'<a href="#{i}">{html.escape(t)}</a>' for i, t, _ in vistas)
            paneles = "\n".join(f'<figure id="{i}">{x}</figure>' for i, _, x in vistas)
            pagina(f"{clave}-esquemas.html", f'Esquemas de la unidad {u["n"]}',
                   f'<div class="layout esquemas"><aside>\n<nav id="pestanas" aria-label="Esquemas">{pestanas}</nav>\n'
                   f'<div class="recursos"><a href="{clave}.html">← Volver a la unidad</a></div>\n</aside>\n'
                   f'<article>\n{paneles}\n</article></div>\n<script>\n'
                   + leer(RAIZ / "plantillas" / "pestanas.js") + "</script>",
                   f'Esquemas · Unidad {u["n"]}', u["nombre"])
        # Los recursos sin contenido se ven en gris, como los enlaces pendientes de Apuntes.
        test = tests.get(u["n"])
        ruta_resumen = CONTENIDO / "problemas" / f"unidad-{u['n']:02d}-resumen.md"
        general = leer(ruta_resumen).strip() if ruta_resumen.exists() else ""
        enlaces_visores = "".join(
            f'<a href="{clave}-esquemas.html#{ident}">{html.escape(nombre)} →</a>'
            for ident, nombre, _ in vistas if ident.startswith("presentacion") or nombre == "Esquema interactivo")
        recursos = ('<div class="recursos" id="panel-recursos" role="group" aria-label="Recursos de la unidad">'
            f'<a href="word/{clave}.docx" download="Problemas-filosoficos-unidad-{u["n"]:02d}.docx">'
            f'Descargar unidad {u["n"]} en Word ↓</a>'
            + ('<a href="#resumen">' if general or resumenes else '<a aria-disabled="true">') + 'Resumen →</a>'
            + enlaces_visores
            + (f'<a href="{clave}-esquemas.html#{laminas[0]}">Esquemas →</a>'
               if (laminas := [i for i, _, x in vistas if 'class="lamina"' in x]) else
               '' if vistas else '<a aria-disabled="true">Esquemas →</a>')
            + ('<a id="test-link" href="#test">' if test else '<a aria-disabled="true">')
            + 'Test de autoevaluación →</a><div id="notas"></div>'
            '</div>')
        capitulos = u["manual"]
        enlaces_manual = manual_capitulos.desplegable("Ampliación", capitulos)
        resumen = ""
        if general or resumenes:
            parrafos = "\n".join(f'<p>{con_formato(p.strip())}</p>' for p in general.splitlines() if p.strip()) if general else "".join(
                f'<h2>{html.escape(t)}</h2><p>{con_formato(r)}</p>'
                for (t, _), r in zip(u["apartados"], resumenes)
            )
            resumen = (f'<div id="resumen">{parrafos}'
                       '<a class="enlace" href="#apartado-1">← Volver a la unidad</a></div>')
        datos = json.dumps({"unidad": u["n"], "preguntas": test},
                           ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        quiz = ('\n<section hidden id="quiz" aria-label="Test de autoevaluación"></section>\n'
                f'<script id="test-datos" type="application/json">{datos}</script>\n<script>\n'
                + leer(RAIZ / "plantillas" / "test.js") + "</script>") if test else ""
        opciones = "".join(
            f'<option value="{archivo}.html"{" selected" if archivo == clave else ""}>{n}. {html.escape(nombre)}</option>'
            for n, nombre, archivo in publicadas)
        pagina(f'{clave}.html', u["nombre"],
               '<div class="layout"><aside data-panel=""><label for="selector">Unidad</label>'
               f'<select id="selector">{opciones}</select>'
               '<div class="mobile-tools">'
               '<button type="button" data-panel="indice" aria-controls="panel-indice" aria-expanded="false">Índice</button>'
               '<button type="button" data-panel="recursos" aria-controls="panel-recursos" aria-expanded="false">Recursos</button>'
               '<button type="button" data-panel="buscar" aria-controls="panel-buscar" aria-expanded="false">Buscar</button></div>'
               '<details class="temario" id="panel-indice" open><summary>Índice de la unidad</summary>'
               f'<nav id="indice" aria-label="Contenido">{"".join(indice)}</nav></details>{recursos}{enlaces_manual}'
               '<div role="search" id="panel-buscar"><label for="buscar">Buscar en los apuntes</label>'
               '<input id="buscar" type="search" placeholder="Unidad, autor o palabra clave">'
               '<div role="status" id="cuenta"></div><div id="resultados"></div></div>'
               '</aside><script defer src="problemas-buscador.js"></script><article>'
               + portadilla_unidad(u)
               + resumen + "\n".join(secciones) + f"\n</article>{quiz}</div>" + pies.get(clave, ""),
                       css=estilos + (leer(RAIZ / "plantillas" / "tabla.css") if any('class="tabla"' in s for s in secciones) else ""))


def leer_videos(temas):
    ruta = CONTENIDO / "videos.md"
    titulos = temas.copy()
    videos = {n: [] for n in range(1, len(temas) + 1)}
    tema = None
    for i, linea in enumerate(leer(ruta).splitlines(), 1):
        linea = linea.strip()
        if not linea or linea.startswith("# "):
            continue
        if linea.startswith("## "):
            m = re.match(r"## (\d+)(?:\.|$)", linea)
            tema = int(m[1]) if m else None
            if tema not in videos:
                error(ruta, i, "Número de tema no válido")
            continue
        campos = [parte.strip() for parte in linea.split("|", 2)]
        if tema not in videos or len(campos) < 2 or not campos[0]:
            error(ruta, i, "Escribe Título | Enlace bajo el tema correspondiente")
            continue
        try:
            url = urlsplit(campos[1])
            if url.scheme != "https" or not url.hostname or re.search(r"\s", campos[1]):
                raise ValueError
        except ValueError:
            error(ruta, i, "El vídeo requiere un enlace HTTPS válido")
            continue
        videos[tema].append({"title": campos[0], "url": campos[1],
                             "description": campos[2] if len(campos) == 3 else ""})
    return titulos, videos


def leer_examenes():
    """contenido/examenes.md: «## Año» y, debajo, líneas «Título | archivo.pdf | Descripción»."""
    ruta = CONTENIDO / "examenes.md"
    anios, anio = [], None
    for i, linea in enumerate(leer(ruta).splitlines(), 1):
        linea = linea.strip()
        if not linea or linea.startswith("# "):
            continue
        if anio is None and not linea.startswith("## "):
            continue  # explicación antes del primer año
        if linea.startswith("## "):
            anio = {"titulo": linea[3:].strip(), "examenes": []}
            if not anio["titulo"]:
                error(ruta, i, "falta el año después de «##»")
            anios.append(anio)
            continue
        campos = [c.strip() for c in linea.split("|", 2)]
        if anio is None or len(campos) < 2 or not campos[0] or not campos[1]:
            error(ruta, i, "escribe «Título | archivo.pdf» bajo el año correspondiente")
            continue
        archivo = CONTENIDO / "examenes" / campos[1]
        if "/" in campos[1] or not campos[1].lower().endswith(".pdf"):
            error(ruta, i, "el archivo debe ser un nombre como 2026-ordinaria.pdf, sin carpetas")
        elif not archivo.is_file():
            error(ruta, i, f"no existe contenido/examenes/{campos[1]}")
        else:
            anio["examenes"].append({"titulo": campos[0], "archivo": campos[1],
                                     "kb": round(archivo.stat().st_size / 1024),
                                     "descripcion": campos[2] if len(campos) == 3 else ""})
    anios = [a for a in anios if a["examenes"]]
    for a in anios:
        for e in a["examenes"]:
            EXAMENES[e["archivo"][:-4]] = (f"{e['titulo']} {a['titulo']}", f"../contenido/examenes/{e['archivo']}")
    return anios


def escribir_examenes(anios):
    texto = leer_plantilla("examenes.html")
    bloques = []
    for anio in anios:
        filas = []
        for e in anio["examenes"]:
            descripcion = f'\n<p class="descripcion">{html.escape(e["descripcion"])}</p>' if e["descripcion"] else ""
            filas.append(
                f'<li><p class="titulo"><a href="../contenido/examenes/{html.escape(e["archivo"], quote=True)}" '
                f'target="_blank" rel="noopener">{html.escape(e["titulo"])}</a></p>{descripcion}\n'
                f'<p class="meta">PDF · {e["kb"]} KB</p></li>')
        bloques.append(f'<section>\n<h2>{html.escape(anio["titulo"])}</h2>\n<ul>\n' + "\n".join(filas) + "\n</ul>\n</section>")
    texto = insertar_examen(texto, "examenes.html")
    texto = texto.replace("{{NAV}}", navegacion("examenes.html")).replace("{{LISTA}}", "\n".join(bloques))
    guardar(RAIZ / "apps" / "examenes.html", texto)


def leer_enlaces(temas):
    ruta = CONTENIDO / "enlaces.md"
    tipos = {"Apuntes del libro": "bookLinks", "Ampliación": "extraLinks"}
    enlaces = {clave: {} for clave in tipos.values()}
    vistos = set()
    tema = None
    for i, linea in enumerate(leer(ruta).splitlines(), 1):
        linea = linea.strip()
        if not linea or linea.startswith("# "):
            continue
        if linea.startswith("##"):
            m = re.match(r"## (\d{1,2})(?:\.|$)", linea)
            tema = int(m[1]) if m else None
            if tema not in range(1, len(temas) + 1):
                error(ruta, i, "Número de tema no válido")
                tema = None
            continue
        nombre, barra, url = linea.partition("|")
        clave = tipos.get(nombre.strip())
        if not tema or not barra or not clave:
            error(ruta, i, "Escribe «Apuntes del libro | URL» o «Ampliación | URL» bajo su tema")
            continue
        if (tema, clave) in vistos:
            error(ruta, i, f"Recurso repetido en el tema {tema}: {nombre.strip()}")
            continue
        vistos.add((tema, clave))
        url = url.strip()
        if not url:
            continue
        try:
            partes = urlsplit(url)
            if not url.startswith("https://") or not partes.hostname or re.search(r"[\s|\\]", url):
                raise ValueError
            if partes.username is not None or partes.port == 0:
                raise ValueError
        except ValueError:
            error(ruta, i, "Utiliza una URL HTTPS válida o deja el enlace vacío")
            continue
        enlaces[clave][tema] = url
    return enlaces


def leer_tests(temas, carpeta="tests", prefijo="tema"):
    tests = {}
    for ruta in sorted((CONTENIDO / carpeta).glob("*.json")):
        m = re.fullmatch(prefijo + r"-([0-9]{2})\.json", ruta.name)
        if not m or not 1 <= int(m[1]) <= len(temas):
            error(ruta, None, f"Usa un nombre entre {prefijo}-01.json y {prefijo}-{len(temas):02}.json")
            continue
        try:
            banco = json.loads(leer(ruta))
        except json.JSONDecodeError as exc:
            error(ruta, exc.lineno, f"JSON incorrecto en la columna {exc.colno}. Revisa comas, comillas y cierres")
            continue
        except UnicodeDecodeError:
            error(ruta, None, "Guarda el test con codificación UTF-8")
            continue
        if not isinstance(banco, list) or not banco:
            error(ruta, None, "El test debe ser una lista de preguntas no vacía")
            continue
        for i, ficha in enumerate(banco, 1):
            if not isinstance(ficha, dict):
                error(ruta, None, f"Pregunta {i}: se esperaba un objeto JSON")
                continue
            for campo, nombre in (("q", "enunciado"), ("e", "explicación")):
                if campo == "e" and prefijo == "unidad" and "e" not in ficha:
                    continue  # en 1.º la explicación es opcional
                if not isinstance(ficha.get(campo), str) or not ficha[campo].strip():
                    error(ruta, None, f"Pregunta {i}: falta texto en {campo} ({nombre})")
            opciones = ficha.get("o")
            if not isinstance(opciones, list) or len(opciones) != 4 or not all(
                isinstance(t, str) and t.strip() for t in opciones
            ):
                error(ruta, None, f"Pregunta {i}: incluye cuatro opciones con texto en o")
            if type(ficha.get("a")) is not int or ficha["a"] not in range(4):
                error(ruta, None, f"Pregunta {i}: indica en a la respuesta correcta con un entero de 0 a 3")
        tests[int(m[1])] = banco
    return tests


def leer_cronologia(temas, manual):
    """Resuelve los identificadores y empaqueta los retratos para la consulta sin conexión."""
    carpeta = CONTENIDO / "linea-del-tiempo"
    ruta = carpeta / "autores.json"
    try:
        fichas = json.loads(leer(ruta))
        portadas = json.loads(leer(CONTENIDO / "manual" / "portadas.json"))
        # El mismo WebP identifica al autor en la cronología y su capítulo publicado.
        capitulos = {}
        publicados = set()
        for n, _, enlace in manual_capitulos.capitulos_publicados(manual):
            if enlace != f"capitulo-{n:02}" and enlace not in fichas:
                error(CONTENIDO / "manual" / "indice.md", None,
                      f"Capítulo {n}: usa capitulo-{n:02} o el identificador de un autor de la línea del tiempo")
            publicados.add(enlace)
            retratos = portadas.get(str(n), {}).get("retratos", [])
            for _, archivo, *_ in retratos:
                if archivo not in capitulos or len(retratos) == 1:
                    capitulos[archivo] = enlace + ".html"
        indices = {}
        autores = []
        for clave, ficha in fichas.items():
            indices[clave] = len(autores)
            if not all(isinstance(ficha[c], str) for c in (
                    "nombre", "fecha", "grupo", "pregunta", "texto", "comparacion", "alias")):
                raise ValueError(f"{clave}: revisa los textos de la ficha")
            inicio, fin = ficha["nacimiento"], ficha["muerte"]
            if not isinstance(inicio, int) or (fin is not None and
                    (not isinstance(fin, int) or fin < inicio)):
                raise ValueError(f"{clave}: revisa las fechas")
            if not ficha["temas"] or any(n not in range(1, len(temas)+1) for n in ficha["temas"]):
                raise ValueError(f"{clave}: revisa los enlaces a temas")
            if ficha["color"] not in range(14) or not isinstance(ficha["aproximada"], bool):
                raise ValueError(f"{clave}: revisa el color o la indicación de fecha aproximada")
            imagen = ficha["retrato"]
            if clave in publicados:
                ficha["pagina"] = clave + ".html"
            elif imagen in capitulos:
                ficha["pagina"] = capitulos[imagen]
            if imagen:
                if not re.fullmatch(r"[a-z0-9-]+[.]webp", imagen):
                    raise ValueError(f"{clave}: nombre de retrato no válido")
                foto = (carpeta / "retratos" / imagen).read_bytes()
                if foto[:4] != b"RIFF" or foto[8:12] != b"WEBP":
                    raise ValueError(f"{imagen} no es una imagen WebP")
                ficha["retrato"] = "data:image/webp;base64," + base64.b64encode(foto).decode()
            autores.append(dict(ficha, id=clave))

        ruta = carpeta / "temas.json"
        grupos = json.loads(leer(ruta))
        if len(grupos) != len(temas):
            raise ValueError("Se necesita una lista de grupos por tema")
        usados = set()
        for n, partes in enumerate(grupos, 1):
            if not partes:
                raise ValueError(f"El tema {n} no tiene grupos")
            for parte in partes:
                if not parte or len(set(parte)) != len(parte):
                    raise ValueError(f"Tema {n}: grupo vacío o con nombres repetidos")
                if not any(not fichas[k]["fecha"] for k in parte):
                    raise ValueError(f"Tema {n}: falta un autor para comparar vidas")
                usados.update(parte)
        if usados != set(indices):
            raise ValueError(f"Faltan autores en los temas: {sorted(set(indices) - usados)}")
        rutas = [[[indices[k] for k in parte] for parte in partes] for partes in grupos]
        return {"autores": autores, "routes": rutas}
    except (OSError, KeyError, ValueError, TypeError, AttributeError) as exc:
        error(ruta, None, f"Revisa la línea del tiempo ({exc})")


def leer_presentaciones(temas, base="presentaciones", prefijo="tema"):
    """Comprueba el Markdown antes de generar los HTML portátiles para el alumnado."""
    fuentes = {}
    for ruta in sorted((CONTENIDO / base).glob("*/*.md")):
        m = re.fullmatch(prefijo + r"-([0-9]{2})", ruta.parent.name)
        if not m or not 1 <= int(m[1]) <= len(temas):
            error(ruta, None, f"Usa una carpeta {prefijo}-NN con dos cifras y un número válido")
            continue
        texto = leer(ruta)
        titulo = apartado = ficha = hay_fichas = False
        pendiente = None
        for i, original in enumerate(texto.splitlines(), 1):
            linea = original.strip()
            if not linea or linea == "---":
                continue
            if linea.startswith(("# ", "## ", "### ")) and pendiente:
                error(ruta, pendiente, "Añade al menos una viñeta a la diapositiva")
                pendiente = None
            if linea.startswith("# "):
                titulo = True
            elif linea.startswith("## "):
                apartado, ficha = True, False
            elif linea.startswith("### "):
                if not apartado:
                    error(ruta, i, "Falta el apartado ## antes de esta diapositiva")
                ficha = hay_fichas = True
                pendiente = i
            elif linea.startswith("- "):
                pendiente = None
                if not ficha:
                    error(ruta, i, "Añade un título ### antes de las viñetas")
            elif linea.startswith("[portada]: "):
                if not re.fullmatch(r"data:image/(?:jpeg|png|webp);base64,[A-Za-z0-9+/]+=*", linea[11:].strip()):
                    error(ruta, i, "Usa el editor para cambiar la imagen de portada")
            elif not re.match(r"^(Tema|Fechas|Resumen|Nota):", linea):
                error(ruta, i, "Revisa el encabezado o comienza la viñeta con un guion y un espacio")
        if pendiente:
            error(ruta, pendiente, "Añade al menos una viñeta a la diapositiva")
        if not titulo or not hay_fichas:
            error(ruta, None, "Falta el título # o una diapositiva ###")
        fuentes.setdefault(int(m[1]), {})[ruta.with_suffix(".html").name] = texto
    return fuentes


def generar_presentaciones(fuentes, prefijo="tema", seccion="Historia de la Filosofía"):
    plantilla = leer_plantilla("presentacion.html").replace("Historia de la Filosofía", seccion)
    plantilla = plantilla.replace("{{FORMATO}}", leer(RAIZ / "plantillas" / "formato.js"))
    for numero, grupo in fuentes.items():
        carpeta = RAIZ / "apps" / "presentaciones" / f"{prefijo}-{numero:02d}"
        carpeta.mkdir(parents=True, exist_ok=True)
        for nombre, texto in grupo.items():
            datos = json.dumps(texto, ensure_ascii=False).replace("<", "\\u003c")
            guardar(carpeta / nombre, plantilla.replace("{{FUENTE}}", datos))




def leer_esquemas_interactivos(temas, carpeta="esquemas-interactivos", prefijo="tema"):
    mapas = {}
    for ruta in sorted((CONTENIDO / carpeta).glob("*.md")):
        m = re.fullmatch(prefijo + r"-(\d{2})\.md", ruta.name)
        if not m or not 1 <= int(m[1]) <= len(temas):
            error(ruta, None, f"Usa {prefijo}-NN.md con un número existente.")
            continue
        texto = leer(ruta)
        if not re.search(r"^#[ \t]+\S", texto, re.M):
            error(ruta, None, "Falta el título del esquema (# Título).")
            continue
        mapas[int(m[1])] = texto
    return mapas


def generar_esquemas_interactivos(mapas, prefijo="tema"):
    destino = RAIZ / "apps" / "esquemas-interactivos"
    destino.mkdir(parents=True, exist_ok=True)
    base = RAIZ / "plantillas"
    plantilla = leer_plantilla("esquema.html")
    vista = leer(base / "esquema-unidad.js") if prefijo == "unidad" else ""
    plantilla = plantilla.replace("{{VISTA_UNIDAD}}", vista)
    plantilla = plantilla.replace("{{LECTOR}}", leer(base / "esquema.js"))
    plantilla = plantilla.replace("{{NOTAS}}", leer(base / "notas-esquema.css"))
    bibliotecas = leer(base / "markmap.json").replace("<", "\\u003c")
    plantilla = plantilla.replace("{{ASSETS}}", bibliotecas)
    for n, texto in mapas.items():
        datos = json.dumps(texto, ensure_ascii=False).replace("<", "\\u003c")
        guardar(destino / f"{prefijo}-{n:02d}.html", plantilla.replace("{{FUENTE}}", datos))


def main():
    temas = leer_temas()
    titulos_multimedia, videos = leer_videos(temas)
    examenes = leer_examenes()
    titulos = leer_temas("titulos-apuntes.md")
    ruta = CONTENIDO / "simulador.txt"
    cuestiones = [linea.strip() for linea in leer(ruta).splitlines() if linea.strip()]
    if len(cuestiones) != len(temas):
        error(ruta, None, "Debe haber una cuestión de actualidad por tema, en orden")
    if len(titulos) != len(temas):
        error(CONTENIDO / "titulos-apuntes.md", None, "Debe haber un título completo por tema")
    comentarios = reunir("comentarios", leer_comentarios, temas)
    vocabulario = reunir("vocabulario", leer_vocabulario, temas)
    redacciones = reunir("redacciones", lambda r, t: leer_fichas(r, t, "redaccion"), temas)
    actualidad = reunir("actualidad", lambda r, t: leer_fichas(r, t, "actualidad"), temas)
    apuntes = reunir("apuntes", lambda r, t: leer_fichas(r, t, "apunte"), temas)
    enlaces = leer_enlaces(temas)
    tests = leer_tests(temas)
    mapas = leer_esquemas_interactivos(temas)
    presentaciones = leer_presentaciones(temas)
    problemas = leer_problemas()
    textos_primero = reunir("problemas/comentarios", leer_comentarios, problemas, "unidad")
    for texto in textos_primero:
        if len(texto["answer"]) > 2:
            error(None, None, f'Comentario {texto["id"]} de 1.º: solo se admiten 1.1 y 1.2.')
    conceptos_primero = reunir("problemas/vocabulario", leer_vocabulario, problemas, "unidad")
    tests_problemas = leer_tests(problemas, "problemas/tests", "unidad")
    presentaciones_problemas = leer_presentaciones(problemas, "problemas/presentaciones", "unidad")
    mapas_problemas = leer_esquemas_interactivos(problemas, "problemas/esquemas", "unidad")
    manual = leer_manual()
    enlazar_unidades(problemas, manual_capitulos.capitulos_publicados(manual))
    cronologia = leer_cronologia(temas, manual)
    pies = manual_capitulos.pies_manual(manual)
    paginas_manual, temas_por_capitulo = manual_capitulos.preparar(
        manual, pies, CONTENIDO / "manual", RAIZ / "apps" / "word", leer_plantilla("capitulo.html"), navegacion, con_formato, error, temas, ANCLAS)
    comprobar_ids(redacciones + actualidad, "redacciones y actualidad")
    if errores:
        print("No se ha cambiado nada. Hay que corregir esto:\n", file=sys.stderr)
        print("\n".join(errores), file=sys.stderr)
        sys.exit(1)

    for banco in (comentarios, textos_primero):
        posiciones = {}
        for e in banco:
            n = e["topics"][0]
            posiciones[n] = posiciones.get(n, 0) + 1
            e["code"] = f"{n}.{posiciones[n]}"
    campos = ("id", "code", "topics", "original", "referenceIndex", "source", "answer", "pau")
    comentarios = [{k: e[k] for k in campos if k in e} for e in comentarios]

    CUANTOS.update({"redacciones": len(redacciones) + len(actualidad), "apuntes": len(apuntes)})
    print(f"{len(comentarios)} textos de comentario, {len(vocabulario)} entradas de vocabulario, "
          f"{len(redacciones)} redacciones, {len(actualidad)} cuestiones de actualidad, {len(apuntes)} apuntes")
    ok = escribir_app("comentario-texto-pau.html", "comentario-texto-pau.html",
                      {"topics": temas, "entries": comentarios})
    ok = escribir_app("vocabulario-filosofia-pau.html", "vocabulario-filosofia-pau.html",
                      {"topics": temas, "entries": vocabulario}) and ok

    ok = escribir_app("banco.html", "redacciones.html", {
        "topics": temas,
        "kinds": [{"id": "redaccion", "singular": "Redacción", "plural": "Redacción"},
                  {"id": "actualidad", "singular": "Cuestión de actualidad", "plural": "Cuestiones de actualidad"}],
        "vacio": "Todavía no hay redacciones publicadas.",
        "entries": redacciones + actualidad,
    }, {
        "TITULO": "Redacción y actualidad PAU",
        "PLACEHOLDER": "Título, tema o palabra clave",
    }) and ok
    ok = escribir_app("banco.html", "apuntes.html", {
        "topics": temas,
        "kinds": [{"id": "apunte", "singular": "Apuntes", "plural": "Apuntes"}],
        "vacio": "Todavía no hay apuntes publicados.",
        "capitulos": manual_capitulos.enlaces_por_tema(manual, temas_por_capitulo),
        "entries": apuntes,
        "tests": tests,
        **enlaces,
        "noteTitles": titulos,
    }, {
        "TITULO": "Apuntes de Historia de la filosofía",
        "CABECERA": "Apuntes de Hª filosofía",
        "PLACEHOLDER": "Tema, autor o palabra clave",
    }) and ok
    generar_presentaciones(presentaciones)
    generar_presentaciones(presentaciones_problemas, "unidad", "Problemas filosóficos")
    generar_esquemas_interactivos(mapas)
    generar_esquemas_interactivos(mapas_problemas, "unidad")
    ok = escribir_app("linea-del-tiempo.html", "linea-del-tiempo.html", cronologia) and ok
    esquemas = {}
    for n in range(1, len(temas) + 1):
        carpeta = CONTENIDO / "esquemas" / f"tema-{n:02d}"
        esquemas[n] = [f.name for f in sorted(carpeta.glob("*"))
                       if f.is_file() and f.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".pdf", ".html"}]
        primero = sorted(presentaciones.get(n, {}))
        esquemas[n] = primero + [f for f in esquemas[n] if f not in primero]
    ok = escribir_app("videos.html", "videos.html",
                      {"topics": titulos_multimedia, "videos": videos},
                      {"TITULO": "Materiales multimedia"}) and ok
    ok = escribir_app("videos.html", "esquemas.html",
                      {"topics": titulos_multimedia, "esquemas": esquemas, "mapas": sorted(mapas),
                       "presentaciones": {n: list(grupo) for n, grupo in presentaciones.items()}},
                      {"TITULO": "Esquemas"}) and ok
    ok = escribir_app("simulador.html", "simulador.html", {
        "texts": [{k: e[k] for k in ("id", "original", "topics")} for e in comentarios],
        "terms": [{k: e[k] for k in ("id", "concept", "attribution", "topics")} for e in vocabulario],
        "models": [{"id": e["id"], "topic": e["topics"][0], "kind": e["kind"], "title": e["title"]}
                   for e in redacciones + actualidad],
        "essays": [{"id": n, "title": titulo, "question": pregunta}
                   for n, (titulo, pregunta) in enumerate(zip(titulos, cuestiones), 1)],
    }) and ok
    escribir_examenes(examenes)
    escribir_problemas(problemas, tests_problemas, mapas_problemas, presentaciones_problemas)
    for actividad, plantilla, entradas in (
        ("comentario", "comentario-texto-pau.html", textos_primero),
        ("vocabulario", "vocabulario-filosofia-pau.html", conceptos_primero),
    ):
        destino = f"problemas-{actividad}.html"
        ok = escribir_app(plantilla, destino, {
            "topics": [u["nombre"] for u in problemas], "entries": entradas,
        }) and ok
        escribir_guia_primero(actividad, destino)
    for destino, pagina in paginas_manual.items():
        guardar(RAIZ / "apps" / destino, pagina)
    escribir_manual(manual)
    CUANTOS.update({"examenes": len(examenes)})
    escribir_portada()
    if errores or not ok:
        print("\n".join(errores), file=sys.stderr)
        sys.exit(1)

    exportar(RAIZ / "apps" / "word", temas, titulos, apuntes)
    comprobar_enlaces(RAIZ, error, temas, tests)
    comprobar_recursos(RAIZ, error, temas, mapas, mapas_problemas, presentaciones, presentaciones_problemas)
    if errores:
        print("Hay errores de navegación o de recursos. Corrígelos antes de publicar:\n", file=sys.stderr)
        print("\n".join(errores), file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
