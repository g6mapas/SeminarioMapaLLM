"""Asigna las fuentes de la ampliación a las particiones dev y test.

La unidad de asignación es el **grupo de fuga** (`grupo_fuga`), no la oración:
todas las oraciones de una misma obra caen en la misma partición para evitar
fuga de información entre desarrollo y evaluación. Las fuentes del piloto
quedan fijas en `particion=piloto` y no se reutilizan.

El reparto es determinista:

1. Se ordenan los grupos por el SHA-256 de `grupo_fuga`.
2. Se estima el rendimiento de cada grupo con las candidatas ya extraídas. Para
   las fuentes aún no descargadas se usa la mediana del estrato.
3. Un reparto voraz equilibra la cobertura relativa de las cuotas `dev` y
   `test` de `cuotas.csv`.
4. Se garantizan al menos dos grupos por estrato y partición cuando el estrato
   tiene cuatro grupos o más.

Salidas:
  - `06_corpus/ampliacion/particiones.csv`
  - `06_corpus/ampliacion/particiones.md`

Uso:
  python asignar_particiones.py [--estricto]

Con `--estricto` el código de salida es 1 si alguna partición no alcanza su
cuota. Sin ese indicador solo se informa del déficit: mientras falten fuentes
por descargar, el déficit es esperable. Un exceso de candidatas no es un error.
"""
from __future__ import annotations

import argparse
import hashlib
import statistics
import sys
from collections import defaultdict
from pathlib import Path

import corpus_comun as comun

CAMPOS_SALIDA = [
    "text_id", "obra_id", "grupo_fuga", "estrato", "particion",
    "n_candidatas", "n_candidatas_estimadas", "estado", "hash",
]

RENDIMIENTO_POR_DEFECTO = 40


def orden_grupo(grupo: str) -> str:
    """Orden determinista e independiente del orden del registro."""
    return hashlib.sha256(grupo.encode("utf-8")).hexdigest()


def agrupar(fuentes: list[dict], candidatas: list[dict]) -> dict[str, dict]:
    """Agrupa las fuentes por `grupo_fuga` y cuenta sus candidatas."""
    conteo: dict[str, int] = defaultdict(int)
    for fila in candidatas:
        conteo[fila["grupo_fuga"]] += 1

    grupos: dict[str, dict] = {}
    for fila in fuentes:
        if fila["particion"] == "piloto":
            continue
        grupo = fila["grupo_fuga"]
        registro = grupos.setdefault(
            grupo,
            {
                "grupo_fuga": grupo,
                "estrato": fila["estrato"],
                "text_ids": [],
                "n_candidatas": 0,
                "estado": "pendiente",
            },
        )
        if registro["estrato"] != fila["estrato"]:
            raise ValueError(
                f"el grupo {grupo!r} mezcla estratos: "
                f"{registro['estrato']} y {fila['estrato']}"
            )
        registro["text_ids"].append(fila["text_id"])
        registro["n_candidatas"] = max(registro["n_candidatas"], conteo.get(grupo, 0))
        if fila["estado"] == "existente":
            registro["estado"] = "existente"

    for registro in grupos.values():
        registro["text_ids"].sort()
        registro["orden"] = orden_grupo(registro["grupo_fuga"])
    return grupos


def estimar_rendimientos(grupos: list[dict]) -> dict[str, float]:
    """Estima las candidatas por grupo; usa la mediana del estrato si faltan."""
    conocidos = [g["n_candidatas"] for g in grupos if g["n_candidatas"] > 0]
    mediana = statistics.median(conocidos) if conocidos else RENDIMIENTO_POR_DEFECTO
    return {
        g["grupo_fuga"]: float(g["n_candidatas"]) if g["n_candidatas"] > 0 else float(mediana)
        for g in grupos
    }


def objetivos_grupos(n: int, cuota_dev: int, cuota_test: int) -> tuple[int, int]:
    """Reparte el número de grupos con la misma proporción que las cuotas."""
    if n <= 0:
        return 0, 0
    total = max(cuota_dev, 0) + max(cuota_test, 0)
    if total <= 0:
        return 0, n
    n_dev = int(round(n * max(cuota_dev, 0) / total))
    if n >= 2:
        n_dev = max(1, min(n_dev, n - 1))
    else:
        n_dev = 0
    if n >= 4:
        n_dev = max(2, min(n_dev, n - 2))
    return n_dev, n - n_dev


def secuencia_particiones(n_dev: int, n_test: int) -> list[str]:
    """Entrelaza dev y test con la proporción pedida (Bresenham)."""
    secuencia: list[str] = []
    total = n_dev + n_test
    if total <= 0:
        return secuencia
    acumulado = 0
    for _ in range(total):
        acumulado += n_dev
        if acumulado >= total:
            secuencia.append("dev")
            acumulado -= total
        else:
            secuencia.append("test")
    return secuencia


