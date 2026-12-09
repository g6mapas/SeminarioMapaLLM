"""Intervalos bootstrap y comparación pareada de sistemas.

El remuestreo se hace por documento, no por elemento: los documentos son la
unidad independiente del corpus. Para cada réplica se recalculan todas las
métricas desde los conteos por documento, de modo que la micro-agregación se
mantiene coherente.
"""
from __future__ import annotations

import math
import random
from collections import defaultdict
from typing import Any

from .metricas import agregar, resumen


def _percentil(valores: list[float], p: float) -> float | None:
    if not valores:
        return None
    ordenados = sorted(valores)
    if len(ordenados) == 1:
        return ordenados[0]
    posicion = (len(ordenados) - 1) * p / 100.0
    bajo = int(math.floor(posicion))
    alto = int(math.ceil(posicion))
    if bajo == alto:
        return ordenados[bajo]
    return ordenados[bajo] + (ordenados[alto] - ordenados[bajo]) * (posicion - bajo)


def intervalos(
    por_documento: dict[str, dict],
    *,
    iteraciones: int = 1000,
    semilla: int = 13,
    nivel: float = 0.95,
) -> dict[str, dict[str, float | int | None]]:
    """Intervalos de confianza bootstrap por documento para cada métrica."""
    claves = sorted(por_documento)
    if not claves:
        return {}
    rng = random.Random(semilla)
    valores: dict[str, list[float]] = defaultdict(list)
    for _ in range(iteraciones):
        muestra = [rng.choice(claves) for _ in claves]
        sub = {f"{i}::{clave}": por_documento[clave] for i, clave in enumerate(muestra)}
        for nombre, valor in resumen(agregar(sub)).items():
            if valor is not None and math.isfinite(valor):
                valores[nombre].append(valor)
    alfa = (1.0 - nivel) / 2.0 * 100.0
    resultado: dict[str, dict[str, float | int | None]] = {}
    for nombre, lista in valores.items():
        if not lista:
            continue
        resultado[nombre] = {
            "media": sum(lista) / len(lista),
            "ic_bajo": _percentil(lista, alfa),
            "ic_alto": _percentil(lista, 100.0 - alfa),
            "n": len(lista),
        }
    return resultado


def comparar(
    por_documento_a: dict[str, dict],
    por_documento_b: dict[str, dict],
    *,
    iteraciones: int = 1000,
    semilla: int = 13,
    nivel: float = 0.95,
) -> dict[str, dict[str, float | int | None]]:
    """Comparación pareada A - B por bootstrap sobre documentos comunes.

    Un delta positivo favorece a A. El valor p es bilateral y se calcula como
    el doble de la proporción de réplicas en las que el delta no cruza cero.
    """
    comunes = sorted(set(por_documento_a) & set(por_documento_b))
    if len(comunes) < 2:
        raise ValueError("se necesitan al menos dos documentos comunes para comparar")
    observado_a = resumen(agregar({k: por_documento_a[k] for k in comunes}))
    observado_b = resumen(agregar({k: por_documento_b[k] for k in comunes}))

    rng = random.Random(semilla)
    deltas: dict[str, list[float]] = defaultdict(list)
    for _ in range(iteraciones):
        muestra = [rng.choice(comunes) for _ in comunes]
        sub_a = {f"{i}::{k}": por_documento_a[k] for i, k in enumerate(muestra)}
        sub_b = {f"{i}::{k}": por_documento_b[k] for i, k in enumerate(muestra)}
        valores_a = resumen(agregar(sub_a))
        valores_b = resumen(agregar(sub_b))
        for nombre in set(valores_a) & set(valores_b):
            va, vb = valores_a[nombre], valores_b[nombre]
            if va is None or vb is None:
                continue
            if math.isfinite(va) and math.isfinite(vb):
                deltas[nombre].append(va - vb)

    alfa = (1.0 - nivel) / 2.0 * 100.0
    resultado: dict[str, dict[str, float | int | None]] = {}
    for nombre, lista in deltas.items():
        if not lista:
            continue
        delta_observado = None
        if observado_a.get(nombre) is not None and observado_b.get(nombre) is not None:
            delta_observado = observado_a[nombre] - observado_b[nombre]
        proporcion_no_positivos = sum(1 for d in lista if d <= 0) / len(lista)
        proporcion_no_negativos = sum(1 for d in lista if d >= 0) / len(lista)
        p_valor = min(1.0, 2.0 * min(proporcion_no_positivos, proporcion_no_negativos))
        resultado[nombre] = {
            "delta": delta_observado,
            "media": sum(lista) / len(lista),
            "ic_bajo": _percentil(lista, alfa),
            "ic_alto": _percentil(lista, 100.0 - alfa),
            "p_valor": p_valor,
            "n": len(lista),
        }
    return resultado
