# -*- coding: utf-8 -*-
"""Ensambla el informe de avance en Markdown y genera la versión .docx (PTICI).

Uso:
    python -X utf8 herramientas/construir_informe.py
"""

from __future__ import annotations

import re
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

BASE = Path(__file__).resolve().parents[1]
FUENTES = BASE / "_fuentes"
SALIDA_MD = BASE / "Informe_Avance.md"
SALIDA_DOCX = BASE / "Informe_Avance.docx"
LOGO = BASE.parent / "01_formato_informe" / "logo_ucv.jpeg"

AZUL = RGBColor(0x44, 0x71, 0xC4)
NEGRO = RGBColor(0, 0, 0)

CAPITULOS = [
    "Cap01_Introduccion.md",
    "Cap02_Descripcion_Problema.md",
    "Cap03_Objetivos.md",
    "Cap04_Estado_del_Arte.md",
    "Cap05_Marco_Teorico.md",
    "Cap06_Propuesta_Solucion.md",
    "Cap08_Resultados_Preliminares.md",
    "Cap07_Uso_IA.md",
]

CAPTION_RE = re.compile(r"^\*\*(Tabla|Figura) (\d+)\.(\d+)\.\*\*\s*(.*)$")
TOKEN_RE = re.compile(r"(\*\*.+?\*\*|\*[^*]+?\*|`[^`]+?`|\\.)")


# --------------------------------------------------------------------------
# Análisis del Markdown
# --------------------------------------------------------------------------

def es_especial(linea: str) -> bool:
    t = linea.strip()
    return (
        not t
        or t.startswith("#")
        or t.startswith("|")
        or t.startswith("![")
        or t.startswith(">")
        or t.startswith("- ")
        or t == "---"
        or bool(re.match(r"^\d+\.\s", t))
        or bool(CAPTION_RE.match(t))
    )


def parsear(ruta: Path) -> list:
    lineas = ruta.read_text(encoding="utf-8").splitlines()
    bloques: list = []
    pendiente = None
    i = 0
    while i < len(lineas):
        t = lineas[i].strip()
        if not t or t == "---":
            i += 1
            continue

        if t.startswith("### "):
            bloques.append(("h3", t[4:].strip()))
            i += 1
        elif t.startswith("## "):
            bloques.append(("h2", t[3:].strip()))
            i += 1
        elif t.startswith("# "):
            bloques.append(("h1", t[2:].strip()))
            i += 1
        elif t.startswith("!["):
            m = re.match(r"!\[(.*?)\]\((.*?)\)", t)
            bloques.append(["figure", m.group(2), m.group(1), None])
            i += 1
        elif t.startswith("|"):
            filas = []
            while i < len(lineas) and lineas[i].strip().startswith("|"):
                celdas = [c.strip() for c in lineas[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c or "-") for c in celdas):
                    filas.append(celdas)
                i += 1
            bloques.append(["table", pendiente, filas])
            pendiente = None
            continue
        elif t.startswith(">"):
            partes = [t.lstrip("> ").strip()]
            i += 1
            while i < len(lineas) and lineas[i].strip().startswith(">"):
                partes.append(lineas[i].strip().lstrip("> ").strip())
                i += 1
            bloques.append(("quote", " ".join(partes)))
            continue
        elif CAPTION_RE.match(t):
            m = CAPTION_RE.match(t)
            tipo, cap, num, titulo = m.group(1), m.group(2), m.group(3), m.group(4)
            if tipo == "Figura" and bloques and bloques[-1][0] == "figure":
                bloques[-1][3] = (tipo, cap, num, titulo)
            else:
                pendiente = (tipo, cap, num, titulo)
            i += 1
        elif t.startswith("- "):
            bloques.append(("ul", t[2:].strip()))
            i += 1
        elif re.match(r"^\d+\.\s", t):
            bloques.append(("ol", t))
            i += 1
        else:
            buf = [t]
            i += 1
            while i < len(lineas) and not es_especial(lineas[i]):
                buf.append(lineas[i].strip())
                i += 1
            bloques.append(("p", " ".join(buf)))
    return bloques


