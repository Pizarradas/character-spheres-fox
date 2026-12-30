"""Prepara docs/descargas/: el zorro, los medios y el código. Mismo contenido, mismo ZIP."""

import shutil
import zipfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
SALIDA = RAIZ / "docs" / "descargas"


def comprime(nombre, patrones, base):
    archivos = sorted({f for p in patrones for f in RAIZ.glob(p) if f.is_file() and "__pycache__" not in f.parts})
    with zipfile.ZipFile(SALIDA / nombre, "w") as z:
        for f in archivos:
            ficha = zipfile.ZipInfo(f"{base}/{f.relative_to(RAIZ).as_posix()}", (2026, 12, 30, 0, 0, 0))
            ficha.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(ficha, f.read_bytes())
    print(nombre, len(archivos), "archivos")


SALIDA.mkdir(exist_ok=True)
shutil.copyfile(RAIZ / "personaje" / "zorro.blend", SALIDA / "zorro.blend")
comprime("zorro-medios.zip", ["docs/medios/*", "docs/imagenes/comparativa/*"], "zorro-medios")
comprime(
    "zorro-codigo.zip",
    ["LICENSE", "README.md", "construir.py", "renderizar.py", "zorro/*.py", "pruebas/**/*", "docs/*.md"],
    "zorro-codigo",
)
