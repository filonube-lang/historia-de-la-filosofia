"""Comprobaciones del sitio estático y de los recursos que carga JavaScript."""
from html.parser import HTMLParser
import json
import os
import re
from urllib.parse import unquote, urlsplit


class Pagina(HTMLParser):
    def __init__(self, ruta, error):
        super().__init__()
        self.ids = set()
        self.enlaces = []
        self.en_programa = False
        self.programa = ""
        self.unidades = 0
        self.datos = False
        self.entradas = set()
        self.ruta = ruta
        self.error = error

    def handle_starttag(self, tag, attrs):
        self.datos = tag == "script" and dict(attrs).get("id") == "data"
        self.en_programa = tag == "script" and not self.datos
        for clave, valor in attrs:
            if not valor:
                continue
            if clave == "id":
                if valor in self.ids:
                    self.error(self.ruta, self.getpos()[0], f"Identificador repetido: {valor}")
                self.ids.add(valor)
            if clave in ("src", "href", "poster") and not valor.startswith("data:"):
                self.enlaces.append((valor, self.getpos()[0]))

    def handle_data(self, datos):
        if self.datos:
            banco = json.loads(datos)
            if isinstance(banco, dict):
                self.entradas.update(e["id"] for e in banco.get("entries", []))
                self.unidades = len(banco.get("topics", []))
        elif self.en_programa:
            self.programa += datos

    def handle_endtag(self, tag):
        if tag == "script":
            self.datos = self.en_programa = False

    def crea_apartado(self, fragmento):
        """El apartado se crea al abrir la página si su nombre aparece entre comillas en el código."""
        return re.search(r"""(["'`])#?""" + re.escape(fragmento) + r"\1", self.programa) is not None


def mismo_nombre(raiz, destino, carpetas):
    """Compara letra a letra: en la web importan las mayúsculas, aunque Windows no las distinga."""
    carpeta = raiz
    for nombre in destino.relative_to(raiz).parts:
        if carpeta not in carpetas:
            carpetas[carpeta] = set(os.listdir(carpeta))
        if nombre not in carpetas[carpeta]:
            return False
        carpeta = carpeta / nombre
    return True


def comprobar_enlaces(raiz, error, temas, tests):
    apps = raiz / "apps"
    paginas = {}
    for ruta in [raiz / "index.html", *sorted(apps.rglob("*.html")),
                 *sorted((raiz / "contenido/esquemas").rglob("*.html"))]:
        pagina = Pagina(ruta, error)
        pagina.feed(ruta.read_text(encoding="utf-8"))
        pagina.close()
        if ruta.parent in (raiz, apps) and "contenido-principal" not in pagina.ids:
            error(ruta, None, "Falta el destino del salto al contenido")
        if ruta.parent == apps / "esquemas-interactivos":
            if not {"assets", "fuente", "mindmap"} <= pagina.ids:
                error(ruta, None, "Faltan elementos del mapa interactivo")
            if any(not url.startswith("#") for url, _ in pagina.enlaces):
                error(ruta, None, "El esquema debe funcionar como archivo autónomo")
        paginas[ruta] = pagina

    total = 0
    carpetas = {}
    for ruta, pagina in paginas.items():
        for enlace, linea in pagina.enlaces:
            partes = urlsplit(enlace)
            if partes.scheme or partes.netloc:
                continue
            total += 1
            # Sin resolve(): en Windows corregiría las mayúsculas y ocultaría el fallo.
            destino = type(ruta)(os.path.normpath(ruta.parent / unquote(partes.path))) if partes.path else ruta
            if not destino.is_relative_to(raiz) or not destino.exists():
                error(ruta, linea, f"Enlace interno roto: {enlace}")
                continue
            if not mismo_nombre(raiz, destino, carpetas):
                error(ruta, linea, f"Mayúsculas o minúsculas distintas de las del archivo: {enlace}")
                continue
            if destino.is_dir():
                destino = destino / "index.html"
                if not destino.is_file():
                    error(ruta, linea, f"Falta el índice de {enlace}")
                    continue
            fragmento = unquote(partes.fragment)
            objetivo = paginas.get(destino)
            if not objetivo or not fragmento or fragmento in objetivo.ids:
                continue
            ruta_app = re.fullmatch(r"(tema|test)-(\d+)", fragmento)
            if ruta_app and destino.parent == apps:
                tipo, numero = ruta_app.groups()
                valido = (int(numero) in tests and destino.name == "apuntes.html"
                          if tipo == "test" else 1 <= int(numero) <= len(temas))
                if not valido:
                    error(ruta, linea, f"Ruta de estudio inexistente: {enlace}")
            elif (unidad := re.fullmatch(r"unidad-(\d+)", fragmento)) and objetivo.unidades:
                if not 1 <= int(unidad[1]) <= objetivo.unidades:
                    error(ruta, linea, f"Unidad inexistente: {enlace}")
            elif objetivo.entradas and fragmento.startswith(("texto-", "concepto-", "e-")):
                identificador = fragmento.split("-", 1)[1]
                if destino.name == "apuntes.html":
                    identificador = re.sub(r"~[0-9]+$", "", identificador)
                if identificador not in objetivo.entradas:
                    error(ruta, linea, f"Entrada inexistente: {enlace}")
            elif fragmento == "contenido-principal" or not objetivo.crea_apartado(fragmento):
                error(ruta, linea, f"No existe el apartado de {enlace}")
    print(f"{total} enlaces internos comprobados en {len(paginas)} páginas")


def comprobar_recursos(raiz, error, temas, mapas, mapas_primero, presentaciones, presentaciones_primero):
    apps = raiz / "apps"
    necesarios = [apps / "word" / f"tema-{n:02d}.docx" for n in range(1, len(temas) + 1)]
    for prefijo, interactivos, grupos in (("tema", mapas, presentaciones),
                                         ("unidad", mapas_primero, presentaciones_primero)):
        for n in interactivos:
            mapa = apps / "esquemas-interactivos" / f"{prefijo}-{n:02d}.html"
            necesarios.append(mapa)
        for n, nombres in grupos.items():
            necesarios.extend(apps / "presentaciones" / f"{prefijo}-{n:02d}" / nombre
                              for nombre in nombres)
    for ruta in necesarios:
        if not ruta.is_file() or not ruta.stat().st_size:
            error(ruta, None, "Recurso ausente o vacío")