def asignar_estrato(
    grupos: list[dict], cuota_dev: int, cuota_test: int
) -> dict[str, str]:
    """Reparte los grupos de un estrato entre dev y test.

    Primero fija cuántos grupos van a cada partición con la proporción de las
    cuotas y los asigna en orden determinista. Después intercambia grupos si
    alguna partición no alcanza su cuota de candidatas, sin alterar el número
    de grupos.
    """
    if not grupos:
        return {}

    ordenados = sorted(grupos, key=lambda g: g["orden"])
    estimaciones = estimar_rendimientos(ordenados)
    n_dev, n_test = objetivos_grupos(len(ordenados), cuota_dev, cuota_test)
    secuencia = secuencia_particiones(n_dev, n_test)

    reparto: dict[str, str] = {}
    for grupo, particion in zip(ordenados, secuencia):
        reparto[grupo["grupo_fuga"]] = particion

    cuotas = {"dev": max(cuota_dev, 0), "test": max(cuota_test, 0)}

    def rendimiento(particion: str) -> float:
        return sum(
            estimaciones[g["grupo_fuga"]]
            for g in ordenados
            if reparto.get(g["grupo_fuga"]) == particion
        )

    def intercambiar(destino: str) -> bool:
        """Mueve el grupo mayor del origen y devuelve el menor del destino."""
        origen = "test" if destino == "dev" else "dev"
        en_destino = [g for g in ordenados if reparto.get(g["grupo_fuga"]) == destino]
        en_origen = [g for g in ordenados if reparto.get(g["grupo_fuga"]) == origen]
        if not en_destino or not en_origen:
            return False
        mayor = max(en_origen, key=lambda g: (estimaciones[g["grupo_fuga"]], g["orden"]))
        menor = min(en_destino, key=lambda g: (estimaciones[g["grupo_fuga"]], g["orden"]))
        if estimaciones[mayor["grupo_fuga"]] <= estimaciones[menor["grupo_fuga"]]:
            return False
        if (
            rendimiento(origen)
            - estimaciones[mayor["grupo_fuga"]]
            + estimaciones[menor["grupo_fuga"]]
            < cuotas[origen]
        ):
            return False
        reparto[mayor["grupo_fuga"]] = destino
        reparto[menor["grupo_fuga"]] = origen
        return True

    for particion in ("dev", "test"):
        intentos = 0
        while rendimiento(particion) < cuotas[particion] and intentos < len(ordenados):
            if not intercambiar(particion):
                break
            intentos += 1

    return reparto


def resumir(
    grupos: dict[str, dict], reparto: dict[str, str], cuotas: dict[str, dict]
) -> list[dict]:
    """Construye el resumen por estrato y partición."""
    filas = []
    for estrato in comun.ESTRATOS:
        del_estrato = [g for g in grupos.values() if g["estrato"] == estrato]
        estimaciones = estimar_rendimientos(del_estrato)
        for particion in ("dev", "test"):
            miembros = [g for g in del_estrato if reparto.get(g["grupo_fuga"]) == particion]
            filas.append(
                {
                    "estrato": estrato,
                    "particion": particion,
                    "cuota": cuotas[estrato][particion],
                    "grupos": len(miembros),
                    "candidatas": sum(g["n_candidatas"] for g in miembros),
                    "estimadas": int(round(sum(estimaciones[g["grupo_fuga"]] for g in miembros))),
                    "disponibles": sum(1 for g in miembros if g["estado"] == "existente"),
                }
            )
    return filas


def desviacion(valor: float, cuota: float) -> float:
    if cuota <= 0:
        return 0.0
    return (valor - cuota) / cuota