def parsear_frontmatter() -> tuple[list, list]:
    ruta = FUENTES / "00_Resumen_Abstract.md"
    texto = ruta.read_text(encoding="utf-8")
    partes = re.split(r"(?m)^# ", texto)
    secciones = {}
    for parte in partes[1:]:
        titulo, _, cuerpo = parte.partition("\n")
        titulo = re.sub(r"\s*\{#.*?\}\s*$", "", titulo).strip()
        secciones[titulo] = cuerpo.strip()
    return secciones.get("RESUMEN", ""), secciones.get("ABSTRACT", "")


# --------------------------------------------------------------------------
# Utilidades docx
# --------------------------------------------------------------------------

def configurar_estilos(doc: Document) -> None:
    normal = doc.styles["Normal"]
    normal.font.name = "Times New Roman"
    normal.font.size = Pt(12)
    rpr = normal.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), "Times New Roman")
    pf = normal.paragraph_format
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf.first_line_indent = Cm(1)
    pf.line_spacing = 1.0
    pf.space_before = Pt(0)
    pf.space_after = Pt(0)

    for nombre, tam, antes, despues in (
        ("Heading 1", 14, 0, 12),
        ("Heading 2", 14, 12, 6),
        ("Heading 3", 12, 10, 4),
    ):
        st = doc.styles[nombre]
        st.font.name = "Times New Roman"
        st.font.size = Pt(tam)
        st.font.bold = True
        st.font.color.rgb = NEGRO
        st.font.italic = False
        rpr = st.element.get_or_add_rPr()
        rfonts = rpr.find(qn("w:rFonts"))
        if rfonts is None:
            rfonts = OxmlElement("w:rFonts")
            rpr.append(rfonts)
        for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
            rfonts.set(qn(attr), "Times New Roman")
        pf = st.paragraph_format
        pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf.first_line_indent = Cm(0)
        pf.left_indent = Cm(0.21)
        pf.space_before = Pt(antes)
        pf.space_after = Pt(despues)
        pf.line_spacing = 1.0
        pf.keep_with_next = True

    # Título de portada y títulos de material preliminar
    if "FrontTitle" not in [s.name for s in doc.styles]:
        from docx.enum.style import WD_STYLE_TYPE

        ft = doc.styles.add_style("FrontTitle", WD_STYLE_TYPE.PARAGRAPH)
        ft.base_style = doc.styles["Normal"]
        ft.font.name = "Times New Roman"
        ft.font.size = Pt(14)
        ft.font.bold = True
        ft.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        ft.paragraph_format.first_line_indent = Cm(0)
        ft.paragraph_format.left_indent = Cm(0)
        ft.paragraph_format.space_before = Pt(0)
        ft.paragraph_format.space_after = Pt(12)
        ft.paragraph_format.keep_with_next = True

    cap = doc.styles["Caption"]
    cap.font.name = "Times New Roman"
    cap.font.size = Pt(10)
    cap.font.bold = False
    cap.font.italic = False
    cap.font.color.rgb = NEGRO
    cap.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
    cap.paragraph_format.first_line_indent = Cm(0)
    cap.paragraph_format.space_before = Pt(4)
    cap.paragraph_format.space_after = Pt(4)
    cap.paragraph_format.line_spacing = 1.0


def configurar_seccion(seccion, formato: str | None = None, inicio: int | None = None) -> None:
    seccion.page_width = Cm(21.59)
    seccion.page_height = Cm(27.94)
    for lado in ("top_margin", "bottom_margin", "left_margin", "right_margin"):
        setattr(seccion, lado, Cm(2.5))
    if formato:
        sectPr = seccion._sectPr
        pg = sectPr.find(qn("w:pgNumType"))
        if pg is None:
            pg = OxmlElement("w:pgNumType")
            sectPr.append(pg)
        pg.set(qn("w:fmt"), formato)
        if inicio is not None:
            pg.set(qn("w:start"), str(inicio))


