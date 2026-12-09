# -*- coding: utf-8 -*-
"""Genera las figuras del informe de avance."""

from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch

BASE = Path(__file__).resolve().parent
BASE.mkdir(parents=True, exist_ok=True)

AZUL = "#4471C4"
AZUL_CLARO = "#DCE6F7"
GRIS = "#F2F2F2"
GRIS_BORDE = "#7F7F7F"
VERDE = "#E2EFDA"
NARANJA = "#FCE4D6"
AMARILLO = "#FFF2CC"


def caja(ax, x, y, w, h, texto, color=AZUL_CLARO, borde=AZUL, fontsize=9, bold=False):
    p = FancyBboxPatch(
        (x - w / 2, y - h / 2), w, h,
        boxstyle="round,pad=0.02,rounding_size=0.08",
        linewidth=1.2, edgecolor=borde, facecolor=color, zorder=2,
    )
    ax.add_patch(p)
    ax.text(
        x, y, texto, ha="center", va="center", fontsize=fontsize,
        fontweight="bold" if bold else "normal", color="#1F1F1F", zorder=3,
    )


def flecha(ax, x1, y1, x2, y2, color=AZUL, estilo="-|>", lw=1.3, dashed=False):
    a = FancyArrowPatch(
        (x1, y1), (x2, y2), arrowstyle=estilo, mutation_scale=12,
        linewidth=lw, color=color, zorder=1,
        linestyle="--" if dashed else "-",
    )
    ax.add_patch(a)


