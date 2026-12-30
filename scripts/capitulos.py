"""Generación de todos los capítulos del manual."""
from html import escape
from apuntes_word import exportar_autor
import json
import re


def rotulo_manual(numero, epoca):
    return escape(f"Capítulo {numero} · {epoca}")


def capitulos_publicados(epocas):
    return [(n, titulo, archivo) for _, bloques in epocas
            for _, capitulos in bloques for n, titulo, archivo in capitulos if archivo]


def enlaces_por_tema(epocas, temas_por_capitulo):
    """Invierte los enlaces a Apuntes respetando el orden y los títulos del manual."""
    enlaces = {}
    for _, titulo, archivo in capitulos_publicados(epocas):
        for tema in temas_por_capitulo[archivo]:
            enlaces.setdefault(tema, []).append([titulo, archivo + ".html"])
    return enlaces


def desplegable(titulo, enlaces):
    """Bloque del lateral con enlaces, común a los capítulos y a las unidades de 1.º."""
    if not enlaces:
        return ""
    corta = len(enlaces) <= 3
    lista = [f'<a href="{escape(h)}">{escape(t)}{" →" if corta else ""}</a>' for t, h in enlaces]
    return (f'<details class="temario" id="manual" open>'
            f'<summary>{titulo} ({len(enlaces)})</summary><nav aria-label="{titulo}"'
            + (">" + "".join(lista) if corta else ' class="seguido">' + " ·</span> ".join("<span>" + e for e in lista) + "</span>") + "</nav></details>")


def selector_capitulos(epocas, actual):
    grupos = []
    for epoca, bloques in epocas:
        opciones = "".join(
            f'<option value="{archivo}.html"{" selected" if archivo == actual else ""}>{n}. {escape(titulo)}</option>'
            for _, capitulos in bloques for n, titulo, archivo in capitulos if archivo)
        grupos.append(f'<optgroup label="{escape(epoca)}">{opciones}</optgroup>')
    return "".join(grupos)


def pies_manual(epocas):
    return pies_lectura(capitulos_publicados(epocas), "Capítulos del manual")


def pies_lectura(publicados, etiqueta_nav):
    pies = {}
    for i, (_, _, archivo) in enumerate(publicados):
        enlaces = []
        for j, rel, etiqueta in ((i-1, "prev", "← Anterior"), (i+1, "next", "Siguiente →")):
            if 0 <= j < len(publicados):
                n, titulo, destino = publicados[j]
                enlaces.append(f'<a rel="{rel}" href="{escape(destino)}.html">'
                               f'<span>{etiqueta}</span>{n}. {escape(titulo)}</a>')
        if enlaces:
            pies[archivo] = f'<nav class="pie-manual" aria-label="{escape(etiqueta_nav)}">' + "".join(enlaces) + "</nav>"
    return pies