def campo(parrafo, instruccion: str, cache: str = "1", negrita: bool = False,
          tamano: int | None = None, color: RGBColor | None = None) -> None:
    def nuevo_run():
        r = parrafo.add_run()
        r.bold = negrita
        if tamano:
            r.font.size = Pt(tamano)
        if color:
            r.font.color.rgb = color
        return r

    r1 = nuevo_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "begin")
    r1._r.append(fc)

    r2 = nuevo_run()
    it = OxmlElement("w:instrText")
    it.set(qn("xml:space"), "preserve")
    it.text = instruccion
    r2._r.append(it)

    r3 = nuevo_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "separate")
    r3._r.append(fc)

    r4 = nuevo_run()
    r4.text = cache

    r5 = nuevo_run()
    fc = OxmlElement("w:fldChar")
    fc.set(qn("w:fldCharType"), "end")
    r5._r.append(fc)


def numeracion_pie(seccion, formato: str, inicio: int) -> None:
    configurar_seccion(seccion, formato, inicio)
    pie = seccion.footer
    pie.is_linked_to_previous = False
    p = pie.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    p.paragraph_format.first_line_indent = Cm(0)
    campo(p, " PAGE ", "1", tamano=12)


def run_texto(parrafo, texto: str, negrita=False, cursiva=False, tamano=None, mono=False):
    r = parrafo.add_run(texto)
    r.bold = negrita
    r.italic = cursiva
    if tamano:
        r.font.size = Pt(tamano)
    if mono:
        r.font.name = "Consolas"
        r._element.get_or_add_rPr().get_or_add_rFonts().set(qn("w:eastAsia"), "Consolas")
    return r


def agregar_inline(parrafo, texto: str, negrita=False, cursiva=False, tamano=None) -> None:
    pos = 0
    for m in TOKEN_RE.finditer(texto):
        if m.start() > pos:
            run_texto(parrafo, texto[pos:m.start()], negrita, cursiva, tamano)
        tok = m.group(0)
        if tok.startswith("**") and tok.endswith("**") and len(tok) > 4:
            run_texto(parrafo, tok[2:-2], True, cursiva, tamano)
        elif tok.startswith("*") and tok.endswith("*") and len(tok) > 2:
            run_texto(parrafo, tok[1:-1], negrita, True, tamano)
        elif tok.startswith("`") and tok.endswith("`"):
            run_texto(parrafo, tok[1:-1], negrita, cursiva, tamano, mono=True)
        elif tok.startswith("\\"):
            run_texto(parrafo, tok[1:], negrita, cursiva, tamano)
        pos = m.end()
    if pos < len(texto):
        run_texto(parrafo, texto[pos:], negrita, cursiva, tamano)


def agregar_caption(doc: Document, tipo: str, capitulo: str, numero: str, titulo: str,
                    primero: bool, debajo: bool) -> None:
    p = doc.add_paragraph(style="Caption")
    p.paragraph_format.first_line_indent = Cm(0)
    if debajo:
        p.paragraph_format.keep_with_next = False
    else:
        p.paragraph_format.keep_with_next = True
    run_texto(p, f"{tipo} ", negrita=True, tamano=10)
    run_texto(p, f"{capitulo}.", negrita=True, tamano=10)
    instr = f" SEQ {tipo} \\r {numero} \\* ARABIC " if primero else f" SEQ {tipo} \\* ARABIC "
    campo(p, instr, numero, negrita=True, tamano=10)
    run_texto(p, ". ", negrita=True, tamano=10)
    agregar_inline(p, titulo, tamano=10)


