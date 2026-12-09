# -*- coding: utf-8 -*-
import re
import zipfile

z = zipfile.ZipFile("Informe_Avance.docx")
for nombre in ["word/footer1.xml", "word/footer2.xml", "word/footer3.xml"]:
    x = z.read(nombre).decode("utf-8")
    print("=====", nombre)
    print("rels:", re.findall(r'r:embed="([^"]+)"', x))
    print("texto:", re.findall(r"<w:t[^>]*>([^<]*)</w:t>", x))
