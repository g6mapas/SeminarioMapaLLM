"""Verifica la coherencia de las particiones y de la selección provisional.

Comprueba, sin modificar nada:

1. Que cada grupo de fuga aparezca una sola vez y en una sola partición.
2. Que las fuentes del piloto sigan en `particion=piloto` y no se reutilicen, y que
   ningún texto aporte oraciones al piloto y a la selección salvo las excepciones de
   `TEXTOS_COMPARTIDOS_ACEPTADOS`.
3. Que todas las fuentes no piloto estén en `particiones.csv` y viceversa.
4. Que los hashes del registro y de las particiones coincidan con los archivos.
5. Que cada estrato y partición tenga candidatas suficientes para su cuota
   (déficit = aviso; con `--estricto`, error). El exceso de pool no es error.
6. Que haya al menos dos grupos por estrato y partición cuando el estrato
   tiene cuatro grupos o más.
7. Que la selección no repita oraciones, no mezcle particiones ni reutilice el
   piloto, que documentos, fichas y `revision.csv` sean coherentes, y que
   `calidad` y `anclaje` tengan valores válidos.
8. Que `corpus_500.csv` contenga las 50 oraciones del piloto más la selección.
9. Que no haya anotaciones en la carpeta de selección.

Uso:
  python verificar_particiones.py [--estricto]

El código de salida es 0 si no hay errores y 1 si hay alguno. Un pool con más
candidatas que la cuota no es un error: la selección recorta por cuota. Solo el
déficit es un aviso y, con `--estricto`, un error.
"""
from __future__ import annotations

import argparse
import sys
from collections import Counter, defaultdict
from pathlib import Path

import corpus_comun as comun

SALIDA = comun.AMPLIACION / "seleccion"

# Textos que, por decisión explícita, aportan oraciones al piloto y a la selección a
# la vez. Se informan como aviso; cualquier otro texto compartido es un error.
# Ver registros/change_log.md (2026-12-11).
TEXTOS_COMPARTIDOS_ACEPTADOS = {"quilpue_mapa_propio", "vina_mapa_propio"}


class Informe:
    def __init__(self) -> None:
        self.errores: list[str] = []
        self.avisos: list[str] = []
        self.comprobaciones: list[str] = []

    def error(self, mensaje: str) -> None:
        self.errores.append(mensaje)

    def aviso(self, mensaje: str) -> None:
        self.avisos.append(mensaje)

    def ok(self, mensaje: str) -> None:
        self.comprobaciones.append(mensaje)


def verificar_fuentes(
    fuentes: list[dict], particiones: list[dict], informe: Informe
) -> None:
    por_id = {fila["text_id"]: fila for fila in fuentes}
    if len(por_id) != len(fuentes):
        informe.error("hay text_id duplicados en fuentes.csv")

    grupos_piloto = {f["grupo_fuga"] for f in fuentes if f["particion"] == "piloto"}
    grupos_asignados = {f["grupo_fuga"] for f in particiones}
    repetidos = grupos_piloto & grupos_asignados
    if repetidos:
        informe.error(f"grupos del piloto reutilizados: {sorted(repetidos)}")
    else:
        informe.ok("las fuentes del piloto no se reutilizan")

    for fila in fuentes:
        if fila["particion"] == "piloto":
            continue
        if fila["text_id"] not in {p["text_id"] for p in particiones}:
            informe.error(f"fuente sin partición asignada: {fila['text_id']}")
    for fila in particiones:
        if fila["text_id"] not in por_id:
            informe.error(f"partición de una fuente inexistente: {fila['text_id']}")
            continue
        fuente = por_id[fila["text_id"]]
        if fuente["particion"] == "piloto":
            informe.error(f"partición asignada a una fuente del piloto: {fila['text_id']}")
        if fuente["estrato"] != fila["estrato"]:
            informe.error(
                f"{fila['text_id']}: estrato {fila['estrato']} != {fuente['estrato']}"
            )
        if fuente["hash"] and fila.get("hash") and fuente["hash"] != fila["hash"]:
            informe.error(f"{fila['text_id']}: hash distinto entre registro y partición")


def verificar_grupos(particiones: list[dict], informe: Informe) -> None:
    grupos = defaultdict(set)
    for fila in particiones:
        grupos[fila["grupo_fuga"]].add(fila["particion"])
    mezclados = {g: p for g, p in grupos.items() if len(p) > 1}
    if mezclados:
        informe.error(f"grupos en más de una partición: {mezclados}")
    else:
        informe.ok("cada grupo de fuga está en una sola partición")

    por_text_id = Counter(fila["text_id"] for fila in particiones)
    duplicados = [t for t, n in por_text_id.items() if n > 1]
    if duplicados:
        informe.error(f"text_id repetidos en particiones.csv: {duplicados}")


