# -*- coding: utf-8 -*-
"""Comprobaciones de coherencia del informe ensamblado."""
import re
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
texto = (BASE / "Informe_Avance.md").read_text(encoding="utf-8")

# Referencias: primera palabra + año entre paréntesis
refs = set()
for linea in (BASE / "Referencias.md").read_text(encoding="utf-8").splitlines():
    m = re.match(r"^([A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ'’\-]+),.*?\((\d{4})\)", linea)
    if m:
        refs.add((m.group(1), m.group(2)))

citas = set()
for m in re.finditer(r"([A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ'’\-]+)(?:\s+et\s+al\.)?(?:\s+y\s+[A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ'’\-]+)?,?\s*\((\d{4})\)", texto):
    citas.add((m.group(1), m.group(2)))
for m in re.finditer(r"\(([^()]*?\d{4}[^()]*?)\)", texto):
    for parte in m.group(1).split(";"):
        mm = re.search(r"([A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ'’\-]+)(?:\s+et\s+al\.)?(?:\s+y\s+[A-ZÁÉÍÓÚÑ][\wÁÉÍÓÚÑáéíóúñ'’\-]+)?,?\s*(\d{4})", parte)
        if mm:
            citas.add((mm.group(1), mm.group(2)))

print("REFERENCIAS:", len(refs))
for r in sorted(refs):
    print("  ", r)
print()
print("CITAS SIN REFERENCIA:")
for c in sorted(citas):
    if c not in refs:
        print("  ", c)
print()
print("REFERENCIAS SIN CITA:")
for r in sorted(refs):
    if r not in citas:
        print("  ", r)