def escribir_markdown(
    ruta: Path, resumen: list[dict], avisos: list[str]
) -> None:
    lineas = [
        "# Asignación de particiones de la ampliación",
        "",
        "Asignación determinista por grupo de fuga. Las fuentes del piloto no se",
        "reutilizan. La cobertura se calcula con las candidatas ya extraídas; la",
        "columna «estimadas» añade una estimación para las fuentes pendientes.",
        "",
        "La cobertura indica cuántas candidatas aporta la partición. Un valor",
        "superior a la cuota es normal: la selección recorta por cuota. Solo el",
        "déficit se marca como problema.",
        "",
        "| Estrato | Partición | Cuota | Grupos | Candidatas | Estimadas | Cobertura | Estado |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for fila in resumen:
        desv = desviacion(fila["candidatas"], fila["cuota"])
        estado = "OK" if fila["candidatas"] >= fila["cuota"] else "déficit"
        lineas.append(
            f"| {fila['estrato']} | {fila['particion']} | {fila['cuota']} | "
            f"{fila['grupos']} | {fila['candidatas']} | {fila['estimadas']} | "
            f"{desv:+.0%} | {estado} |"
        )

    total_cuota = sum(f["cuota"] for f in resumen)
    total_candidatas = sum(f["candidatas"] for f in resumen)
    total_estimadas = sum(f["estimadas"] for f in resumen)
    lineas += [
        "",
        "## Cobertura global",
        "",
        f"- Cuota dev + test: {total_cuota} oraciones.",
        f"- Candidatas disponibles: {total_candidatas}.",
        f"- Candidatas estimadas: {total_estimadas}.",
        "",
        "## Avisos",
        "",
    ]
    lineas += [f"- {aviso}" for aviso in avisos] if avisos else ["- Ninguno."]
    lineas += [
        "",
        "## Reglas",
        "",
        "- Un grupo de fuga completo se asigna a una sola partición.",
        "- Las fuentes del piloto quedan en `particion=piloto`.",
        "- La asignación no selecciona oraciones; solo fija el marco de muestreo.",
        "- La selección provisional se detiene si una partición no alcanza su cuota.",
        "",
    ]
    ruta.write_text("\n".join(lineas), encoding="utf-8")


def main() -> int:
    parser = argparse.ArgumentParser(description="Asigna particiones por grupo de fuga")
    parser.add_argument("--fuentes", type=Path, default=comun.AMPLIACION / "fuentes.csv")
    parser.add_argument("--candidatas", type=Path, default=comun.AMPLIACION / "candidatas.jsonl")
    parser.add_argument("--cuotas", type=Path, default=comun.AMPLIACION / "cuotas.csv")
    parser.add_argument("--salida-csv", type=Path, default=comun.AMPLIACION / "particiones.csv")
    parser.add_argument("--salida-md", type=Path, default=comun.AMPLIACION / "particiones.md")
    parser.add_argument("--estricto", action="store_true")
    args = parser.parse_args()

    fuentes = comun.leer_csv(args.fuentes)
    candidatas = comun.leer_jsonl(args.candidatas) if args.candidatas.exists() else []
    cuotas = comun.leer_cuotas(args.cuotas)
    grupos = agrupar(fuentes, candidatas)

    reparto: dict[str, str] = {}
    for estrato in comun.ESTRATOS:
        del_estrato = [g for g in grupos.values() if g["estrato"] == estrato]
        reparto.update(
            asignar_estrato(del_estrato, cuotas[estrato]["dev"], cuotas[estrato]["test"])
        )

    filas = []
    estimaciones: dict[str, float] = {}
    for estrato in comun.ESTRATOS:
        estimaciones.update(
            estimar_rendimientos([g for g in grupos.values() if g["estrato"] == estrato])
        )
    for grupo in sorted(grupos.values(), key=lambda g: (g["estrato"], g["grupo_fuga"])):
        particion = reparto.get(grupo["grupo_fuga"])
        if particion is None:
            continue
        for text_id in grupo["text_ids"]:
            fuente = next(f for f in fuentes if f["text_id"] == text_id)
            filas.append(
                {
                    "text_id": text_id,
                    "obra_id": fuente["obra_id"],
                    "grupo_fuga": grupo["grupo_fuga"],
                    "estrato": grupo["estrato"],
                    "particion": particion,
                    "n_candidatas": grupo["n_candidatas"],
                    "n_candidatas_estimadas": int(
                        round(estimaciones[grupo["grupo_fuga"]])
                    ),
                    "estado": fuente["estado"],
                    "hash": fuente["hash"],
                }
            )

    comun.escribir_csv(args.salida_csv, filas, CAMPOS_SALIDA)

    resumen = resumir(grupos, reparto, cuotas)
    avisos: list[str] = []
    for fila in resumen:
        if fila["cuota"] > 0 and fila["candidatas"] < fila["cuota"]:
            avisos.append(
                f"{fila['estrato']}/{fila['particion']}: {fila['candidatas']} candidatas "
                f"para una cuota de {fila['cuota']} (faltan "
                f"{fila['cuota'] - fila['candidatas']})."
            )
        if fila["grupos"] == 0:
            avisos.append(f"{fila['estrato']}/{fila['particion']}: sin grupos asignados.")
        elif fila["grupos"] < 2:
            avisos.append(
                f"{fila['estrato']}/{fila['particion']}: un solo grupo; el mínimo "
                "recomendado es dos."
            )
    if not any(g["estrato"] == "S3" and g["estado"] == "existente" for g in grupos.values()):
        avisos.append("S3 no tiene fuentes existentes: hay que escribir los textos propios.")
    if not any(g["estrato"] == "S3" for g in grupos.values()):
        avisos.append("S3 no tiene grupos planificados.")

    escribir_markdown(args.salida_md, resumen, avisos)

    print(f"grupos: {len(grupos)}, filas: {len(filas)} -> {args.salida_csv}")
    for fila in resumen:
        print(
            f"  {fila['estrato']}/{fila['particion']}: "
            f"{fila['grupos']} grupos, {fila['candidatas']} candidatas "
            f"(cuota {fila['cuota']}, estimadas {fila['estimadas']})"
        )
    for aviso in avisos:
        print(f"  [aviso] {aviso}")

    if args.estricto:
        incumplidas = [
            f for f in resumen
            if f["cuota"] > 0 and f["candidatas"] < f["cuota"]
        ]
        if incumplidas:
            print(
                f"\n{len(incumplidas)} particiones con déficit de candidatas.",
                file=sys.stderr,
            )
            return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
