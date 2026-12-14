"""Exporta las fichas ya validadas a Word sin dependencias externas."""
import re
from io import BytesIO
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
    for nombre, tipo in (("document", "document.main"), ("styles", "styles"), ("footer1", "footer"))
) + "</Types>"


def relaciones(*pares):
    enlaces = "".join(
        f'<Relationship Id="rId{i}" Type="{R}/{tipo}" Target="{ruta}"/>'
        for i, (tipo, ruta) in enumerate(pares, 1)
    )
    return f'<Relationships xmlns="{PKG}/relationships">{enlaces}</Relationships>'


def estilo(clave, nombre, fuente, tam, color, antes, despues, nivel=None, negrita=False):
    base = ' w:default="1"' if clave == "Normal" else ""
    unido = "" if clave in ("Normal", "Indice", "Pie") else "<w:keepNext/><w:keepLines/>"
    esquema = "" if nivel is None else f'<w:outlineLvl w:val="{nivel}"/>'
    return f"""<w:style w:type="paragraph" w:styleId="{clave}"{base}>
<w:name w:val="{nombre}"/><w:next w:val="Normal"/><w:qFormat/>
<w:pPr>{unido}<w:widowControl/><w:spacing w:before="{antes}" w:after="{despues}"
 w:line="{300 if clave == 'Normal' else 264}" w:lineRule="auto"/>{esquema}</w:pPr>
<w:rPr><w:rFonts w:ascii="{fuente}" w:hAnsi="{fuente}"/>{'<w:b/>' if negrita else ''}
<w:color w:val="{color}"/><w:sz w:val="{tam}"/><w:lang w:val="es-ES"/></w:rPr></w:style>"""


VERDE = "205344"
ESTILOS = f'<w:styles xmlns:w="{W}">' + "".join([
    estilo("Normal", "Normal", "Georgia", 23, "182523", 0, 130),
    estilo("Title", "Title", "Georgia", 45, "000000", 0, 240),
    estilo("Heading1", "heading 1", "Georgia", 43, "000000", 0, 220, 0),
    estilo("Heading2", "heading 2", "Georgia", 33, VERDE, 250, 110, 1),
    estilo("Heading3", "heading 3", "Segoe UI", 25, VERDE, 180, 90, 2, True),
    estilo("Tema", "Número de tema", "Segoe UI", 21, VERDE, 0, 90, negrita=True),
    estilo("Indice", "Índice de temas", "Georgia", 23, VERDE, 95, 95),
    estilo("Pie", "Pie de apuntes", "Segoe UI", 19, "48665C", 0, 0),
]) + "</w:styles>"

PIE = f"""<w:ftr xmlns:w="{W}"><w:p><w:pPr><w:pStyle w:val="Pie"/>
<w:tabs><w:tab w:val="right" w:pos="9400"/></w:tabs></w:pPr>
<w:r><w:t>Historia de la filosofía  ·  PAU</w:t><w:tab/></w:r>
<w:fldSimple w:instr="PAGE"><w:r><w:t>1</w:t></w:r></w:fldSimple>
</w:p></w:ftr>"""


def texto(valor):
    partes = []
    for tramo in re.split(r"(\*\*[^*]+\*\*|\*[^*]+\*|\n)", valor):
        if not tramo:
            continue
        if tramo == "\n":
            partes.append("<w:r><w:br/></w:r>")
            continue
        marca = ""
        if tramo.startswith("**") and tramo.endswith("**") and len(tramo) > 4:
            marca, tramo = "<w:b/>", tramo[2:-2]
        elif tramo.startswith("*") and tramo.endswith("*") and len(tramo) > 2:
            marca, tramo = "<w:i/>", tramo[1:-1]
        partes.append(f'<w:r><w:rPr>{marca}</w:rPr><w:t xml:space="preserve">{escape(tramo)}</w:t></w:r>')
    return "".join(partes)


def parrafo(valor, clase="Normal", salto=False, destino=None, enlace=None):
    contenido = texto(valor)
    if enlace:
        contenido = f'<w:hyperlink w:anchor="Tema{enlace}">{contenido}</w:hyperlink>'
    if destino:
        contenido = (f'<w:bookmarkStart w:id="{destino}" w:name="Tema{destino}"/>'
                     + contenido + f'<w:bookmarkEnd w:id="{destino}"/>')
    nueva = "<w:pageBreakBefore/>" if salto else ""
    return f'<w:p><w:pPr><w:pStyle w:val="{clase}"/>{nueva}</w:pPr>{contenido}</w:p>'


def guardar(ruta, cuerpo):
    documento = f"""<w:document xmlns:w="{W}" xmlns:r="{R}"><w:body>{cuerpo}
<w:sectPr><w:footerReference w:type="default" r:id="rId2"/>
<w:pgSz w:w="11906" w:h="16838"/>
<w:pgMar w:top="1190" w:right="1250" w:bottom="1250" w:left="1250"
 w:header="600" w:footer="650" w:gutter="0"/></w:sectPr></w:body></w:document>"""
    archivos = {
        "[Content_Types].xml": TIPOS,
        "_rels/.rels": relaciones(("officeDocument", "word/document.xml")),
        "word/_rels/document.xml.rels": relaciones(("styles", "styles.xml"), ("footer", "footer1.xml")),
        "word/styles.xml": ESTILOS,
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
              parrafo("Índice de los apuntes", "Heading2")]
    capitulos = []
    for n, (tema, titulo) in enumerate(zip(temas, titulos), 1):
        fichas = [f for f in apuntes if n in f["topics"]]
        if not fichas:
            continue
        indice.append(parrafo(f"{n:02d}    {tema.rstrip('.')}", "Indice", enlace=n))
        bloques = []
        for ficha in fichas:
            bloques.append(parrafo(ficha["title"], "Heading2"))
            for p in ficha["paragraphs"]:
                bloques.append(parrafo(p[4:], "Heading3") if p.startswith("### ") else parrafo(p))
        cuerpo = "".join(bloques)
        rotulo = f"TEMA {n:02d}"
        guardar(carpeta / f"tema-{n:02d}.docx",
                parrafo(rotulo, "Tema") + parrafo(titulo, "Title") + cuerpo)
        capitulos.append(parrafo(rotulo, "Tema", salto=True, destino=n)
                         + parrafo(titulo, "Heading1") + cuerpo)
    guardar(carpeta / "temario-completo.docx", "".join(indice + capitulos))