def verificar_hashes(
    fuentes: list[dict], particiones: list[dict], informe: Informe
) -> None:
    por_id = {fila["text_id"]: fila for fila in fuentes}
    revisados = 0
    for fila in particiones:
        fuente = por_id.get(fila["text_id"])
        if fuente is None:
            continue
        ruta = comun.ruta_fuente(fuente)
        if not ruta.exists():
            if fuente["estado"] == "existente":
                informe.error(f"{fila['text_id']}: el registro dice existente pero falta {ruta}")
            continue
        revisados += 1
        real = comun.sha256_archivo(ruta)
        if fuente["hash"] and real != fuente["hash"]:
            informe.error(f"{fila['text_id']}: el hash del archivo no coincide con el registro")
        if fila.get("hash") and real != fila["hash"]:
            informe.error(f"{fila['text_id']}: el hash del archivo no coincide con la partición")
    if revisados:
        informe.ok(f"hashes comprobados en {revisados} archivos existentes")


def verificar_cuotas(
    particiones: list[dict],
    candidatas: list[dict],
    cuotas: dict[str, dict],
    estricto: bool,
    informe: Informe,
) -> None:
    conteo: Counter = Counter()
    for fila in candidatas:
        conteo[(fila["estrato"], fila["grupo_fuga"])] += 1

    grupos: dict[tuple[str, str], set[str]] = defaultdict(set)
    for fila in particiones:
        grupos[(fila["estrato"], fila["particion"])].add(fila["grupo_fuga"])

    for estrato in comun.ESTRATOS:
        total_grupos = sum(
            len(grupos[(estrato, p)]) for p in ("dev", "test")
        )
        for particion in ("dev", "test"):
            cuota = cuotas[estrato][particion]
            disponibles = sum(
                conteo[(estrato, grupo)] for grupo in grupos[(estrato, particion)]
            )
            if disponibles < cuota:
                mensaje = (
                    f"{estrato}/{particion}: {disponibles} candidatas para una cuota "
                    f"de {cuota} (faltan {cuota - disponibles})"
                )
                if estricto:
                    informe.error(mensaje)
                else:
                    informe.aviso(mensaje)
            if total_grupos >= 4 and len(grupos[(estrato, particion)]) < 2:
                informe.error(
                    f"{estrato}/{particion}: menos de dos grupos de fuga "
                    f"({len(grupos[(estrato, particion)])})"
                )
    informe.ok("cuotas y grupos revisados")


def verificar_seleccion(
    seleccion: list[dict],
    particiones: list[dict],
    fuentes: list[dict],
    informe: Informe,
    salida: Path = SALIDA,
) -> None:
    if not seleccion:
        informe.aviso("no hay selección provisional (pool vacío)")
        return

    mapa_particiones = {fila["grupo_fuga"]: fila for fila in particiones}
    ids = [fila["doc_id"] for fila in seleccion]
    if len(ids) != len(set(ids)):
        informe.error("doc_id repetidos en la selección")
    if any(fila["doc_id"] != fila["oracion_id"] for fila in seleccion):
        informe.error("oracion_id y doc_id no coinciden")

    vistos: dict[str, str] = {}
    for fila in seleccion:
        particion = mapa_particiones.get(fila["grupo_fuga"])
        if particion is None:
            informe.error(f"{fila['doc_id']}: grupo sin partición asignada")
            continue
        if particion["particion"] != fila["particion"]:
            informe.error(
                f"{fila['doc_id']}: partición {fila['particion']} != "
                f"{particion['particion']}"
            )
        if particion["estrato"] != fila["estrato"]:
            informe.error(
                f"{fila['doc_id']}: estrato {fila['estrato']} != {particion['estrato']}"
            )
        clave = comun.normalizar(fila["texto"])
        if clave in vistos:
            informe.error(
                f"{fila['doc_id']}: oración repetida con {vistos[clave]}"
            )
        vistos[clave] = fila["doc_id"]
        if fila.get("calidad") not in {"fuerte", "debil"}:
            informe.error(f"{fila['doc_id']}: calidad inválida {fila.get('calidad')!r}")
        if fila.get("anclaje") not in {"concreto", "sin_anclaje"}:
            informe.error(f"{fila['doc_id']}: anclaje inválido {fila.get('anclaje')!r}")

    grupos_piloto = {f["grupo_fuga"] for f in fuentes if f.get("particion") == "piloto"}
    reutilizados = {f["grupo_fuga"] for f in seleccion} & grupos_piloto
    if reutilizados:
        informe.error(f"la selección reutiliza grupos del piloto: {sorted(reutilizados)}")

    documentos = salida / "documentos"
    fichas = salida / "fichas"
    for fila in seleccion:
        documento = documentos / f"{fila['doc_id']}.txt"
        ficha = fichas / f"{fila['doc_id']}.md"
        if not documento.exists():
            informe.error(f"{fila['doc_id']}: falta el documento")
        elif documento.read_text(encoding="utf-8").strip() != fila["texto"].strip():
            informe.error(f"{fila['doc_id']}: el documento no coincide con el CSV")
        if not ficha.exists():
            informe.error(f"{fila['doc_id']}: falta la ficha")
        elif fila["texto"] not in ficha.read_text(encoding="utf-8"):
            informe.error(f"{fila['doc_id']}: la ficha no contiene la oración")

    revision = salida / "revision.csv"
    if not revision.exists():
        informe.error("falta revision.csv")
    else:
        filas_revision = comun.leer_csv(revision)
        if [f["doc_id"] for f in filas_revision] != ids:
            informe.error("revision.csv no coincide con la selección")

    anotaciones = list(salida.rglob("*.json"))
    if anotaciones:
        informe.error(f"hay archivos de anotación en la selección: {anotaciones}")
    else:
        informe.ok("la selección no contiene anotaciones")

    fuertes = sum(1 for f in seleccion if f.get("calidad") == "fuerte")
    ancladas = sum(1 for f in seleccion if f.get("anclaje") == "concreto")
    informe.ok(
        f"selección coherente: {len(seleccion)} documentos "
        f"({fuertes} fuertes, {ancladas} con anclaje concreto)"
    )


