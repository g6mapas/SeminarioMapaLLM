"""Descarga las fuentes del piloto a 06_corpus/piloto/fuentes/.

Solo usa textos de dominio público o con licencia compatible.
No se descarga nada si el archivo ya existe.
"""
from __future__ import annotations

import json
import urllib.parse
import urllib.request
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
FUENTES = BASE / "piloto" / "fuentes"
FUENTES.mkdir(parents=True, exist_ok=True)

UA = "SeminarioMapaLLM/0.1 (proyecto academico; contacto: local)"


def get(url: str) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def save(name: str, data: bytes) -> None:
    path = FUENTES / name
    if path.exists():
        print(f"ya existe: {name}")
        return
    path.write_bytes(data)
    print(f"guardado: {name} ({len(data)} bytes)")


def gutenberg(gid: int, name: str) -> None:
    url = f"https://www.gutenberg.org/cache/epub/{gid}/pg{gid}.txt"
    try:
        save(name, get(url))
    except Exception as exc:  # noqa: BLE001
        print(f"fallo {name}: {exc}")


def wikipedia(title: str, name: str) -> None:
    params = {
        "action": "query",
        "prop": "extracts",
        "explaintext": "1",
        "redirects": "1",
        "format": "json",
        "titles": title,
    }
    url = "https://es.wikipedia.org/w/api.php?" + urllib.parse.urlencode(params)
    try:
        data = json.loads(get(url).decode("utf-8"))
        pages = data["query"]["pages"]
        page = next(iter(pages.values()))
        text = page.get("extract", "")
        if not text:
            print(f"sin extracto: {title}")
            return
        save(name, text.encode("utf-8"))
    except Exception as exc:  # noqa: BLE001
        print(f"fallo {name}: {exc}")


if __name__ == "__main__":
    # Dominio público (Project Gutenberg)
    gutenberg(2000, "quijote.txt")          # Don Quijote de la Mancha
    gutenberg(64945, "bernal_diaz.txt")      # Verdadera historia... (vol. 1)
    gutenberg(11071, "cabeza_de_vaca.txt")   # Naufragios

    # Wikipedia en espanol, CC BY-SA
    articulos = {
        "Río Biobío": "wiki_biobio.txt",
        "Geografía de Chile": "wiki_geografia_chile.txt",
        "Camino de Santiago": "wiki_camino_santiago.txt",
        "Desierto de Atacama": "wiki_atacama.txt",
        "Cordillera de los Andes": "wiki_andes.txt",
        "Delta del Nilo": "wiki_delta_nilo.txt",
        "Cuenca del Amazonas": "wiki_amazonas.txt",
        "Estrecho de Magallanes": "wiki_magallanes.txt",
    }
    for title, name in articulos.items():
        wikipedia(title, name)
