"""Valida anotaciones JSON contra el esquema v0.2 y sus invariantes.

Uso:
  python validar_anotaciones.py --anotaciones RUTA [--textos RUTA] [--excluir PATRON] [--json]

`RUTA` puede ser un archivo .json o un directorio con archivos .json.
`--textos` apunta al directorio con los documentos originales (P01.txt, ...).
Si no se indica, se valida todo lo que no requiere el texto completo.

Códigos:
  A000 error de JSON Schema
  A001 entidad sin tipo
  A002 entidad sin clase de lugar
  A003 entidad sin evidencia
  A004 relación con entidad inexistente
  A005 predicado inválido
  A006 relación inferida sin derived_from
  A007 ruta sin actor
  A008 pasos de ruta desordenados
  A009 evidencia fuera del texto o con offsets inválidos
  A010 triplete duplicado
  A011 negación no marcada (revisión manual, no automática)
  A012 distance_of sin valor/unidad/tipo
  A013 between sin targets
  A014 confianza fuera de [0,1]
  A015 entidad asociativa con posición o referente
  A016 incoherencia entre origen/destino y pasos
  A017 ID duplicado
  A018 referencia colgante
  A019 el texto del span no coincide con el original
  A020 el head no aparece en el span (advertencia)
  A021 evidencia ausente
  A022 relación reflexiva sin predicate=equal
  A023 targets contiene al target o está duplicado
  A024 doc_id no coincide con el nombre del archivo (advertencia)
  A025 anotador sin identificar (advertencia)
  A026 estado de error incoherente con las advertencias
"""
from __future__ import annotations

import argparse
import json
import sys
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator, FormatChecker

BASE = Path(__file__).resolve().parent.parent
ESQUEMA = BASE / "esquema" / "spatial-annotation-0.2.json"

PREDICADOS = {
    "north_of", "south_of", "east_of", "west_of",
    "northeast_of", "northwest_of", "southeast_of", "southwest_of",
    "left_of", "right_of", "in_front_of", "behind", "above", "below",
    "disconnected", "externally_connected", "partially_overlapping", "equal",
    "tangential_proper_part", "non_tangential_proper_part",
    "near", "far_from", "distance_of",
    "parallel_to", "aligned_with", "facing", "opposite", "upstream_of", "downstream_of",
    "connected_to", "crosses", "contains", "adjacent_to", "between", "surrounds",
}


def normalizar(s: str) -> str:
    s = unicodedata.normalize("NFKD", s.lower())
    s = "".join(c for c in s if not unicodedata.combining(c))
    return " ".join(s.split())


class Hallazgo:
    def __init__(self, codigo: str, ruta: str, mensaje: str, nivel: str = "error") -> None:
        self.codigo = codigo
        self.ruta = ruta
        self.mensaje = mensaje
        self.nivel = nivel

    def to_dict(self) -> dict:
        return {
            "codigo": self.codigo,
            "ruta": self.ruta,
            "mensaje": self.mensaje,
            "nivel": self.nivel,
        }


def cargar_texto(doc_id: str, textos: Path | None) -> str | None:
    if textos is None:
        return None
    for extension in (".txt", ".md"):
        ruta = textos / f"{doc_id}{extension}"
        if ruta.exists():
            return ruta.read_text(encoding="utf-8")
    return None


def revisar_span(
    span: Any,
    ruta: str,
    texto: str | None,
    hallazgos: list[Hallazgo],
) -> None:
    if not isinstance(span, dict):
        hallazgos.append(Hallazgo("A009", ruta, "la evidencia no es un objeto"))
        return
    inicio = span.get("start")
    fin = span.get("end")
    if not isinstance(inicio, int) or not isinstance(fin, int) or inicio < 0 or fin <= inicio:
        hallazgos.append(Hallazgo("A009", ruta, f"offsets inválidos: start={inicio}, end={fin}"))
        return
    if texto is not None:
        if fin > len(texto):
            hallazgos.append(
                Hallazgo("A009", ruta, f"fin={fin} supera la longitud del texto ({len(texto)})")
            )
            return
        recorte = texto[inicio:fin]
        if span.get("text") is not None and span["text"] != recorte:
            hallazgos.append(
                Hallazgo(
                    "A019",
                    ruta,
                    f"text={span['text']!r} no coincide con el original {recorte!r}",
                )
            )


