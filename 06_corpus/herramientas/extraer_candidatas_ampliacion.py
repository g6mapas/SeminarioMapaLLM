"""Extrae las oraciones candidatas de las fuentes de la ampliación.

Lee `06_corpus/ampliacion/fuentes.csv`, procesa cada archivo disponible y
escribe `06_corpus/ampliacion/candidatas.jsonl` con una oración por línea.

Uso:
  python extraer_candidatas_ampliacion.py [--min-palabras 15] [--max-palabras 80]
"""
from __future__ import annotations

import argparse
import re
from collections import Counter, defaultdict
from pathlib import Path

import corpus_comun as comun

RUIDO = re.compile(
    r"(p[aá]g\.|p[aá]gs\.|Op\.\s*cit|etc\.,\s*etc|\[Illustration|Illustration:|"
    r"https?://|www\.|ISBN|doi:|V[ée]ase|Cf\.)",
    re.IGNORECASE,
)


def es_ruido(oracion: str) -> bool:
    """Descarta referencias, ilustraciones y fragmentos casi todo en mayúsculas."""
    if RUIDO.search(oracion):
        return True
    letras = [c for c in oracion if c.isalpha()]
    if letras and sum(1 for c in letras if c.isupper()) / len(letras) > 0.5:
        return True
    return False


def dividir(texto: str) -> list[str]:
    """Divide en oraciones y elimina encabezados de Wikipedia o del texto propio."""
    texto = re.sub(r"^==+.*==+$", "", texto, flags=re.MULTILINE)
    texto = re.sub(r"^(Texto ficticio|Licencia:|No reproduce).*$", "", texto, flags=re.MULTILINE)
    return [" ".join(oracion.split()) for oracion in comun.dividir_oraciones(texto)]


def main() -> int:
    parser = argparse.ArgumentParser(description="Extrae candidatas de la ampliación")
    parser.add_argument("--fuentes", type=Path, default=comun.AMPLIACION / "fuentes.csv")
    parser.add_argument("--salida", type=Path, default=comun.AMPLIACION / "candidatas.jsonl")
    parser.add_argument("--min-palabras", type=int, default=15)
    parser.add_argument("--max-palabras", type=int, default=80)
    args = parser.parse_args()

    filas = comun.leer_csv(args.fuentes)
    vistos: set[str] = set()
    registros: list[dict] = []
    por_fuente: Counter = Counter()
    faltantes: list[str] = []

    for fila in filas:
        ruta = comun.ruta_fuente(fila)
        if not ruta.exists():
            faltantes.append(fila["text_id"])
            continue
        texto = comun.texto_fuente(fila)
        oraciones = dividir(texto)
        for indice, oracion in enumerate(oraciones):
            if not (args.min_palabras <= comun.palabras(oracion) <= args.max_palabras):
                continue
            if not comun.SPATIAL_AMPLIADO.search(oracion):
                continue
            if es_ruido(oracion):
                continue
            clave = comun.normalizar(oracion)
            if clave in vistos:
                continue
            vistos.add(clave)
            registros.append({
                "text_id": fila["text_id"],
                "obra_id": fila["obra_id"],
                "grupo_fuga": fila["grupo_fuga"],
                "estrato": fila["estrato"],
                "particion": fila["particion"],
                "indice_texto": indice,
                "oracion": oracion,
                "palabras": comun.palabras(oracion),
                "fenomeno": comun.fenomeno(oracion),
                "calidad": (
                    "fuerte" if comun.SPATIAL_FUERTE.search(oracion) else "debil"
                ),
                "anclaje": comun.anclaje(oracion),
                "contexto_antes": oraciones[indice - 1] if indice > 0 else "",
                "contexto_despues": oraciones[indice + 1] if indice + 1 < len(oraciones) else "",
            })
            por_fuente[fila["text_id"]] += 1

    comun.escribir_jsonl(args.salida, registros)

    print(f"candidatas: {len(registros)} -> {args.salida}")
    por_estrato = Counter(r["estrato"] for r in registros)
    for estrato in comun.ESTRATOS:
        print(f"  {estrato}: {por_estrato.get(estrato, 0)}")
    print("  por fuente:")
    for text_id, cantidad in sorted(por_fuente.items()):
        print(f"    {text_id}: {cantidad}")
    if faltantes:
        print(f"  fuentes sin archivo ({len(faltantes)}): {', '.join(faltantes)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