def figura_arquitectura():
    fig, ax = plt.subplots(figsize=(11.5, 8.2))
    ax.set_xlim(0, 12)
    ax.set_ylim(0, 9)
    ax.axis("off")

    caja(ax, 6, 8.35, 3.2, 0.55, "Texto de entrada", color=GRIS, borde=GRIS_BORDE, bold=True)
    caja(ax, 6, 7.45, 4.0, 0.55, "1. Preprocesamiento determinista")
    caja(ax, 6, 6.55, 4.0, 0.55, "2. Extracción LLM\n(salida JSON restringida)")
    caja(ax, 6, 5.65, 4.0, 0.55, "3. Validación de esquema")
    caja(ax, 6, 4.75, 4.0, 0.55, "4. Validación de reglas\n(evidencia, ciclos, distancias)")
    caja(ax, 6, 3.85, 4.0, 0.55, "5. Anotación congelada + evidencia")
    caja(ax, 6, 2.95, 4.0, 0.55, "6. Portero de admisión geográfica", color=AMARILLO, borde="#BF9000")

    caja(ax, 3.0, 2.0, 4.4, 0.55, "7a. Lugares reales:\ngeocodificación", color=VERDE, borde="#548235")
    caja(ax, 9.0, 2.0, 4.4, 0.55, "7b. Espacios ficticios:\nsolver de restricciones", color=NARANJA, borde="#C55A11")
    caja(ax, 6, 1.05, 4.0, 0.55, "8. GeoJSON + mapa", color=GRIS, borde=GRIS_BORDE, bold=True)

    for y1, y2 in [(8.05, 7.73), (7.18, 6.83), (6.28, 5.93), (5.38, 5.03), (4.48, 4.13), (3.58, 3.23)]:
        flecha(ax, 6, y1, 6, y2)

    flecha(ax, 6, 2.68, 4.4, 2.28)
    flecha(ax, 6, 2.68, 7.6, 2.28)
    flecha(ax, 3.0, 1.73, 5.0, 1.33)
    flecha(ax, 9.0, 1.73, 7.0, 1.33)

    # Bucle B5
    ax.plot([8.05, 8.9, 8.9], [6.55, 6.55, 4.75], color="#C00000", linewidth=1.2, linestyle="--", zorder=1)
    flecha(ax, 8.9, 4.75, 8.05, 4.75, color="#C00000", dashed=True)
    ax.text(9.0, 5.65, "B5: crítica\ny reparación", fontsize=8.5, color="#C00000",
            ha="left", va="center", style="italic")

    # Etiquetas laterales
    ax.text(0.25, 7.45, "Núcleo\nde extracción", fontsize=9, color=AZUL, fontweight="bold",
            ha="left", va="center", rotation=90)
    ax.text(0.25, 2.0, "Fase\nsecundaria", fontsize=9, color="#548235", fontweight="bold",
            ha="left", va="center", rotation=90)

    ax.set_title("Arquitectura general del sistema", fontsize=13, fontweight="bold", pad=10)
    fig.tight_layout()
    fig.savefig(BASE / "figura_6_1_arquitectura.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def figura_actor_critico():
    fig, ax = plt.subplots(figsize=(10.5, 8.4))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 9.4)
    ax.axis("off")

    caja(ax, 4.2, 8.85, 2.6, 0.5, "Texto", color=GRIS, borde=GRIS_BORDE, bold=True)
    caja(ax, 4.2, 8.0, 3.0, 0.5, "preprocess")
    caja(ax, 4.2, 7.15, 3.6, 0.55, "extract / repair\n(Actor LLM)", color=AZUL_CLARO)
    caja(ax, 4.2, 6.25, 3.0, 0.5, "validate_schema")
    caja(ax, 4.2, 5.35, 3.0, 0.5, "validate_rules")

    caja(ax, 8.7, 6.25, 2.2, 0.5, "repair_schema", color=AMARILLO, borde="#BF9000", fontsize=8.5)
    caja(ax, 8.7, 5.35, 2.2, 0.5, "critique\n(reglas + LLM)", color=NARANJA, borde="#C55A11", fontsize=8.5)
    caja(ax, 8.7, 4.45, 2.2, 0.5, "repair\n(Actor LLM)", color=NARANJA, borde="#C55A11", fontsize=8.5)
    caja(ax, 4.2, 4.45, 3.0, 0.5, "finalize", color=VERDE, borde="#548235")

    for y1, y2 in [(8.58, 8.27), (7.73, 7.44), (6.88, 6.52), (5.98, 5.62)]:
        flecha(ax, 4.2, y1, 4.2, y2)

    # Rama de esquema inválido: repair_schema vuelve a validate_schema
    flecha(ax, 5.72, 6.25, 7.58, 6.25, color="#BF9000")
    ax.text(6.65, 6.42, "inválido", fontsize=8, color="#7F6000", ha="center")
    ax.plot([8.7, 8.7], [6.5, 6.85], color="#BF9000", linewidth=1.2)
    ax.plot([8.7, 5.65], [6.85, 6.85], color="#BF9000", linewidth=1.2)
    flecha(ax, 5.65, 6.85, 5.65, 6.52, color="#BF9000")
    ax.text(7.2, 6.98, "reintenta", fontsize=8, color="#7F6000", ha="center")

    # Rama de reglas con issues: critique -> repair -> Actor
    flecha(ax, 5.72, 5.35, 7.58, 5.35, color="#C55A11")
    ax.text(6.65, 5.52, "issues", fontsize=8, color="#843C0C", ha="center")
    flecha(ax, 8.7, 5.08, 8.7, 4.73, color="#C55A11")
    ax.plot([8.7, 8.7], [4.42, 3.5], color="#C55A11", linewidth=1.2)
    ax.plot([8.7, 1.6], [3.5, 3.5], color="#C55A11", linewidth=1.2)
    ax.plot([1.6, 1.6], [3.5, 7.15], color="#C55A11", linewidth=1.2)
    flecha(ax, 1.6, 7.15, 2.38, 7.15, color="#C55A11")
    ax.text(5.2, 3.3, "máx. 3 iteraciones", fontsize=8, color="#843C0C", ha="center")

    # Salida sin issues
    flecha(ax, 4.2, 5.08, 4.2, 4.73)
    ax.text(3.95, 4.9, "sin issues", fontsize=8, color="#375623", ha="right")

    # Caja de regla de parada
    ax.text(4.2, 3.35, "Regla de parada: sin issues · max_iterations · reparación sin cambios",
            fontsize=8.5, color="#404040", ha="center", style="italic")

    ax.set_title("Bucle Actor–Crítico del extractor (B5)", fontsize=13, fontweight="bold", pad=10)
    fig.tight_layout()
    fig.savefig(BASE / "figura_6_2_actor_critico.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def figura_cobertura():
    sistemas = ["B0\nreglas", "B1\nzero-shot", "B4\npipeline"]
    datos = {
        "Entidades": [61, 424, 433],
        "Relaciones": [0, 62, 47],
        "Rutas": [44, 56, 58],
    }
    colores = ["#A6A6A6", AZUL, "#548235"]

    fig, axes = plt.subplots(1, 3, figsize=(11.5, 3.9))
    for ax, (titulo, valores) in zip(axes, datos.items()):
        barras = ax.bar(sistemas, valores, color=colores, edgecolor="#404040", linewidth=0.6)
        ax.set_title(titulo, fontsize=11, fontweight="bold")
        ax.set_ylim(0, max(valores) * 1.22 + 1)
        ax.grid(axis="y", linestyle=":", alpha=0.5)
        ax.set_axisbelow(True)
        for barra, valor in zip(barras, valores):
            ax.text(barra.get_x() + barra.get_width() / 2, barra.get_height() + max(valores) * 0.03,
                    str(valor), ha="center", va="bottom", fontsize=9)
        ax.tick_params(axis="x", labelsize=8.5)
        ax.tick_params(axis="y", labelsize=8.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)

    fig.suptitle("Elementos extraídos sobre las 305 ventanas de El Principito",
                 fontsize=12, fontweight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.93])
    fig.savefig(BASE / "figura_7_1_cobertura_principito.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def figura_portero():
    decisiones = ["marco", "lugar", "no_lugar", "generico", "dudoso"]
    valores = [149, 128, 88, 37, 31]
    colores = ["#8FAADC", "#548235", "#C00000", "#BF9000", "#7F7F7F"]

    fig, ax = plt.subplots(figsize=(8.6, 4.3))
    barras = ax.barh(decisiones, valores, color=colores, edgecolor="#404040", linewidth=0.6)
    ax.invert_yaxis()
    ax.set_xlabel("Entidades", fontsize=10)
    ax.set_xlim(0, max(valores) * 1.22)
    ax.grid(axis="x", linestyle=":", alpha=0.5)
    ax.set_axisbelow(True)
    for barra, valor in zip(barras, valores):
        ax.text(barra.get_width() + 2, barra.get_y() + barra.get_height() / 2,
                f"{valor} ({valor/433*100:.1f} %)", va="center", fontsize=9)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.set_title("Decisiones del portero sobre 433 entidades de B4", fontsize=12, fontweight="bold")
    fig.tight_layout()
    fig.savefig(BASE / "figura_7_2_portero.png", dpi=220, bbox_inches="tight", facecolor="white")
    plt.close(fig)


if __name__ == "__main__":
    figura_arquitectura()
    figura_actor_critico()
    figura_cobertura()
    figura_portero()
    print("Figuras generadas en", BASE)