def agregar_tabla(doc: Document, filas: list) -> None:
    if not filas:
        return
    ncols = max(len(f) for f in filas)
    tabla = doc.add_table(rows=len(filas), cols=ncols)
    tabla.style = "Table Grid"
    tabla.alignment = WD_TABLE_ALIGNMENT.CENTER
    tabla.autofit = True
    for idx, fila in enumerate(filas):
        for j in range(ncols):
            celda = tabla.cell(idx, j)
            celda.text = ""
            p = celda.paragraphs[0]
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(1)
            p.paragraph_format.line_spacing = 1.0
            p.alignment = WD_ALIGN_PARAGRAPH.LEFT
            texto = fila[j] if j < len(fila) else ""
            agregar_inline(p, texto, negrita=(idx == 0), tamano=10)
        trPr = tabla.rows[idx]._tr.get_or_add_trPr()
        cant = OxmlElement("w:cantSplit")
        trPr.append(cant)
        if idx == 0:
            hdr = OxmlElement("w:tblHeader")
            trPr.append(hdr)
    doc.add_paragraph().paragraph_format.space_after = Pt(0)


def agregar_figura(doc: Document, ruta: Path, ancho_cm: float = 15.0) -> None:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    p.add_run().add_picture(str(ruta), width=Cm(ancho_cm))


# --------------------------------------------------------------------------
# Portada y material preliminar
# --------------------------------------------------------------------------

def portada(doc: Document) -> None:
    def linea(texto, tam, negrita=True, espacio=0):
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(espacio)
        r = p.add_run(texto)
        r.bold = negrita
        r.font.size = Pt(tam)
        r.font.color.rgb = AZUL
        r.font.name = "Times New Roman"

    for _ in range(5):
        doc.add_paragraph()
    linea("GENERACIÓN DE MAPAS A PARTIR DE TEXTOS", 20.5)
    linea("MEDIANTE MODELOS DE LENGUAJE DE GRAN ESCALA", 20.5, espacio=24)
    linea("ELISEO GUARDA CORTÉS", 17, espacio=48)
    linea("PROFESOR GUÍA: IGNACIO ARAYA ZAMORANO", 14.5, espacio=6)
    linea("PROFESOR CORREFERENTE: WENCESLAO PALMA MUÑOZ", 14.5, espacio=36)
    linea("Proyecto de Título", 12, espacio=4)
    linea("Ingeniería Civil Informática", 12, espacio=4)
    linea("Noviembre 2026", 12)

    pie = doc.sections[0].footer
    pie.is_linked_to_previous = False
    p = pie.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.first_line_indent = Cm(0)
    if LOGO.exists():
        p.add_run().add_picture(str(LOGO), width=Cm(4.6))


def titulo_preliminar(doc: Document, texto: str, salto: bool = False) -> None:
    if salto:
        doc.add_page_break()
    p = doc.add_paragraph(style="FrontTitle")
    p.add_run(texto)


def indice(doc: Document, titulo: str, instruccion: str, salto: bool = False) -> None:
    titulo_preliminar(doc, titulo, salto)
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    campo(
        p,
        instruccion,
        "Actualice el índice en Word: seleccione todo (Ctrl+E) y presione F9.",
        tamano=11,
    )


# --------------------------------------------------------------------------
# Render del cuerpo
# --------------------------------------------------------------------------

