"""Extrae oraciones candidatas con contenido espacial de las fuentes del piloto.

Salida: 06_corpus/piloto/candidatas.jsonl (una oracion por linea) y un resumen por fuente.
No selecciona el piloto; solo prepara el pool para revision manual.
"""
from __future__ import annotations

import json
import re
import unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
FUENTES = BASE / "piloto" / "fuentes"
SALIDA = BASE / "piloto" / "candidatas.jsonl"

SPATIAL = re.compile(
    r"\b("
    r"al norte|al sur|al este|al oeste|al noreste|al noroeste|al sureste|al suroeste|"
    r"a la izquierda|a la derecha|delante de|detras de|detrás de|junto a|a orillas|al borde|"
    r"cerca de|lejos de|frente a|enfrente de|dentro de|fuera de|encima de|debajo de|"
    r"sobre el|sobre la|bajo el|bajo la|entre .{1,80} y |"
    r"atraves|cruz[oó]|sali[oó] de|saliendo de|lleg[oó] a|llegando a|parti[oó] de|"
    r"se dirig[ií]a|march[oó]|regres[oó]|volvi[oó] a|sigui[oó] el|"
    r"r[ií]o arriba|r[ií]o abajo|desde .{1,80} hasta|"
    r"a \d+ (?:km|kil[oó]metros|leguas|d[ií]as)|"
    r"se extiende|se encuentra|est[aá] situad|limita|colinda|desemboca|nace en|"
    r"recorre|bordea|rodea|une .{1,60} con|conecta|separa"
    r")\b",
    re.IGNORECASE,
)

ABREV = re.compile(
    r"\b(Sr|Sra|Sres|Dr|Dra|D|Dña|etc|p|ej|n|núm|vol|cap|lib|fol|v|vs|aprox|s|a|C|d|"
    r"Emm|Ud|Uds|Vd|Vds)\.$",
    re.IGNORECASE,
)


def limpiar(texto: str) -> str:
    texto = texto.replace("\ufeff", " ").replace("\u200b", " ").replace("\u00ad", "")
    texto = texto.replace("\r\n", "\n").replace("\r", "\n")
    texto = re.sub(r"\[[0-9]{1,3}\]", "", texto)  # referencias wiki
    texto = re.sub(r"[ \t]+", " ", texto)
    return texto


def recortar_gutenberg(texto: str) -> str:
    inicio = texto.find("*** START OF")
    fin = texto.find("*** END OF")
    if inicio != -1:
        texto = texto[inicio:]
        texto = texto[texto.find("\n") + 1 :]
    if fin != -1:
        texto = texto[:fin]
    return texto


def dividir_oraciones(texto: str) -> list[str]:
    texto = re.sub(r"\n{2,}", "\n", texto)
    texto = re.sub(r"(?<!\n)\n(?!\n)", " ", texto)
    bruto = re.split(r"(?<=[.!?…])\s+(?=[¿¡\"«'A-ZÁÉÍÓÚÑÜ])", texto)
    oraciones: list[str] = []
    buffer = ""
    for parte in bruto:
        parte = parte.strip()
        if not parte:
            continue
        buffer = (buffer + " " + parte).strip() if buffer else parte
        if ABREV.search(buffer):
            continue
        oraciones.append(buffer)
        buffer = ""
    if buffer:
        oraciones.append(buffer)
    return oraciones


def palabras(s: str) -> int:
    return len(re.findall(r"[\wÁÉÍÓÚÜÑáéíóúüñ]+", s))


def normalizar(s: str) -> str:
    s = unicodedata.normalize("NFKC", s).lower()
    s = re.sub(r"[^\wáéíóúüñ ]+", "", s)
    return re.sub(r"\s+", " ", s).strip()


def main() -> None:
    fuentes = {
        "wiki": ["wiki_biobio.txt", "wiki_geografia_chile.txt", "wiki_camino_santiago.txt",
                 "wiki_atacama.txt", "wiki_andes.txt", "wiki_delta_nilo.txt",
                 "wiki_amazonas.txt", "wiki_magallanes.txt"],
        "literario": ["quijote.txt"],
        "historico": ["bernal_diaz.txt", "cabeza_de_vaca.txt"],
    }
    vistos: set[str] = set()
    registros: list[dict] = []
    for estrato, archivos in fuentes.items():
        for archivo in archivos:
            ruta = FUENTES / archivo
            if not ruta.exists():
                print(f"falta: {archivo}")
                continue
            texto = limpiar(ruta.read_text(encoding="utf-8", errors="replace"))
            if archivo.endswith(".txt") and ("quijote" in archivo or "bernal" in archivo or "cabeza" in archivo):
                texto = recortar_gutenberg(texto)
            oraciones = [" ".join(o.split()) for o in dividir_oraciones(texto)]
            n = 0
            for i, oracion in enumerate(oraciones):
                if not (15 <= palabras(oracion) <= 80):
                    continue
                if not SPATIAL.search(oracion):
                    continue
                clave = normalizar(oracion)
                if clave in vistos:
                    continue
                vistos.add(clave)
                anterior = oraciones[i - 1] if i > 0 else ""
                siguiente = oraciones[i + 1] if i + 1 < len(oraciones) else ""
                registros.append({
                    "fuente": archivo,
                    "estrato": estrato,
                    "indice_estrato": sum(1 for r in registros if r["estrato"] == estrato),
                    "indice_fuente": i,
                    "oracion": oracion,
                    "palabras": palabras(oracion),
                    "contexto_antes": anterior[:400],
                    "contexto_despues": siguiente[:400],
                })
                n += 1
            print(f"{archivo}: {n} candidatas")
    SALIDA.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in registros) + "\n",
        encoding="utf-8",
    )
    print(f"total: {len(registros)} -> {SALIDA}")


if __name__ == "__main__":
    main()
