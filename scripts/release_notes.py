"""Genera release-notes.md: sección del CHANGELOG + cómo instalar + hashes SHA-256.

Uso (desde la raíz del repo, después de crear dist/SHA256SUMS.txt):
    python scripts/release_notes.py 0.7.0
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

REPO = "Terminator2424/nimbo-pc"
ROOT = Path(__file__).resolve().parent.parent


def changelog_section(version: str, text: str) -> str:
    m = re.search(rf"^## {re.escape(version)}\s*\n(.*?)(?=^## |\Z)", text, re.S | re.M)
    return m.group(1).strip() if m else "Consulta el CHANGELOG del repositorio."


def main(argv: list[str]) -> int:
    if len(argv) != 2 or not re.fullmatch(r"\d+\.\d+\.\d+", argv[1]):
        print("Uso: python scripts/release_notes.py X.Y.Z", file=sys.stderr)
        return 2
    version = argv[1]
    sums = (ROOT / "dist" / "SHA256SUMS.txt").read_text(encoding="ascii")
    notes = changelog_section(version, (ROOT / "CHANGELOG.md").read_text(encoding="utf-8"))
    text = f"""## Nimbo {version}

{notes}

## Instalar (Windows 10/11, 64 bits)

1. Descarga **`Nimbo-Setup-{version}.exe`** (abajo, en *Assets*) y ábrelo. No pide administrador.
2. Si Windows muestra *«SmartScreen protegió tu PC»*: **Más información → Ejecutar de todos modos**
   (el programa aún no tiene firma de código de pago; puedes verificarlo con los hashes de abajo).
3. Sigue el asistente. Al terminar, abre **Nimbo** desde el menú Inicio.

Para quitarlo: *Configuración → Aplicaciones → Nimbo → Desinstalar*. Tu historial y reglas se conservan.

Los archivos se compilan en GitHub Actions desde el código de esta etiqueta, con atestación de procedencia:
`gh attestation verify Nimbo-Setup-{version}.exe --repo {REPO}`

## SHA-256

```text
{sums.strip()}
```
"""
    (ROOT / "release-notes.md").write_text(text, encoding="utf-8")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