def validar_documento(
    doc: Any,
    texto: str | None,
    validador: Draft202012Validator,
) -> list[Hallazgo]:
    hallazgos: list[Hallazgo] = []

    if not isinstance(doc, dict):
        return [Hallazgo("A000", "$", "el documento no es un objeto JSON")]

    for error in sorted(validador.iter_errors(doc), key=lambda e: list(e.path)):
        ruta = "/".join(str(x) for x in error.path) or "$"
        hallazgos.append(Hallazgo("A000", ruta, error.message))

    entidades = doc.get("entities") if isinstance(doc.get("entities"), list) else []
    relaciones = doc.get("relations") if isinstance(doc.get("relations"), list) else []
    rutas = doc.get("routes") if isinstance(doc.get("routes"), list) else []
    eventos = doc.get("events") if isinstance(doc.get("events"), list) else []

    # 0. Coherencia del estado del documento
    estado = doc.get("status")
    metadatos = doc.get("metadata") if isinstance(doc.get("metadata"), dict) else {}
    avisos_meta = metadatos.get("warnings") if isinstance(metadatos.get("warnings"), list) else []
    tiene_error = any(str(aviso).startswith("error_llm") for aviso in avisos_meta)
    if estado == "error" and not tiene_error:
        hallazgos.append(
            Hallazgo(
                "A026",
                "status",
                "documento marcado como error sin advertencia error_llm que lo explique",
            )
        )
    if estado != "error" and tiene_error:
        hallazgos.append(
            Hallazgo(
                "A026",
                "status",
                "hay una advertencia error_llm pero el estado no es error",
                nivel="advertencia",
            )
        )

    # 1. IDs únicos
    for nombre, coleccion in (
        ("entities", entidades),
        ("relations", relaciones),
        ("routes", rutas),
        ("events", eventos),
    ):
        ids = [x.get("id") for x in coleccion if isinstance(x, dict) and x.get("id")]
        for identificador, cuenta in Counter(ids).items():
            if cuenta > 1:
                hallazgos.append(
                    Hallazgo("A017", nombre, f"ID duplicado: {identificador} ({cuenta} veces)")
                )

    ent_ids = {e.get("id") for e in entidades if isinstance(e, dict) and e.get("id")}
    rel_ids = {r.get("id") for r in relaciones if isinstance(r, dict) and r.get("id")}

    # 2. Referencias existentes
    for i, relacion in enumerate(relaciones):
        if not isinstance(relacion, dict):
            continue
        for campo in ("source", "target"):
            valor = relacion.get(campo)
            if valor and valor not in ent_ids:
                hallazgos.append(
                    Hallazgo("A004", f"relations[{i}].{campo}", f"entidad inexistente: {valor}")
                )
        for j, objetivo in enumerate(relacion.get("targets", []) or []):
            if objetivo not in ent_ids:
                hallazgos.append(
                    Hallazgo(
                        "A004",
                        f"relations[{i}].targets[{j}]",
                        f"entidad inexistente: {objetivo}",
                    )
                )
        for j, premisa in enumerate(relacion.get("derived_from", []) or []):
            if premisa not in rel_ids:
                hallazgos.append(
                    Hallazgo(
                        "A018",
                        f"relations[{i}].derived_from[{j}]",
                        f"relación inexistente: {premisa}",
                    )
                )

    for i, ruta in enumerate(rutas):
        if not isinstance(ruta, dict):
            continue
        for campo in ("actor_entity", "origin", "destination"):
            valor = ruta.get(campo)
            if valor is not None and valor not in ent_ids:
                hallazgos.append(
                    Hallazgo("A018", f"routes[{i}].{campo}", f"entidad inexistente: {valor}")
                )
        pasos = ruta.get("steps") if isinstance(ruta.get("steps"), list) else []
        for j, paso in enumerate(pasos):
            if not isinstance(paso, dict):
                continue
            for campo in ("landmark", "path"):
                valor = paso.get(campo)
                if valor is not None and valor not in ent_ids:
                    hallazgos.append(
                        Hallazgo(
                            "A018",
                            f"routes[{i}].steps[{j}].{campo}",
                            f"entidad inexistente: {valor}",
                        )
                    )

    for i, evento in enumerate(eventos):
        if not isinstance(evento, dict):
            continue
        for j, referencia in enumerate(evento.get("entity_refs", []) or []):
            if referencia not in ent_ids:
                hallazgos.append(
                    Hallazgo(
                        "A018",
                        f"events[{i}].entity_refs[{j}]",
                        f"entidad inexistente: {referencia}",
                    )
                )

    # 3. Evidencia
    for i, entidad in enumerate(entidades):
        if not isinstance(entidad, dict):
            continue
        spans = entidad.get("spans")
        if not spans:
            hallazgos.append(Hallazgo("A003", f"entities[{i}].spans", "entidad sin evidencia"))
        for j, span in enumerate(spans or []):
            revisar_span(span, f"entities[{i}].spans[{j}]", texto, hallazgos)
        if not entidad.get("type"):
            hallazgos.append(Hallazgo("A001", f"entities[{i}].type", "entidad sin tipo"))
        if not entidad.get("place_class"):
            hallazgos.append(
                Hallazgo("A002", f"entities[{i}].place_class", "entidad sin clase de lugar")
            )

    for i, relacion in enumerate(relaciones):
        if not isinstance(relacion, dict):
            continue
        evidencia = relacion.get("evidence")
        if not evidencia:
            hallazgos.append(Hallazgo("A021", f"relations[{i}].evidence", "relación sin evidencia"))
        for j, span in enumerate(evidencia or []):
            revisar_span(span, f"relations[{i}].evidence[{j}]", texto, hallazgos)

    for i, ruta in enumerate(rutas):
        if not isinstance(ruta, dict):
            continue
        pasos = ruta.get("steps") if isinstance(ruta.get("steps"), list) else []
        for j, paso in enumerate(pasos):
            if not isinstance(paso, dict):
                continue
            evidencia = paso.get("evidence")
            if not evidencia:
                hallazgos.append(
                    Hallazgo("A021", f"routes[{i}].steps[{j}].evidence", "paso sin evidencia")
                )
            for k, span in enumerate(evidencia or []):
                revisar_span(
                    span, f"routes[{i}].steps[{j}].evidence[{k}]", texto, hallazgos
                )

    for i, evento in enumerate(eventos):
        if not isinstance(evento, dict):
            continue
        for j, span in enumerate(evento.get("evidence", []) or []):
            revisar_span(span, f"events[{i}].evidence[{j}]", texto, hallazgos)

    # 4-6. Reglas de relaciones
    for i, relacion in enumerate(relaciones):
        if not isinstance(relacion, dict):
            continue
        predicado = relacion.get("predicate")
        if predicado not in PREDICADOS:
            hallazgos.append(
                Hallazgo("A005", f"relations[{i}].predicate", f"predicado inválido: {predicado}")
            )
        if relacion.get("explicit") is False and not relacion.get("derived_from"):
            hallazgos.append(
                Hallazgo(
                    "A006",
                    f"relations[{i}].derived_from",
                    "relación inferida sin premisas",
                )
            )
        if predicado == "distance_of":
            if (
                relacion.get("value") is None
                or not relacion.get("unit")
                or not relacion.get("distance_type")
            ):
                hallazgos.append(
                    Hallazgo(
                        "A012",
                        f"relations[{i}]",
                        "distance_of requiere value, unit y distance_type",
                    )
                )
        if predicado == "between" and not relacion.get("targets"):
            hallazgos.append(
                Hallazgo("A013", f"relations[{i}].targets", "between requiere al menos un target adicional")
            )
        if relacion.get("source") == relacion.get("target") and predicado != "equal":
            hallazgos.append(
                Hallazgo("A022", f"relations[{i}]", "relación reflexiva sin predicate=equal")
            )
        objetivos = relacion.get("targets") or []
        if relacion.get("target") in objetivos:
            hallazgos.append(
                Hallazgo("A023", f"relations[{i}].targets", "targets repite el target principal")
            )
        if len(objetivos) != len(set(objetivos)):
            hallazgos.append(
                Hallazgo("A023", f"relations[{i}].targets", "targets contiene duplicados")
            )

    # 7-9. Rutas y confianza
    for i, ruta in enumerate(rutas):
        if not isinstance(ruta, dict):
            continue
        if not ruta.get("actor"):
            hallazgos.append(Hallazgo("A007", f"routes[{i}].actor", "ruta sin actor"))
        pasos = ruta.get("steps") if isinstance(ruta.get("steps"), list) else []
        ordenes = [p.get("order") for p in pasos if isinstance(p, dict)]
        if ordenes != list(range(1, len(pasos) + 1)):
            hallazgos.append(
                Hallazgo("A008", f"routes[{i}].steps", f"orden inválido: {ordenes}")
            )
        origen = ruta.get("origin")
        destino = ruta.get("destination")
        notas = ruta.get("notes") or ""
        if origen and pasos and isinstance(pasos[0], dict) and pasos[0].get("landmark") != origen and not notas:
            hallazgos.append(
                Hallazgo("A016", f"routes[{i}].origin", "origin no aparece en el primer paso")
            )
        if destino and pasos and isinstance(pasos[-1], dict) and pasos[-1].get("landmark") != destino and not notas:
            hallazgos.append(
                Hallazgo("A016", f"routes[{i}].destination", "destination no aparece en el último paso")
            )

    for nombre, coleccion in (
        ("entities", entidades),
        ("relations", relaciones),
        ("routes", rutas),
    ):
        for i, elemento in enumerate(coleccion):
            if not isinstance(elemento, dict):
                continue
            confianza = elemento.get("confidence")
            if isinstance(confianza, (int, float)) and not 0 <= confianza <= 1:
                hallazgos.append(
                    Hallazgo("A014", f"{nombre}[{i}].confidence", f"fuera de [0,1]: {confianza}")
                )

    # 10. Entidades asociativas
    for i, entidad in enumerate(entidades):
        if not isinstance(entidad, dict):
            continue
        if entidad.get("mention_type") == "associative":
            if entidad.get("position") is not None or entidad.get("referent") is not None:
                hallazgos.append(
                    Hallazgo(
                        "A015",
                        f"entities[{i}]",
                        "entidad asociativa con posición o referente geográfico",
                    )
                )

    # 11. Tripletas duplicadas
    claves: Counter = Counter()
    for relacion in relaciones:
        if not isinstance(relacion, dict):
            continue
        objetivos = tuple(sorted([relacion.get("target")] + list(relacion.get("targets") or [])))
        claves[(relacion.get("source"), objetivos, relacion.get("predicate"))] += 1
    for clave, cuenta in claves.items():
        if cuenta > 1:
            hallazgos.append(
                Hallazgo("A010", "relations", f"tripleta duplicada {clave} ({cuenta} veces)")
            )

    # 12. Head dentro del span (advertencia)
    if texto is not None:
        for i, entidad in enumerate(entidades):
            if not isinstance(entidad, dict) or not entidad.get("head"):
                continue
            fragmentos = []
            for span in entidad.get("spans", []) or []:
                if isinstance(span, dict) and isinstance(span.get("start"), int) and isinstance(span.get("end"), int):
                    fragmentos.append(texto[span["start"]:span["end"]])
            if fragmentos and normalizar(entidad["head"]) not in normalizar(" ".join(fragmentos)):
                hallazgos.append(
                    Hallazgo(
                        "A020",
                        f"entities[{i}].head",
                        f"head {entidad['head']!r} no aparece en el span",
                        nivel="advertencia",
                    )
                )

    return hallazgos


