"""
Descarga el CSV de Lending Club (34 MB).

El archivo no se versiona en el repositorio: pesa demasiado y no tiene
sentido guardar datos publicos en Git. Este script lo deja en datos/loan.csv.

Uso:
    python datos/descargar_datos.py
"""

import os
import sys
import urllib.request

URL = (
    "https://raw.githubusercontent.com/"
    "akshayr89/Lending-Club---Exploratory-Data-Analysis/master/loan.csv"
)

DESTINO = os.path.join(os.path.dirname(__file__), "loan.csv")


_ultimo = [-1]


def progreso(bloques, tam_bloque, total):
    """Imprime el avance solo cada 10 %, para no llenar la consola."""
    if total <= 0:
        return
    pct = min(100, bloques * tam_bloque * 100 // total)
    if pct >= _ultimo[0] + 10:
        _ultimo[0] = pct - (pct % 10)
        sys.stdout.write(f" {_ultimo[0]}%")
        sys.stdout.flush()


def main():
    if os.path.exists(DESTINO):
        mb = os.path.getsize(DESTINO) / 1024 / 1024
        print(f"Ya existe {DESTINO} ({mb:.1f} MB). Borralo si quieres rebajarlo.")
        return

    print(f"Descargando desde {URL}")
    urllib.request.urlretrieve(URL, DESTINO, reporthook=progreso)
    mb = os.path.getsize(DESTINO) / 1024 / 1024
    print(f"\nListo: {DESTINO} ({mb:.1f} MB)")


if __name__ == "__main__":
    main()
