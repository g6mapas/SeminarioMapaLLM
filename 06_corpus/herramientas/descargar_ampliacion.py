"""Descarga las fuentes pendientes de la ampliación del corpus.

Lee `06_corpus/ampliacion/fuentes.csv`, descarga las filas con
`estado=pendiente` desde Project Gutenberg o la API de Wikipedia, guarda el
archivo en la ruta indicada y actualiza `hash`, `fecha_descarga` y `estado`.

Las filas con `estado=por_escribir` se registran cuando el archivo ya existe: son
textos ficticios redactados para el proyecto. Si el archivo no existe, se omiten.

Uso:
  python descargar_ampliacion.py [--solo ID1,ID2] [--limite N]
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import urllib.parse
import urllib.request
from pathlib import Path

import corpus_comun as comun

UA = "SeminarioMapaLLM/0.1 (proyecto academico; contacto: local)"


def get(url: str) -> bytes:
    solicitud = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(solicitud, timeout=90) as respuesta:
        return respuesta.read()


def id_gutenberg(url: str) -> int | None:
    coincidencia = re.search(r"gutenberg\.org/ebooks/(\d+)", url)
    return int(coincidencia.group(1)) if coincidencia else None


def descargar_gutenberg(gid: int, destino: Path) -> None:
    url = f"https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt"
    destino.write_bytes(get(url))


def descargar_wikipedia(titulo: str, destino: Path) -> None:
    parametros = {
        "action": "query",
        "prop": "extracts",
        "explaintext": "1",
        "redirects": "1",
        "format": "json",
        "titles": titulo,
    }
    url = "https://es.wikipedia.org/w/api.php?" + urllib.parse.urlencode(parametros)
    datos = json.loads(get(url).decode("utf-8"))
    paginas = datos["query"]["pages"]
    pagina = next(iter(paginas.values()))
    texto = pagina.get("extract", "")
    if not texto:
        raise ValueError(f"Wikipedia no devolvió extracto para {titulo!r}")
    destino.write_text(texto, encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Descarga las fuentes pendientes de la ampliación")
    parser.add_argument("--fuentes", type=Path, default=comun.AMPLIACION / "fuentes.csv")
    parser.add_argument("--solo", default=None, help="lista de text_id separada por comas")
    parser.add_argument("--limite", type=int, default=None, help="máximo de descargas en esta pasada")
    args = parser.parse_args()

    filas = comun.leer_csv(args.fuentes)
    solo = {s.strip() for s in args.solo.split(",")} if args.solo else None
    descargas = 0
    errores = 0

    for fila in filas:
        if solo is not None and fila["text_id"] not in solo:
            continue
        if fila["estado"] == "por_escribir":
            destino = comun.CORPUS / fila["ruta"]
            if destino.exists():
                fila["hash"] = comun.sha256_archivo(destino)
                fila["fecha_descarga"] = dt.date.today().isoformat()
                fila["estado"] = "existente"
                print(f"[escrita] {fila['text_id']} ({destino.stat().st_size} bytes)")
            else:
                print(f"[omitida] {fila['text_id']}: texto por escribir")
            continue
        destino = comun.CORPUS / fila["ruta"]
        if destino.exists():
            fila["hash"] = comun.sha256_archivo(destino)
            fila["estado"] = "existente"
            print(f"[existente] {fila['text_id']}")
            continue
        if args.limite is not None and descargas >= args.limite:
            break

        destino.parent.mkdir(parents=True, exist_ok=True)
        try:
            gid = id_gutenberg(fila["url"])
            if gid is not None:
                descargar_gutenberg(gid, destino)
            elif "wikipedia.org/wiki/" in fila["url"]:
                descargar_wikipedia(fila["titulo"], destino)
            else:
                raise ValueError(f"URL no reconocida: {fila['url']!r}")
        except Exception as exc:  # noqa: BLE001
            errores += 1
            print(f"[fallo] {fila['text_id']}: {type(exc).__name__}: {exc}")
            continue

        fila["hash"] = comun.sha256_archivo(destino)
        fila["fecha_descarga"] = dt.date.today().isoformat()
        fila["estado"] = "existente"
        descargas += 1
        print(f"[descargada] {fila['text_id']} ({destino.stat().st_size} bytes)")

    comun.escribir_csv(args.fuentes, filas, comun.CAMPOS_FUENTES)
    print(f"\ndescargas: {descargas}, errores: {errores}, filas: {len(filas)}")
    return 0 if errores == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
