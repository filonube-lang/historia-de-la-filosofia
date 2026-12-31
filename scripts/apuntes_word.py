"""Exporta las fichas ya validadas a Word sin dependencias externas."""
import re
from io import BytesIO
from itertools import groupby
from xml.sax.saxutils import escape
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006"
XML = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
TIPOS = f"""<Types xmlns="{PKG}/content-types">
<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
<Default Extension="xml" ContentType="application/xml"/>
""" + "".join(
    f'<Override PartName="/word/{nombre}.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.{tipo}+xml"/>'
    for nombre, tipo in (("document", "document.main"), ("styles", "styles"), ("footer1", "footer"), ("settings", "settings"))
) + "</Types>"


def relaciones(*pares):
    enlaces = "".join(
        f'<Relationship Id="rId{i}" Type="{R}/{tipo}" Target="{ruta}"/>'
        for i, (tipo, ruta) in enumerate(pares, 1)
    )
    return f'<Relationships xmlns="{PKG}/relationships">{enlaces}</Relationships>'


def estilo(clave, nombre, fuente, tam, color, antes, despues, nivel=None, cursiva=False):
    base = ' w:default="1"' if clave == "Normal" else ""
    unido = "" if clave in ("Normal", "Indice", "Pie") else "<w:keepNext/><w:keepLines/>"
    esquema = "" if nivel is None else f'<w:outlineLvl w:val="{nivel}"/>'
    formato = '<w:ind w:firstLine="709"/><w:jc w:val="both"/>' if clave == "Normal" or nivel is not None else ""
    return f"""<w:style w:type="paragraph" w:styleId="{clave}"{base}>
<w:name w:val="{nombre}"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr>{unido}<w:widowControl/><w:spacing w:before="{antes}" w:after="{despues}"
 w:line="{240 if clave == 'Pie' else 259}" w:lineRule="auto"/>{formato}{esquema}</w:pPr>
<w:rPr><w:rFonts w:ascii="{fuente}" w:hAnsi="{fuente}"/>{'<w:i/>' if cursiva else ''}<w:kern w:val="2"/>
<w:color w:val="{color}"/><w:sz w:val="{tam}"/><w:lang w:val="es-ES"/></w:rPr></w:style>"""


AZUL = "215E99"
ESTILOS = f'<w:styles xmlns:w="{W}">' + "".join([
    estilo("Normal", "Normal", "Aptos", 22, "000000", 120, 160),
    estilo("Title", "Title", "Aptos Display", 56, "000000", 120, 80),
    estilo("Heading1", "heading 1", "Aptos Display", 24, AZUL, 240, 80, 0),
    estilo("Heading2", "heading 2", "Aptos Display", 24, AZUL, 240, 80, 1),
    estilo("Heading3", "heading 3", "Aptos", 24, AZUL, 160, 80, 2, True),
    estilo("Tema", "Sección", "Aptos Display", 24, AZUL, 240, 80),
    estilo("Indice", "Índice de temas", "Aptos", 22, AZUL, 120, 160),
    estilo("Pie", "footer", "Aptos", 22, "000000", 0, 0),
]) + "</w:styles>"

AJUSTES = f"""<w:settings xmlns:w="{W}">
<w:autoHyphenation/><w:hyphenationZone w:val="425"/>
<w:compat><w:compatSetting w:name="compatibilityMode" w:uri="http://schemas.microsoft.com/office/word" w:val="15"/></w:compat>
</w:settings>"""

PIE = f"""<w:ftr xmlns:w="{W}"><w:p><w:pPr><w:pStyle w:val="Pie"/>
<w:jc w:val="right"/></w:pPr>
<w:fldSimple w:instr="PAGE"><w:r><w:t>1</w:t></w:r></w:fldSimple>
</w:p><w:p><w:pPr><w:pStyle w:val="Pie"/></w:pPr></w:p></w:ftr>"""


FORMATO = re.compile(r"\*\*([^*\n]+)\*\*|\*([^*\n]+)\*|(?<![^\W_])_([^_\n]+)_(?![^\W_])|\n")


