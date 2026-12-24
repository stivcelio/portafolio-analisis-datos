"""
Genera los graficos del analisis a partir de la base SQLite.

Uso:
    python scripts/02_graficos.py
"""

import os
import sqlite3

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

RUTA_DB = os.path.join("datos", "lending_club.db")
SALIDA = "resultados"

# Paleta
SUPERFICIE = "#ffffff"
TEXTO = "#191919"
TEXTO_2 = "#666666"
SERIE_1 = "#257de0"   # azul
SERIE_2 = "#f47230"   # naranja
GRID = "#e3e3e3"

plt.rcParams.update({
    "figure.facecolor": SUPERFICIE,
    "axes.facecolor": SUPERFICIE,
    "axes.edgecolor": GRID,
    "axes.labelcolor": TEXTO_2,
    "text.color": TEXTO,
    "xtick.color": TEXTO_2,
    "ytick.color": TEXTO_2,
    "font.size": 10,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
})


def estilo(ax):
    """Ejes recesivos: sin marco, solo guia horizontal tenue."""
    for lado in ("top", "right", "left"):
        ax.spines[lado].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.yaxis.grid(True, color=GRID, linewidth=0.8)
    ax.xaxis.grid(False)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)


def grafico_morosidad_por_grado(con):
    df = pd.read_sql("""
        SELECT grade,
               ROUND(100.0*SUM(es_moroso)/COUNT(*), 2) AS morosidad,
               COUNT(*) AS n
        FROM prestamos_cerrados GROUP BY grade ORDER BY grade
    """, con)

    fig, ax = plt.subplots(figsize=(8, 4.5))
    barras = ax.bar(df.grade, df.morosidad, color=SERIE_1, width=0.62)
    for barra, valor in zip(barras, df.morosidad):
        ax.text(barra.get_x() + barra.get_width() / 2, valor + 0.7,
                f"{valor:.1f}%", ha="center", color=TEXTO, fontsize=9.5)

    ax.set_title("La morosidad sube de forma ordenada con el grado de riesgo")
    ax.set_xlabel("Grado asignado por Lending Club")
    ax.set_ylabel("Morosidad (%)")
    ax.set_ylim(0, max(df.morosidad) * 1.2)
    estilo(ax)
    fig.text(0.5, -0.02,
             "38.577 prestamos cerrados (2007-2011). Excluye prestamos vigentes.",
             ha="center", color=TEXTO_2, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(f"{SALIDA}/01_morosidad_por_grado.png", dpi=150,
                bbox_inches="tight", facecolor=SUPERFICIE)
    plt.close(fig)


def grafico_small_business(con):
    """El grafico principal: el proposito aporta riesgo que el grado no cobra."""
    df = pd.read_sql("""
        SELECT grade,
          ROUND(100.0*SUM(CASE WHEN purpose='small_business' THEN es_moroso ELSE 0 END)
                / NULLIF(SUM(CASE WHEN purpose='small_business' THEN 1 ELSE 0 END),0),1)
                AS sb,
          ROUND(100.0*SUM(CASE WHEN purpose<>'small_business' THEN es_moroso ELSE 0 END)
                / NULLIF(SUM(CASE WHEN purpose<>'small_business' THEN 1 ELSE 0 END),0),1)
                AS resto
        FROM prestamos_cerrados GROUP BY grade ORDER BY grade
    """, con)

    x = range(len(df))
    ancho = 0.36
    fig, ax = plt.subplots(figsize=(9, 4.8))

    b1 = ax.bar([i - ancho / 2 - 0.01 for i in x], df.sb, ancho,
                label="Negocio propio (small_business)", color=SERIE_2)
    b2 = ax.bar([i + ancho / 2 + 0.01 for i in x], df.resto, ancho,
                label="Resto de propositos", color=SERIE_1)

    for grupo in (b1, b2):
        for barra in grupo:
            altura = barra.get_height()
            ax.text(barra.get_x() + barra.get_width() / 2, altura + 0.8,
                    f"{altura:.0f}%", ha="center", color=TEXTO, fontsize=8.5)

    ax.set_xticks(list(x))
    ax.set_xticklabels(df.grade)
    ax.set_title("Dentro de cada grado, el negocio propio incumple cerca del doble")
    ax.set_xlabel("Grado asignado por Lending Club")
    ax.set_ylabel("Morosidad (%)")
    ax.set_ylim(0, max(df.sb) * 1.22)
    ax.legend(frameon=False, loc="upper left", fontsize=9.5, labelcolor=TEXTO_2)
    estilo(ax)
    fig.text(0.5, -0.02,
             "La tasa de interes cobrada a ambos grupos es practicamente la misma "
             "dentro de cada grado.",
             ha="center", color=TEXTO_2, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(f"{SALIDA}/02_small_business_vs_resto.png", dpi=150,
                bbox_inches="tight", facecolor=SUPERFICIE)
    plt.close(fig)


def grafico_por_proposito(con):
    df = pd.read_sql("""
        SELECT purpose,
               ROUND(100.0*SUM(es_moroso)/COUNT(*),2) AS morosidad,
               COUNT(*) AS n
        FROM prestamos_cerrados GROUP BY purpose HAVING COUNT(*) >= 300
        ORDER BY morosidad
    """, con)

    etiquetas = {
        "small_business": "Negocio propio", "educational": "Educacion",
        "other": "Otros", "house": "Vivienda", "moving": "Mudanza",
        "medical": "Salud", "debt_consolidation": "Consolidar deudas",
        "vacation": "Vacaciones", "home_improvement": "Mejoras del hogar",
        "credit_card": "Tarjeta de credito", "car": "Auto",
        "wedding": "Boda", "major_purchase": "Compra grande",
    }
    nombres = [f"{etiquetas.get(p, p)}  (n={n:,})"
               for p, n in zip(df.purpose, df.n)]

    colores = [SERIE_2 if p == "small_business" else SERIE_1 for p in df.purpose]

    fig, ax = plt.subplots(figsize=(8.5, 5.5))
    ax.barh(nombres, df.morosidad, color=colores, height=0.62)
    for i, valor in enumerate(df.morosidad):
        ax.text(valor + 0.4, i, f"{valor:.1f}%", va="center",
                color=TEXTO, fontsize=9)

    ax.set_title("Morosidad por destino del prestamo")
    ax.set_xlabel("Morosidad (%)")
    ax.set_xlim(0, max(df.morosidad) * 1.15)
    for lado in ("top", "right", "left"):
        ax.spines[lado].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.xaxis.grid(True, color=GRID, linewidth=0.8)
    ax.yaxis.grid(False)
    ax.set_axisbelow(True)
    ax.tick_params(length=0)
    fig.text(0.5, -0.02,
             "Solo destinos con 300 prestamos o mas.",
             ha="center", color=TEXTO_2, fontsize=8.5)
    fig.tight_layout()
    fig.savefig(f"{SALIDA}/03_morosidad_por_proposito.png", dpi=150,
                bbox_inches="tight", facecolor=SUPERFICIE)
    plt.close(fig)


def exportar_tablas(con):
    """Las tablas tambien se guardan en CSV: son el 'table view' del analisis."""
    consultas = {
        "morosidad_por_grado": """
            SELECT grade AS grado, COUNT(*) AS prestamos,
                   ROUND(AVG(int_rate),2) AS tasa_media_pct,
                   ROUND(100.0*SUM(es_moroso)/COUNT(*),2) AS morosidad_pct,
                   ROUND(SUM(perdida_usd),0) AS perdida_usd
            FROM prestamos_cerrados GROUP BY grade ORDER BY grade""",
        "morosidad_por_proposito": """
            SELECT purpose AS proposito, COUNT(*) AS prestamos,
                   ROUND(AVG(int_rate),2) AS tasa_media_pct,
                   ROUND(100.0*SUM(es_moroso)/COUNT(*),2) AS morosidad_pct
            FROM prestamos_cerrados GROUP BY purpose HAVING COUNT(*)>=300
            ORDER BY morosidad_pct DESC""",
        "small_business_por_grado": """
            SELECT grade AS grado,
              SUM(CASE WHEN purpose='small_business' THEN 1 ELSE 0 END) AS n_negocio,
              ROUND(100.0*SUM(CASE WHEN purpose='small_business' THEN es_moroso ELSE 0 END)
                    / NULLIF(SUM(CASE WHEN purpose='small_business' THEN 1 ELSE 0 END),0),1)
                    AS morosidad_negocio_pct,
              ROUND(100.0*SUM(CASE WHEN purpose<>'small_business' THEN es_moroso ELSE 0 END)
                    / NULLIF(SUM(CASE WHEN purpose<>'small_business' THEN 1 ELSE 0 END),0),1)
                    AS morosidad_resto_pct,
              ROUND(AVG(CASE WHEN purpose='small_business' THEN int_rate END),2)
                    AS tasa_negocio_pct,
              ROUND(AVG(CASE WHEN purpose<>'small_business' THEN int_rate END),2)
                    AS tasa_resto_pct
            FROM prestamos_cerrados GROUP BY grade ORDER BY grade""",
        "morosidad_por_plazo": """
            SELECT term_meses AS plazo_meses, COUNT(*) AS prestamos,
                   ROUND(AVG(int_rate),2) AS tasa_media_pct,
                   ROUND(100.0*SUM(es_moroso)/COUNT(*),2) AS morosidad_pct
            FROM prestamos_cerrados GROUP BY term_meses ORDER BY term_meses""",
        "morosidad_por_ingreso": """
            SELECT tramo_ingreso, COUNT(*) AS prestamos,
                   ROUND(AVG(dti),2) AS dti_medio,
                   ROUND(100.0*SUM(es_moroso)/COUNT(*),2) AS morosidad_pct
            FROM prestamos_cerrados GROUP BY tramo_ingreso ORDER BY tramo_ingreso""",
    }
    for nombre, sql in consultas.items():
        pd.read_sql(sql, con).to_csv(f"{SALIDA}/{nombre}.csv", index=False)
        print(f"  {SALIDA}/{nombre}.csv")


def main():
    os.makedirs(SALIDA, exist_ok=True)
    with sqlite3.connect(RUTA_DB) as con:
        print("Graficos:")
        grafico_morosidad_por_grado(con)
        print(f"  {SALIDA}/01_morosidad_por_grado.png")
        grafico_small_business(con)
        print(f"  {SALIDA}/02_small_business_vs_resto.png")
        grafico_por_proposito(con)
        print(f"  {SALIDA}/03_morosidad_por_proposito.png")
        print("Tablas:")
        exportar_tablas(con)


if __name__ == "__main__":
    main()