def verificar_corpus_500(
    seleccion: list[dict], pilotos: list[dict], informe: Informe, salida: Path = SALIDA
) -> None:
    ruta = salida / "corpus_500.csv"
    if not ruta.exists():
        informe.error("falta corpus_500.csv")
        return
    filas = comun.leer_csv(ruta)
    esperado = len(pilotos) + len(seleccion)
    if len(filas) != esperado:
        informe.error(
            f"corpus_500.csv tiene {len(filas)} filas; se esperaban {esperado}"
        )
    ids = [fila["doc_id"] for fila in filas]
    if len(ids) != len(set(ids)):
        informe.error("corpus_500.csv tiene doc_id repetidos")
    if sum(1 for f in filas if f["origen"] == "piloto") != len(pilotos):
        informe.error("corpus_500.csv no contiene las 50 oraciones del piloto")
    informe.ok(f"corpus_500.csv: {len(filas)} filas ({len(pilotos)} piloto + {len(seleccion)} ampliación)")


def verificar_textos_compartidos(
    pilotos: list[dict], seleccion: list[dict], informe: Informe
) -> None:
    """Detecta textos con oraciones en el piloto y en la selección a la vez."""
    compartidos = {f["text_id"] for f in pilotos} & {f["text_id"] for f in seleccion}
    for text_id in sorted(compartidos):
        if text_id in TEXTOS_COMPARTIDOS_ACEPTADOS:
            informe.aviso(f"texto compartido entre piloto y selección (excepción aceptada): {text_id}")
        else:
            informe.error(f"texto compartido entre piloto y selección: {text_id}")
    if not compartidos - TEXTOS_COMPARTIDOS_ACEPTADOS:
        informe.ok("ningún texto no autorizado aparece en el piloto y en la selección")


def main() -> int:
    parser = argparse.ArgumentParser(description="Verifica particiones y selección")
    parser.add_argument("--fuentes", type=Path, default=comun.AMPLIACION / "fuentes.csv")
    parser.add_argument("--particiones", type=Path, default=comun.AMPLIACION / "particiones.csv")
    parser.add_argument("--candidatas", type=Path, default=comun.AMPLIACION / "candidatas.jsonl")
    parser.add_argument("--cuotas", type=Path, default=comun.AMPLIACION / "cuotas.csv")
    parser.add_argument("--seleccion", type=Path, default=SALIDA / "oraciones_ampliacion.csv")
    parser.add_argument("--salida", type=Path, default=SALIDA)
    parser.add_argument("--pilotos", type=Path, default=comun.PILOTO / "oraciones_piloto.csv")
    parser.add_argument("--estricto", action="store_true")
    args = parser.parse_args()

    informe = Informe()
    if not args.particiones.exists():
        informe.error(f"no existe {args.particiones}")
    if not args.fuentes.exists():
        informe.error(f"no existe {args.fuentes}")
    if informe.errores:
        for error in informe.errores:
            print(f"[ERROR] {error}", file=sys.stderr)
        return 1

    fuentes = comun.leer_csv(args.fuentes)
    particiones = comun.leer_csv(args.particiones)
    candidatas = comun.leer_jsonl(args.candidatas) if args.candidatas.exists() else []
    cuotas = comun.leer_cuotas(args.cuotas)
    pilotos = comun.leer_csv(args.pilotos) if args.pilotos.exists() else []
    seleccion = comun.leer_csv(args.seleccion) if args.seleccion.exists() else []

    verificar_fuentes(fuentes, particiones, informe)
    verificar_grupos(particiones, informe)
    verificar_hashes(fuentes, particiones, informe)
    verificar_cuotas(particiones, candidatas, cuotas, args.estricto, informe)
    verificar_seleccion(seleccion, particiones, fuentes, informe, args.salida)
    verificar_corpus_500(seleccion, pilotos, informe, args.salida)
    verificar_textos_compartidos(pilotos, seleccion, informe)

    for comprobacion in informe.comprobaciones:
        print(f"[OK] {comprobacion}")
    for aviso in informe.avisos:
        print(f"[aviso] {aviso}")
    for error in informe.errores:
        print(f"[ERROR] {error}", file=sys.stderr)

    print(
        f"\n{len(informe.comprobaciones)} comprobaciones, "
        f"{len(informe.avisos)} avisos, {len(informe.errores)} errores"
    )
    return 0 if not informe.errores else 1


if __name__ == "__main__":
    raise SystemExit(main())
