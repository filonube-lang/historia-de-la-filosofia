"""Datos del buscador del manual: el texto de todos los capítulos, por apartados."""
import json
import re


def _sin_marcas(texto):
    texto = texto.replace("**", "")
    return re.sub(r"\*([^*]+)\*|(?<!\w)_([^_]+)_(?!\w)", lambda m: m[1] or m[2], texto)


def _apartados(texto, anclas):
    """[ancla, título, subtítulos, términos en negrita, texto] de cada bloque «##»."""
    lista = []
    for i, bloque in enumerate(re.split(r"^## ", texto, flags=re.M)[1:]):
        titulo, *lineas = bloque.strip().splitlines()
        titulo = _sin_marcas(titulo.strip())
        subtitulos, negritas, parrafos = [], [], []
        for linea in map(str.strip, lineas):
            # Los resúmenes repiten el texto y están plegados: no se buscan.
            if not linea or linea.startswith(("> ", "Referencia |")):
                continue
            if linea.startswith("### "):
                subtitulos.append(_sin_marcas(linea[4:]))
                continue
            negritas += [_sin_marcas(t) for t in re.findall(r"\*\*([^*]+)\*\*", linea)]
            parrafos.append(_sin_marcas(linea.removeprefix("- ")))
        lista.append([anclas.get(titulo, f"apartado-{i}"), titulo, subtitulos, negritas, "\n".join(parrafos)])
    return lista


def datos(epocas, contenido, anclas):
    """Guion que carga el índice del manual cuando alguien empieza a buscar."""
    capitulos = []
    for _, bloques in epocas:
        for _, lista in bloques:
            for n, titulo, archivo in lista:
                if not archivo:
                    continue
                carpeta = "manual" if archivo.startswith("capitulo-") else "autores"
                texto = (contenido / carpeta / f"{archivo}.md").read_text(encoding="utf-8")
                capitulos.append([n, titulo, archivo, _apartados(texto, anclas.get(archivo, {}))])
    filas = ",\n".join(json.dumps(c, ensure_ascii=False, separators=(",", ":")) for c in capitulos)
    return f"window.TEXTO_MANUAL=[\n{filas}\n];\n"