def render_cuerpo(doc: Document, bloques: list) -> None:
    primer_capitulo = True
    cap_actual = ""
    contador = {"Tabla": 0, "Figura": 0}
    capitulo_caption = {"Tabla": "", "Figura": ""}

    for bloque in bloques:
        tipo = bloque[0]

        if tipo == "h1":
            texto = bloque[1]
            if not primer_capitulo:
                doc.add_page_break()
            primer_capitulo = False
            p = doc.add_paragraph(style="Heading 1")
            p.add_run(texto.upper())
            m = re.match(r"(\d+)\.", texto)
            cap_actual = m.group(1) if m else ""
            contador = {"Tabla": 0, "Figura": 0}

        elif tipo == "h2":
            p = doc.add_paragraph(style="Heading 2")
            p.add_run(bloque[1])

        elif tipo == "h3":
            p = doc.add_paragraph(style="Heading 3")
            p.add_run(bloque[1])

        elif tipo == "p":
            p = doc.add_paragraph()
            agregar_inline(p, bloque[1])

        elif tipo == "quote":
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1)
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            agregar_inline(p, bloque[1], cursiva=True, tamano=11)

        elif tipo == "ul":
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1)
            p.paragraph_format.first_line_indent = Cm(-0.4)
            agregar_inline(p, "• " + bloque[1])

        elif tipo == "ol":
            p = doc.add_paragraph()
            p.paragraph_format.left_indent = Cm(1)
            p.paragraph_format.first_line_indent = Cm(-0.5)
            agregar_inline(p, bloque[1])

        elif tipo == "table":
            caption, filas = bloque[1], bloque[2]
            if caption:
                _, cap, num, titulo = caption
                primero = contador["Tabla"] == 0
                agregar_caption(doc, "Tabla", cap, num, titulo, primero, debajo=False)
                contador["Tabla"] += 1
            agregar_tabla(doc, filas)

        elif tipo == "figure":
            ruta = BASE / bloque[1]
            caption = bloque[3]
            if ruta.exists():
                agregar_figura(doc, ruta)
            else:
                p = doc.add_paragraph()
                p.add_run(f"[Falta la figura: {bloque[1]}]")
            if caption:
                _, cap, num, titulo = caption
                primero = contador["Figura"] == 0
                agregar_caption(doc, "Figura", cap, num, titulo, primero, debajo=True)
                contador["Figura"] += 1


# --------------------------------------------------------------------------
# Markdown
# --------------------------------------------------------------------------

def generar_markdown(bloques: list, resumen: str, abstract: str) -> str:
    salida = []
    salida.append("**GENERACIÓN DE MAPAS A PARTIR DE TEXTOS MEDIANTE MODELOS DE LENGUAJE DE GRAN ESCALA**\n")
    salida.append("**ELISEO GUARDA CORTÉS**\n")
    salida.append("**PROFESOR GUÍA: IGNACIO ARAYA ZAMORANO**\n")
    salida.append("**PROFESOR CORREFERENTE: WENCESLAO PALMA MUÑOZ**\n")
    salida.append("**Proyecto de Título**  \n**Ingeniería Civil Informática**  \n**Noviembre 2026**\n")
    salida.append("---\n")

    salida.append("# RESUMEN\n")
    salida.append(resumen + "\n")
    salida.append("# ABSTRACT\n")
    salida.append(abstract + "\n")
    salida.append("---\n")

    salida.append("# ÍNDICE GENERAL\n")
    salida.append("> Los números de página se generan en la versión Word del documento. "
                  "En Word, seleccione todo (Ctrl+E) y presione F9 para actualizar los índices.\n")
    for b in bloques:
        if b[0] == "h1":
            salida.append(f"- **{b[1]}**")
        elif b[0] == "h2":
            salida.append(f"  - {b[1]}")
        elif b[0] == "h3":
            salida.append(f"    - {b[1]}")

    salida.append("\n# ÍNDICE DE TABLAS Y FIGURAS\n")
    tablas = []
    figuras = []
    for b in bloques:
        if b[0] == "table" and b[1]:
            _, cap, num, titulo = b[1]
            tablas.append((cap, num, titulo))
        elif b[0] == "figure" and b[3]:
            _, cap, num, titulo = b[3]
            figuras.append((cap, num, titulo))
    salida.append("## Índice de tablas\n")
    for cap, num, titulo in tablas:
        salida.append(f"- Tabla {cap}.{num}. {titulo}")
    salida.append("\n## Índice de figuras\n")
    for cap, num, titulo in figuras:
        salida.append(f"- Figura {cap}.{num}. {titulo}")

    salida.append("\n---\n")

    for b in bloques:
        tipo = b[0]
        if tipo == "h1":
            salida.append(f"\n# {b[1]}\n")
        elif tipo == "h2":
            salida.append(f"\n## {b[1]}\n")
        elif tipo == "h3":
            salida.append(f"\n### {b[1]}\n")
        elif tipo == "p":
            salida.append(b[1] + "\n")
        elif tipo == "quote":
            salida.append("> " + b[1] + "\n")
        elif tipo == "ul":
            salida.append("- " + b[1])
        elif tipo == "ol":
            salida.append(b[1])
        elif tipo == "table":
            caption, filas = b[1], b[2]
            if caption:
                _, cap, num, titulo = caption
                salida.append(f"**Tabla {cap}.{num}.** {titulo}\n")
            if filas:
                salida.append("| " + " | ".join(filas[0]) + " |")
                salida.append("|" + "|".join(["---"] * len(filas[0])) + "|")
                for fila in filas[1:]:
                    salida.append("| " + " | ".join(fila) + " |")
            salida.append("")
        elif tipo == "figure":
            caption = b[3]
            salida.append(f"![{b[2]}]({b[1]})\n")
            if caption:
                _, cap, num, titulo = caption
                salida.append(f"**Figura {cap}.{num}.** {titulo}\n")

    return "\n".join(salida).replace("\n\n\n", "\n\n")


