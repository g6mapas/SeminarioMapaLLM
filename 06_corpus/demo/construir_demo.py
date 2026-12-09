"""Construye el cuento de demostración y su archivo de oraciones.

El cuento es original, ficticio y se distribuye con CC BY 4.0. No forma parte
del corpus de 500 oraciones ni del piloto: sirve para mostrar el pipeline con un
texto corto y legible, sin necesidad de anotación humana.

El archivo de oraciones incluye, además del cuento, ocho controles negativos:
oraciones sin nombres de lugar ni relaciones espaciales que permiten detectar
extracciones inventadas. Los controles no son gold; su etiqueta esperada se
deduce por construcción.

Uso:
  python construir_demo.py
"""
from __future__ import annotations

import csv
import json
from pathlib import Path

BASE = Path(__file__).resolve().parent

ORACIONES = [
    "Tomás vivía en Villa Roble, un pueblo pequeño al norte del río Claro.",
    "Al este de la villa se levantaba el cerro Alto, cubierto de pinos.",
    "Entre el pueblo y el cerro corría un sendero de tierra.",
    "Al final del sendero había un puente de piedra sobre el río Claro.",
    "Al otro lado del puente comenzaba el bosque de los Susurros.",
    "En el centro del bosque crecía un roble enorme, más alto que los demás árboles.",
    "Bajo las raíces del roble vivía una zorra llamada Luna.",
    "Una mañana, Tomás salió de Villa Roble con su mochila y cruzó el puente.",
    "Siguió el sendero hacia el este durante dos horas.",
    "Al llegar al roble, dejó una manzana junto a una piedra blanca.",
    "Luna salió de su madriguera y olfateó la manzana.",
    "Después, la zorra corrió hacia el arroyo que nacía al sur del bosque.",
    "Tomás la siguió hasta una cueva escondida detrás de una cascada.",
    "Dentro de la cueva encontró un mapa dibujado en corteza de abedul.",
    "El mapa mostraba un camino desde Villa Roble hasta la laguna Esmeralda, al oeste del cerro Alto.",
    "Tomás volvió al pueblo antes del anochecer y guardó el mapa en un cajón.",
]

CONTROLES = [
    "Tomás contó diez ovejas antes de dormirse.",
    "Luna era una zorra curiosa y despierta.",
    "La manzana estaba dulce y crujiente.",
    "Aquella tarde, el abuelo le enseñó a silbar.",
    "La zorra recordó el sabor de las moras.",
    "Nadie supo nunca quién había escrito la canción.",
    "El cajón estaba cerrado con llave.",
    "Tomás se rió de la ocurrencia de la zorra.",
]

PARRAFOS = [(0, 3), (3, 7), (7, 11), (11, 16)]

FUENTE = {
    "text_id": "demo_mapa_tomas",
    "titulo": "El mapa de Tomás",
    "autor": "Seminario Mapa LLM",
    "anio": 2026,
    "genero": "fictional",
    "marco_referencia": "mixed",
    "modo_espacial": "geographic",
    "licencia": "CC BY 4.0",
    "url": None,
}


def escribir_cuento() -> None:
    lineas = [
        "# El mapa de Tomás",
        "",
        "Cuento original de demostración. Autoría del Seminario Mapa LLM, 2026.",
        "Licencia: CC BY 4.0. No forma parte del corpus de evaluación.",
        "",
    ]
    for inicio, fin in PARRAFOS:
        lineas.append(" ".join(ORACIONES[inicio:fin]))
        lineas.append("")
    (BASE / "cuento_el_mapa_de_tomas.md").write_text(
        "\n".join(lineas), encoding="utf-8"
    )


def filas_demo() -> list[dict]:
    """Devuelve las oraciones del cuento y los controles negativos mezclados.

    Las oraciones del cuento conservan sus identificadores DEMO01–DEMO16 y su
    posición narrativa. Los controles se numeran a continuación y se intercalan
    en el archivo para que la lista no tenga un bloque final de negativos; cada
    oración se procesa de forma independiente, así que el orden no altera la
    extracción.
    """
    filas_cuento = []
    for indice, texto in enumerate(ORACIONES):
        doc_id = f"DEMO{indice + 1:02d}"
        filas_cuento.append(
            {
                "doc_id": doc_id,
                "oracion_id": doc_id,
                "text_id": FUENTE["text_id"],
                "posicion": indice + 1,
                "oracion": texto,
                "contexto_antes": ORACIONES[indice - 1] if indice > 0 else None,
                "contexto_despues": (
                    ORACIONES[indice + 1] if indice + 1 < len(ORACIONES) else None
                ),
                "titulo": FUENTE["titulo"],
                "autor": FUENTE["autor"],
                "anio": FUENTE["anio"],
                "genero": FUENTE["genero"],
                "marco_referencia": FUENTE["marco_referencia"],
                "modo_espacial": FUENTE["modo_espacial"],
                "licencia": FUENTE["licencia"],
                "url": FUENTE["url"],
                "control": None,
            }
        )

    filas_control = []
    for indice, texto in enumerate(CONTROLES):
        doc_id = f"DEMO{len(ORACIONES) + indice + 1:02d}"
        filas_control.append(
            {
                "doc_id": doc_id,
                "oracion_id": doc_id,
                "text_id": "demo_controles_negativos",
                "posicion": None,
                "oracion": texto,
                "contexto_antes": None,
                "contexto_despues": None,
                "titulo": "Controles negativos de la demo",
                "autor": FUENTE["autor"],
                "anio": FUENTE["anio"],
                "genero": FUENTE["genero"],
                "marco_referencia": FUENTE["marco_referencia"],
                "modo_espacial": FUENTE["modo_espacial"],
                "licencia": FUENTE["licencia"],
                "url": FUENTE["url"],
                "control": "negativo",
            }
        )

    filas: list[dict] = []
    controles = iter(filas_control)
    for indice, fila in enumerate(filas_cuento, start=1):
        filas.append(fila)
        if indice % 2 == 0:
            control = next(controles, None)
            if control is not None:
                filas.append(control)
    # Si hubiera más controles que huecos de intercalado, se añaden al final para
    # no perder ninguno; con la lista actual (8 controles, 16 oraciones) no sobra.
    filas.extend(controles)
    return filas


def escribir_oraciones() -> None:
    filas = filas_demo()
    (BASE / "oraciones_demo.jsonl").write_text(
        "\n".join(json.dumps(f, ensure_ascii=False) for f in filas) + "\n",
        encoding="utf-8",
    )
    with (BASE / "oraciones_demo.csv").open(
        "w", encoding="utf-8", newline=""
    ) as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=list(filas[0]))
        escritor.writeheader()
        escritor.writerows(filas)


def main() -> int:
    escribir_cuento()
    escribir_oraciones()
    cuento = (BASE / "cuento_el_mapa_de_tomas.md").read_text(encoding="utf-8")
    faltantes = [o for o in ORACIONES if o not in cuento]
    if faltantes:
        raise SystemExit(f"oraciones ausentes del cuento: {faltantes}")
    print(
        f"Cuento y {len(ORACIONES)} oraciones generados en {BASE}; "
        f"añadidos {len(CONTROLES)} controles negativos"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
