# -*- coding: utf-8 -*-
from docx import Document

d = Document("Informe_Avance.docx")
mal = []
for i, p in enumerate(d.paragraphs):
    t = p.text
    if "**" in t or "`" in t or "\\*" in t:
        mal.append((i, t[:120]))
print("parrafos con marcadores:", len(mal))
for x in mal[:30]:
    print(x)

print("---- formulas ----")
for i, p in enumerate(d.paragraphs):
    if "Procrustes" in p.text or p.text.startswith("MAE") or "κ =" in p.text:
        print(i, repr(p.text[:220]))

print("---- inicio ----")
for i, p in enumerate(d.paragraphs[:40]):
    print(i, p.style.name, repr(p.text[:90]))