def texto(valor, negrita=False, cursiva=False):
    marca = ("<w:b/>" if negrita else "") + ("<w:i/>" if cursiva else "")
    partes = []

    def agregar(tramo):
        if tramo:
            partes.append(f'<w:r><w:rPr>{marca}</w:rPr><w:t xml:space="preserve">{escape(tramo)}</w:t></w:r>')

    inicio = 0
    for m in FORMATO.finditer(valor):
        agregar(valor[inicio:m.start()])
        if m[0] == "\n":
            partes.append("<w:r><w:br/></w:r>")
        elif m[1]:
            partes.append(texto(m[1], True, cursiva))
        else:
            partes.append(texto(m[2] or m[3], negrita, True))
        inicio = m.end()
    agregar(valor[inicio:])
    return "".join(partes)


def parrafo(valor, clase="Normal", salto=False, destino=None, enlace=None, unir=False, entero=False):
    # El resaltado verde es solo para la web: aquí queda el texto sin marcas.
    contenido = texto(re.sub(r"==([^=\n]+)==", r"\1", valor))
    if enlace:
        contenido = f'<w:hyperlink w:anchor="Tema{enlace}">{contenido}</w:hyperlink>'
    if destino:
        contenido = (f'<w:bookmarkStart w:id="{destino}" w:name="Tema{destino}"/>'
                     + contenido + f'<w:bookmarkEnd w:id="{destino}"/>')
    nueva = "<w:pageBreakBefore/>" if salto else ""
    grupo = ("<w:keepNext/>" if unir else "") + ("<w:keepLines/>" if entero else "")
    return f'<w:p><w:pPr><w:pStyle w:val="{clase}"/>{grupo}{nueva}</w:pPr>{contenido}</w:p>'


def guardar(ruta, cuerpo):
    documento = f"""<w:document xmlns:w="{W}" xmlns:r="{R}"><w:body>{cuerpo}
<w:sectPr><w:footerReference w:type="default" r:id="rId2"/>
<w:pgSz w:w="11906" w:h="16838"/>
<w:pgMar w:top="1417" w:right="1701" w:bottom="1417" w:left="1701"
 w:header="708" w:footer="708" w:gutter="0"/></w:sectPr></w:body></w:document>"""
    archivos = {
        "[Content_Types].xml": TIPOS,
        "_rels/.rels": relaciones(("officeDocument", "word/document.xml")),
        "word/_rels/document.xml.rels": relaciones(("styles", "styles.xml"), ("footer", "footer1.xml"),
                                             ("settings", "settings.xml")),
        "word/styles.xml": ESTILOS,
        "word/settings.xml": AJUSTES,
        "word/footer1.xml": PIE,
        "word/document.xml": documento,
    }
    # La fecha fija evita que una compilación sin cambios modifique los Word.
    salida = BytesIO()
    with ZipFile(salida, "w") as paquete:
        for nombre, contenido in archivos.items():
            info = ZipInfo(nombre)
            info.create_system = 3
            paquete.writestr(info, XML + contenido, compress_type=ZIP_DEFLATED)
    datos = salida.getvalue()
    if not ruta.exists() or ruta.read_bytes() != datos:
        ruta.write_bytes(datos)


