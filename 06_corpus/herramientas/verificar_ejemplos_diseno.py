"""Verifica la coherencia de los ejemplos de los documentos de diseño.

Comprueba, sin modificar nada:
  1. Que el bloque JSON del Anexo A de la propuesta es JSON válido, valida
     contra `spatial-annotation-0.2.json` y que todos sus spans coinciden con
     el texto de la oración.
  2. Que el ejemplo de evidencia de la sección 7 del esquema apunta al
     fragmento declarado en el texto.
  3. Que la evidencia de una relación no cubre la oración completa, de acuerdo
     con la regla de evidencia mínima de la guía §8.1.

Uso:
  python verificar_ejemplos_diseno.py

El código de salida es 0 si todas las comprobaciones pasan y 1 si alguna falla.
"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

from jsonschema import Draft202012Validator, FormatChecker

BASE = Path(__file__).resolve().parents[2]
DISENO = BASE / "04_diseno"
ESQUEMA = BASE / "06_corpus" / "esquema" / "spatial-annotation-0.2.json"
PROPUESTA = DISENO / "Propuesta_Extraccion_Robusta.md"
ESQUEMA_MD = DISENO / "Esquema_Anotacion_v0.2.md"


def extraer_bloque_json(texto: str, marcador: str) -> dict:
    """Devuelve el primer bloque ```json que aparece después de `marcador`."""
    posicion = texto.find(marcador)
    if posicion < 0:
        raise ValueError(f"no se encontró el marcador: {marcador!r}")
    resto = texto[posicion:]
    coincidencia = re.search(r"```json\n(.*?)```", resto, re.S)
    if not coincidencia:
        raise ValueError(f"no hay bloque JSON después de: {marcador!r}")
    return json.loads(coincidencia.group(1))


def extraer_texto_anexo(propuesta: str) -> str:
    """Extrae la oración de ejemplo citada en el Anexo A."""
    seccion = propuesta.split("## Anexo A. Ejemplo de anotación", 1)[1]
    coincidencia = re.search(r'Texto:\s*\n\s*>\s*"(.*?)"', seccion, re.S)
    if not coincidencia:
        raise ValueError("no se encontró el texto del Anexo A")
    return " ".join(coincidencia.group(1).split())


def comprobar_span(span: dict, texto: str, etiqueta: str, errores: list[str]) -> None:
    inicio = span.get("start")
    fin = span.get("end")
    esperado = span.get("text")
    if not isinstance(inicio, int) or not isinstance(fin, int):
        errores.append(f"{etiqueta}: offsets no enteros ({inicio!r}, {fin!r})")
        return
    if not 0 <= inicio < fin <= len(texto):
        errores.append(f"{etiqueta}: rango fuera del texto ({inicio}–{fin})")
        return
    obtenido = texto[inicio:fin]
    if obtenido != esperado:
        errores.append(
            f"{etiqueta}: el texto no coincide; esperado {esperado!r}, obtenido {obtenido!r}"
        )


def verificar_documento(documento: dict, texto: str, validador: Draft202012Validator,
                        errores: list[str], comprobaciones: list[str]) -> None:
    antes = len(errores)
    for error in sorted(validador.iter_errors(documento), key=lambda e: list(e.path)):
        errores.append(f"esquema: {error.json_path}: {error.message}")
    if len(errores) == antes:
        comprobaciones.append("Anexo A: válido contra el esquema v0.2")

    for entidad in documento.get("entities", []):
        for span in entidad.get("spans", []):
            comprobar_span(span, texto, f"entidad {entidad.get('id')}", errores)
    for relacion in documento.get("relations", []):
        for evidencia in relacion.get("evidence", []):
            comprobar_span(evidencia, texto, f"relación {relacion.get('id')}", errores)
            if evidencia.get("text") == texto:
                errores.append(
                    f"relación {relacion.get('id')}: la evidencia cubre la oración completa"
                )
    for ruta in documento.get("routes", []):
        for paso in ruta.get("steps", []):
            for evidencia in paso.get("evidence", []):
                comprobar_span(
                    evidencia, texto,
                    f"paso {ruta.get('id')}/{paso.get('order')}", errores,
                )
    if len(errores) == antes:
        comprobaciones.append("Anexo A: offsets y textos de todos los spans coinciden")


def verificar_evidencia_esquema(esquema_md: str, errores: list[str],
                                comprobaciones: list[str]) -> None:
    seccion = esquema_md.split("## 7. Evidencia", 1)[1]
    oracion = re.search(r"«(.+?)»", seccion)
    if not oracion:
        errores.append("esquema §7: no se encontró la oración de ejemplo")
        return
    texto = oracion.group(1)
    bloque = re.search(r"```json\n(.*?)```", seccion, re.S)
    if not bloque:
        errores.append("esquema §7: no se encontró el bloque JSON")
        return
    evidencia = json.loads(bloque.group(1))
    comprobar_span(evidencia, texto, "esquema §7", errores)
    if not errores:
        comprobaciones.append("Esquema §7: la evidencia coincide con el fragmento declarado")


def main() -> int:
    errores: list[str] = []
    comprobaciones: list[str] = []

    propuesta = PROPUESTA.read_text(encoding="utf-8")
    esquema_md = ESQUEMA_MD.read_text(encoding="utf-8")
    esquema = json.loads(ESQUEMA.read_text(encoding="utf-8"))
    validador = Draft202012Validator(esquema, format_checker=FormatChecker())

    try:
        texto = extraer_texto_anexo(propuesta)
        documento = extraer_bloque_json(propuesta, "Anotación (resumida")
    except (ValueError, json.JSONDecodeError) as exc:
        errores.append(f"Anexo A: {exc}")
    else:
        verificar_documento(documento, texto, validador, errores, comprobaciones)

    try:
        verificar_evidencia_esquema(esquema_md, errores, comprobaciones)
    except (ValueError, json.JSONDecodeError) as exc:
        errores.append(f"esquema §7: {exc}")

    if errores:
        print("Verificación de los ejemplos de diseño", file=sys.stderr)
        for error in errores:
            print(f"  [FALLO] {error}", file=sys.stderr)
        return 1

    print("Verificación de los ejemplos de diseño")
    for comprobacion in comprobaciones:
        print(f"  [OK] {comprobacion}")
    print(f"\n{len(comprobaciones)} comprobaciones, 0 fallos")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