# --------------------------------------------------------------------------
# Principal
# --------------------------------------------------------------------------

def main() -> None:
    bloques: list = []
    for nombre in CAPITULOS:
        bloques.extend(parsear(FUENTES / nombre))
    bloques.extend(parsear(BASE / "Referencias.md"))

    resumen, abstract = parsear_frontmatter()

    SALIDA_MD.write_text(generar_markdown(bloques, resumen, abstract), encoding="utf-8")

    doc = Document()
    configurar_estilos(doc)
    configurar_seccion(doc.sections[0])
    portada(doc)

    sec_preliminar = doc.add_section(WD_SECTION.NEW_PAGE)
    numeracion_pie(sec_preliminar, "lowerRoman", 1)

    titulo_preliminar(doc, "RESUMEN")
    p = doc.add_paragraph()
    agregar_inline(p, resumen)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    agregar_inline(p, "**Palabras clave:** extracción de información espacial; modelos de lenguaje "
                      "de gran escala; anotación; evaluación; geoparsing; GeoJSON.")

    titulo_preliminar(doc, "ABSTRACT")
    p = doc.add_paragraph()
    agregar_inline(p, abstract)
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12)
    agregar_inline(p, "**Keywords:** spatial information extraction; large language models; "
                      "annotation; evaluation; geoparsing; GeoJSON.")

    indice(doc, "ÍNDICE GENERAL", ' TOC \\o "1-3" \\h \\z \\u ', salto=True)
    titulo_preliminar(doc, "ÍNDICE DE TABLAS Y FIGURAS", salto=True)
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(6)
    p.add_run("Índice de tablas").bold = True
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    campo(p, ' TOC \\h \\z \\c "Tabla" ',
          "Actualice el índice en Word: seleccione todo (Ctrl+E) y presione F9.", tamano=11)
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    p.paragraph_format.space_before = Pt(12)
    p.add_run("Índice de figuras").bold = True
    p = doc.add_paragraph()
    p.paragraph_format.first_line_indent = Cm(0)
    campo(p, ' TOC \\h \\z \\c "Figura" ',
          "Actualice el índice en Word: seleccione todo (Ctrl+E) y presione F9.", tamano=11)

    sec_cuerpo = doc.add_section(WD_SECTION.NEW_PAGE)
    numeracion_pie(sec_cuerpo, "decimal", 1)
    render_cuerpo(doc, bloques)

    ajustes = doc.settings.element
    uf = OxmlElement("w:updateFields")
    uf.set(qn("w:val"), "true")
    ajustes.append(uf)

    doc.save(SALIDA_DOCX)
    print(f"Markdown: {SALIDA_MD}")
    print(f"DOCX:     {SALIDA_DOCX}")


if __name__ == "__main__":
    main()