def recolectar_archivos(ruta: Path, excluir: list[str] | None = None) -> list[Path]:
    import fnmatch

    patrones = excluir or []
    if ruta.is_file():
        candidatos = [ruta]
    else:
        candidatos = sorted(p for p in ruta.rglob("*.json") if p.is_file())
    return [
        p for p in candidatos
        if not any(fnmatch.fnmatch(p.name, patron) for patron in patrones)
    ]


def main() -> int:
    parser = argparse.ArgumentParser(description="Valida anotaciones espaciales v0.2")
    parser.add_argument("--anotaciones", required=True, type=Path, help="archivo o directorio JSON")
    parser.add_argument("--textos", type=Path, default=None, help="directorio de documentos originales")
    parser.add_argument("--esquema", type=Path, default=ESQUEMA, help="JSON Schema")
    parser.add_argument("--json", action="store_true", help="salida JSON")
    parser.add_argument("--salida", type=Path, default=None, help="archivo de reporte JSON")
    parser.add_argument("--excluir", action="append", default=[], metavar="PATRON",
                        help="patrón de nombre a excluir (se puede repetir)")
    parser.add_argument("--estricto", action="store_true", help="las advertencias cuentan como errores")
    args = parser.parse_args()

    if not args.anotaciones.exists():
        print(f"no existe: {args.anotaciones}", file=sys.stderr)
        return 2

    esquema = json.loads(args.esquema.read_text(encoding="utf-8"))
    Draft202012Validator.check_schema(esquema)
    validador = Draft202012Validator(esquema, format_checker=FormatChecker())

    archivos = recolectar_archivos(args.anotaciones, args.excluir)
    if not archivos:
        print(f"no se encontraron archivos .json en {args.anotaciones}", file=sys.stderr)
        return 2

    documentos = []
    total_errores = 0
    total_advertencias = 0

    for archivo in archivos:
        try:
            doc = json.loads(archivo.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            documentos.append(
                {
                    "archivo": str(archivo),
                    "doc_id": None,
                    "estado": "error",
                    "hallazgos": [
                        Hallazgo("A000", "$", f"JSON inválido: {exc}").to_dict()
                    ],
                }
            )
            total_errores += 1
            continue

        doc_id = doc.get("doc_id") if isinstance(doc, dict) else None
        texto = cargar_texto(doc_id, args.textos) if doc_id else None
        hallazgos = validar_documento(doc, texto, validador)

        if doc_id and archivo.stem != doc_id:
            hallazgos.append(
                Hallazgo(
                    "A024",
                    "doc_id",
                    f"doc_id={doc_id!r} no coincide con el archivo {archivo.stem!r}",
                    nivel="advertencia",
                )
            )
        if isinstance(doc, dict) and (doc.get("metadata") or {}).get("annotator") in (None, "", "ANON"):
            hallazgos.append(
                Hallazgo("A025", "metadata.annotator", "anotador sin identificar", nivel="advertencia")
            )

        errores = [h for h in hallazgos if h.nivel == "error"]
        advertencias = [h for h in hallazgos if h.nivel == "advertencia"]
        if args.estricto:
            errores += advertencias
        total_errores += len(errores)
        total_advertencias += len(advertencias)
        documentos.append(
            {
                "archivo": str(archivo),
                "doc_id": doc_id,
                "estado": "error" if errores else "ok",
                "errores": len(errores),
                "advertencias": len(advertencias),
                "hallazgos": [h.to_dict() for h in hallazgos],
            }
        )

    resumen = {
        "documentos": len(documentos),
        "ok": sum(1 for d in documentos if d["estado"] == "ok"),
        "con_errores": sum(1 for d in documentos if d["estado"] == "error"),
        "errores": total_errores,
        "advertencias": total_advertencias,
        "esquema": str(args.esquema),
        "textos": str(args.textos) if args.textos else None,
    }
    reporte = {"resumen": resumen, "documentos": documentos}

    if args.salida:
        args.salida.parent.mkdir(parents=True, exist_ok=True)
        args.salida.write_text(
            json.dumps(reporte, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )

    if args.json:
        print(json.dumps(reporte, ensure_ascii=False, indent=2))
    else:
        for documento in documentos:
            nombre = documento["doc_id"] or documento["archivo"]
            if documento["estado"] == "ok":
                extra = f" ({documento['advertencias']} advertencias)" if documento["advertencias"] else ""
                print(f"[OK] {nombre}{extra}")
            else:
                print(f"[ERROR] {nombre}: {documento['errores']} errores")
            for hallazgo in documento["hallazgos"]:
                if hallazgo["nivel"] == "advertencia" and not args.estricto:
                    prefijo = "  aviso"
                else:
                    prefijo = "  "
                print(f"{prefijo} {hallazgo['codigo']} {hallazgo['ruta']}: {hallazgo['mensaje']}")
        print()
        print(
            f"Resumen: {resumen['documentos']} documentos, "
            f"{resumen['ok']} OK, {resumen['con_errores']} con errores, "
            f"{resumen['errores']} errores, {resumen['advertencias']} advertencias"
        )

    return 1 if total_errores else 0


if __name__ == "__main__":
    raise SystemExit(main())
