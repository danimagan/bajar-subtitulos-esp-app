"""Comprueba, con el mismo código que la app, que cada archivo de una carpeta tiene su firma (.minisig) buena.

    python -I packaging/comprobar_firmas.py dist
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app import actualizar, firma  # noqa: E402


def main(carpeta):
    archivos = [f for f in sorted(Path(carpeta).iterdir()) if f.suffix != firma.EXTENSION]
    if not archivos:
        sys.exit(f'No hay archivos en {carpeta}')
    for f in archivos:
        minisig = f.with_name(f.name + firma.EXTENSION).read_text(encoding='utf-8')
        firma.comprobar(actualizar._resumenes(f)[1], f.name, minisig)
        print(f'firma correcta: {f.name}')


if __name__ == '__main__':
    main(sys.argv[1])
