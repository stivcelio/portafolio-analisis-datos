"""
Carga el dataset de Lending Club en SQLite y deja listas las columnas
que el analisis necesita.

Decisiones de limpieza (documentadas porque afectan los resultados):
  - int_rate y revol_util vienen como texto "10.65%": se pasan a numero.
  - term viene como " 36 months": se pasa a entero de meses.
  - emp_length viene como "10+ years" / "< 1 year": se pasa a entero.
  - issue_d viene como "Dec-11": se pasa a fecha ISO (2011-12-01).

Uso:
    python scripts/01_cargar_datos.py
"""

import os
import sqlite3

import pandas as pd

RUTA_CSV = os.path.join("datos", "loan.csv")
RUTA_DB = os.path.join("datos", "lending_club.db")

MESES = {
    "Jan": "01", "Feb": "02", "Mar": "03", "Apr": "04",
    "May": "05", "Jun": "06", "Jul": "07", "Aug": "08",
    "Sep": "09", "Oct": "10", "Nov": "11", "Dec": "12",
}

# Solo las columnas que usa el analisis. El CSV trae 111 y la mayoria
# estan vacias o son posteriores al desembolso (fuga de informacion).
COLUMNAS = [
    "id", "loan_amnt", "funded_amnt", "term", "int_rate", "installment",
    "grade", "sub_grade", "emp_length", "home_ownership", "annual_inc",
    "verification_status", "issue_d", "loan_status", "purpose",
    "addr_state", "dti", "delinq_2yrs", "inq_last_6mths", "open_acc",
    "pub_rec", "revol_bal", "revol_util", "total_acc",
    "total_pymnt", "total_rec_prncp", "recoveries",
]


def porcentaje_a_numero(serie):
    """'10.65%' -> 10.65"""
    return pd.to_numeric(
        serie.astype("string").str.rstrip("%").str.strip(), errors="coerce"
    )


def term_a_meses(serie):
    """' 36 months' -> 36"""
    return pd.to_numeric(
        serie.astype("string").str.extract(r"(\d+)", expand=False), errors="coerce"
    ).astype("Int64")


def emp_length_a_anios(serie):
    """'10+ years' -> 10, '< 1 year' -> 0, 'n/a' -> nulo"""
    texto = serie.astype("string").fillna("")
    anios = pd.to_numeric(texto.str.extract(r"(\d+)", expand=False), errors="coerce")
    anios = anios.mask(texto.str.contains("<", na=False), 0)
    return anios.astype("Int64")


def issue_d_a_fecha(serie):
    """'Dec-11' -> '2011-12-01'"""
    texto = serie.astype("string")
    mes = texto.str[:3].map(MESES)
    anio = texto.str[-2:]
    return ("20" + anio + "-" + mes + "-01").where(mes.notna())


def main():
    if not os.path.exists(RUTA_CSV):
        raise SystemExit(
            f"No encuentro {RUTA_CSV}. Ejecuta antes: python datos/descargar_datos.py"
        )

    print("Leyendo CSV...")
    df = pd.read_csv(RUTA_CSV, low_memory=False, usecols=lambda c: c in COLUMNAS)
    print(f"  {len(df):,} filas, {len(df.columns)} columnas")

    print("Limpiando columnas...")
    df["int_rate"] = porcentaje_a_numero(df["int_rate"])
    df["revol_util"] = porcentaje_a_numero(df["revol_util"])
    df["term_meses"] = term_a_meses(df["term"])
    df["emp_length_anios"] = emp_length_a_anios(df["emp_length"])
    df["issue_date"] = issue_d_a_fecha(df["issue_d"])
    df["issue_year"] = df["issue_date"].str[:4].astype("Int64")

    df = df.drop(columns=["term", "emp_length", "issue_d"])

    print(f"Escribiendo {RUTA_DB}...")
    if os.path.exists(RUTA_DB):
        os.remove(RUTA_DB)

    with sqlite3.connect(RUTA_DB) as con:
        df.to_sql("prestamos", con, index=False)
        con.execute("CREATE INDEX idx_grade ON prestamos(grade)")
        con.execute("CREATE INDEX idx_status ON prestamos(loan_status)")
        con.execute("CREATE INDEX idx_purpose ON prestamos(purpose)")

        # El esquema de analisis se define en SQL, no en Python, para que
        # las reglas de negocio queden visibles y versionadas.
        with open(os.path.join("sql", "01_esquema.sql"), encoding="utf-8") as f:
            con.executescript(f.read())

        total = con.execute("SELECT COUNT(*) FROM prestamos").fetchone()[0]
        cerrados = con.execute("SELECT COUNT(*) FROM prestamos_cerrados").fetchone()[0]

    print(f"Listo. {total:,} prestamos cargados, {cerrados:,} con resultado conocido.")


if __name__ == "__main__":
    main()