def preparar(epocas, pies, carpeta, carpeta_word, plantilla, nav, formato, error, temas, anclas):
    portadas = json.loads((carpeta / "portadas.json").read_text(encoding="utf-8"))
    paginas = {}
    temas_por_capitulo = {}
    for epoca, bloques in epocas:
        for _, capitulos in bloques:
            for n, titulo_indice, enlace in capitulos:
                archivo = f"capitulo-{n:02}"
                clave = enlace or archivo
                ruta = carpeta / (archivo + ".md")
                if not ruta.is_file() or str(n) not in portadas:
                    error(ruta, None, "Falta el capítulo o su entrada en portadas.json")
                    continue
                portada = portadas[str(n)]
                titulo, _, texto = ruta.read_text(encoding="utf-8").partition("\n")
                if not titulo.startswith("# ") or not titulo[2:].strip():
                    error(ruta, 1, "Falta el título del capítulo")
                if enlace and not re.search(r"^## .+\n\s*[^#>\s]", texto, re.M):
                    error(ruta, None, "No se puede enlazar un capítulo sin apartado y texto")
                if not enlace and texto.strip():
                    error(ruta, None, "Guarda los borradores fuera de la web hasta aprobar el capítulo")
                relacionados = portada.get("temas", [])
                if any(t not in range(1, len(temas) + 1) for t in relacionados):
                    error(carpeta / "portadas.json", None, f"Capítulo {n}: revisa los números de «temas»")
                    relacionados = []
                temas_por_capitulo[clave] = relacionados
                imagenes = []
                for nombre, fichero, *celda in portada["retratos"]:
                    base = "manual" if fichero.endswith(".png") else "linea-del-tiempo"
                    src = f"../contenido/{base}/retratos/{fichero}"
                    estilo = ""
                    if celda:
                        y, x = divmod(celda[0], 3)
                        estilo = f' style="width:300%;transform:translate({-x*100/3:.5f}%,{-y*100/3:.5f}%)"'
                    imagenes.append(f'<span><img src="{escape(src)}" alt="{escape(nombre)}"{estilo}></span>')
                fechas = portada.get("fechas")
                ids = anclas.get(clave, {})
                cuerpo, indice = [], []
                en_lista = en_verde = False
                for i, linea in enumerate([*texto.splitlines(), ""], 2):
                    linea = linea.strip()
                    if linea.startswith("- "):
                        if not en_lista:
                            cuerpo.append("<ul>")
                            en_lista = True
                        cuerpo.append(f"<li>{formato(linea[2:])}</li>")
                        continue
                    if en_lista:
                        cuerpo.append("</ul>")
                        en_lista = False
                    if not linea or linea.startswith("Referencia |"):
                        continue
                    if linea.startswith(":::"):
                        marca = " ".join(linea[3:].split())
                        if marca != ("" if en_verde else "verde"):
                            error(ruta, i, "El recuadro verde se abre con «::: verde» y se cierra con «:::»")
                            continue
                        cuerpo.append("</div>" if en_verde else '<div class="verde">')
                        en_verde = not en_verde
                        continue
                    if en_verde and linea.startswith(("## ", "> ")):
                        error(ruta, i, "Cierra el recuadro verde con «:::» antes del título o del resumen")
                        en_verde = False
                    if linea.startswith("## "):
                        # Las direcciones publicadas empiezan por #apartado-0.
                        ancla = ids.get(linea[3:], f"apartado-{len(indice)}")
                        numero = len(indice) + 1
                        titulo_bloque = formato(linea[3:])
                        if indice:
                            cuerpo.append("</section>")
                        indice.append(f'<a href="#{ancla}">{numero}. {titulo_bloque}</a>')
                        cuerpo.append(f'<section id="{ancla}"><h2>{numero}. {titulo_bloque}</h2>')
                    elif linea.startswith("### "):
                        cuerpo.append(f"<h3>{formato(linea[4:])}</h3>")
                    elif linea.startswith("> "):
                        cuerpo.append(f"<details><summary>{titulo_bloque}</summary><p>{formato(linea[2:])}</p></details>")
                    else:
                        cuerpo.append(f"<p>{formato(linea)}</p>")
                if en_verde:
                    error(ruta, None, "Falta «:::» para cerrar el último recuadro verde")
                apuntes = desplegable("Apuntes relacionados", [
                    (f"{t}. {temas[t-1]}", f"apuntes.html#tema-{t}") for t in relacionados])
                nombre = titulo_indice if portada.get("titulo_del_indice") else titulo[2:].strip()
                if enlace and indice:
                    cuerpo.append("</section>")
                    # El Word incluye la lectura sin los desplegables.
                    lectura = "\n".join(l for l in texto.splitlines()
                                        if not l.strip().startswith(("> ", "Referencia |")))
                    exportar_autor(carpeta_word / f"{clave}.docx", nombre, "", [lectura])
                destino = clave + ".html"
                marcas = {
                    "TITULO": escape(nombre), "NUMERO": str(n),
                    "NAV": nav(destino),
                    "PIE_MANUAL": pies.get(clave, ""),
                    "ROBOTS": "" if enlace else '<meta name="robots" content="noindex">',
                    "RETRATOS": "".join(imagenes) or f"<span>{n}</span>",
                    "ROTULO": rotulo_manual(n, epoca),
                    "FECHAS": f'<span class="fechas">{escape(fechas)}</span>' if fechas else "",
                    "CAPITULOS": selector_capitulos(epocas, clave),
                    "LATERAL": ('<details class="temario" open><summary>Índice del capítulo</summary>'
                                '<nav id="indice" aria-label="Índice del capítulo">' + "".join(indice) + '</nav></details>'
                                f'<div class="recursos"><a href="word/{clave}.docx" download>'
                                f'Descargar capítulo {n} en Word ↓</a></div>{apuntes}') if enlace else '<nav id="indice"></nav>',
                    "LECTURA": "\n".join(cuerpo) if enlace else '<p class="estado">Capítulo en preparación.</p>',
                }
                paginas[destino] = re.sub(r"\{\{(\w+)\}\}", lambda m: marcas[m[1]], plantilla)
    return paginas, temas_por_capitulo