def exportar(carpeta, temas, titulos, apuntes):
    carpeta.mkdir(parents=True, exist_ok=True)
    indice = [parrafo("PAU   /   COMUNITAT VALENCIANA", "Tema"),
              parrafo("Historia de la filosofía", "Title"),
              parrafo("Índice de los apuntes", "Tema")]
    capitulos = []
    for n, (tema, titulo) in enumerate(zip(temas, titulos), 1):
        fichas = [f for f in apuntes if n in f["topics"]]
        if not fichas:
            continue
        indice.append(parrafo(f"{n:02d}    {tema.rstrip('.')}", "Indice", enlace=n))
        bloques = []
        for ficha in fichas:
            bloques.append(parrafo(ficha["title"], "Heading2"))
            parrafos = ficha["paragraphs"]
            cierre = ficha["title"].casefold() == "conclusión" and sum(map(len, parrafos)) < 1800
            for i, p in enumerate(parrafos):
                if p.startswith("### "):
                    bloques.append(parrafo(p[4:], "Heading3"))
                else:
                    bloques.append(parrafo(p, unir=cierre and i < len(parrafos) - 1, entero=cierre))
        cuerpo = "".join(bloques)
        encabezado = f"{n}. {titulo}"
        guardar(carpeta / f"tema-{n:02d}.docx", parrafo(encabezado, "Heading1") + cuerpo)
        capitulos.append(parrafo(encabezado, "Heading1", salto=True, destino=n) + cuerpo)
    guardar(carpeta / "temario-completo.docx", "".join(indice + capitulos))


def tabla(filas):
    """Tabla centrada con bordes. La primera fila es la cabecera."""
    bordes = "".join(f'<w:{b} w:val="single" w:sz="4" w:space="0" w:color="8CA096"/>'
                     for b in ("top", "left", "bottom", "right", "insideH", "insideV"))
    celdas = [[c.strip() for c in fila.split("|")] for fila in filas]
    ancho = 8500 // len(celdas[0])
    cuerpo = ""
    for i, fila in enumerate(celdas):
        cuerpo += '<w:tr><w:trPr><w:cantSplit/>' + ("<w:tblHeader/>" if i == 0 else "") + "</w:trPr>" + "".join(
            f'<w:tc><w:tcPr><w:tcW w:w="{ancho}" w:type="dxa"/></w:tcPr><w:p><w:pPr><w:pStyle w:val="Normal"/>'
            f'<w:spacing w:before="40" w:after="40"/><w:ind w:firstLine="0"/><w:jc w:val="center"/></w:pPr>{texto(c, i == 0)}</w:p></w:tc>'
            for c in fila) + "</w:tr>"
    return (f'<w:tbl><w:tblPr><w:tblW w:w="{ancho * len(celdas[0])}" w:type="dxa"/><w:jc w:val="center"/><w:tblBorders>{bordes}</w:tblBorders></w:tblPr>'
            f'<w:tblGrid>{f"""<w:gridCol w:w="{ancho}"/>""" * len(celdas[0])}</w:tblGrid>{cuerpo}</w:tbl>')


def exportar_unidad(ruta, titulo, apartados):
    """Unidad de 1.º: apartados con párrafos («p»), subtítulos («h3»), puntos de lista («li») y filas de tabla («tr»)."""
    ruta.parent.mkdir(parents=True, exist_ok=True)
    cuerpo = [parrafo(titulo, "Heading1")]
    for nombre, bloques in apartados:
        cuerpo.append(parrafo(nombre, "Heading2"))
        for es_tabla, grupo in groupby(bloques, key=lambda b: b[0] == "tr"):
            if es_tabla:
                cuerpo.append(tabla([x for _, x in grupo]))
            else:
                cuerpo += [parrafo("• " + x if tipo == "li" else x, "Heading3" if tipo == "h3" else "Normal") for tipo, x in grupo]
    guardar(ruta, "".join(cuerpo))


def exportar_autor(ruta, nombre, pregunta, apartados):
    ruta.parent.mkdir(parents=True, exist_ok=True)
    cuerpo = [parrafo(nombre, "Heading1")]
    if pregunta:
        cuerpo.append(parrafo(pregunta, unir=True))
    for apartado in apartados:
        for linea in apartado.splitlines():
            if linea.strip().startswith(":::"):
                continue
            if linea.startswith("## "):
                cuerpo.append(parrafo(linea[3:], "Heading2"))
            elif linea.startswith("### "):
                cuerpo.append(parrafo(linea[4:], "Heading3"))
            elif linea.startswith("- "):
                cuerpo.append(parrafo("• " + linea[2:]))
            elif linea.strip():
                cuerpo.append(parrafo(linea))
    guardar(ruta, "".join(cuerpo))
