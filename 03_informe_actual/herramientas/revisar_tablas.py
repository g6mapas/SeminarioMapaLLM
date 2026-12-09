# -*- coding: utf-8 -*-
"""Inspección de tablas, figuras y captions del docx."""
from docx import Document
from docx.oxml.ns import qn

d = Document("Informe_Avance.docx")

print("TABLAS")
for i, t in enumerate(d.tables):
    cab = " | ".join(c.text[:28] for c in t.rows[0].cells)
    print(f"{i:2d} filas={len(t.rows):2d} cols={len(t.columns):2d}  {cab}")

print()
print("CAPTIONS")
for p in d.paragraphs:
    if p.style.name == "Caption":
        print("  ", p.text[:90])

print()
print("IMAGENES")
for sh in d.inline_shapes:
    print("  ", sh.width.cm, sh.height.cm)
