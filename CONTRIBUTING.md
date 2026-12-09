# Contribuir

1. Crea una rama; cambios pequeños y con pruebas.
2. Antes de abrir el PR deben pasar (CI lo repite en Linux y Windows):
   `ruff check . && ruff format --check . && mypy nimbo && bandit -q -r nimbo -c pyproject.toml && python -m unittest discover -s tests -t .`
3. **Reglas innegociables** (un PR que las rompa se rechaza): nada que borre datos del usuario; nada que sobrescriba; todo movimiento
   pasa por `journal`/`projmove` y se registra; nada de red salvo `ai.py` y solo localhost; el núcleo sin dependencias externas.
4. Cualquier `# nosec` o `# noqa` necesita una frase de justificación.
5. Cambios en esquema SQLite: ver `docs/ROADMAP.md` (migraciones versionadas pendientes).

## Dependencias

Las versiones exactas (con hashes) están en `requirements.txt` y `requirements-dev.txt`. Tras cambiar `pyproject.toml` (o fusionar un PR de Dependabot), regenéralas con `scripts/relock.ps1`.

## Textos e idiomas

Todo texto visible se escribe en español dentro de `tr("...")` (de `nimbo/i18n.py`) y su traducción va en `nimbo/lang_en.py`; los datos variables se pasan como argumentos: `tr("Listo: {n} movidos", n=3)`. No traduzcas nombres de carpetas que Nimbo crea ni los prompts de la IA. Las pruebas (`tests/test_i18n.py`) fallan si falta una traducción o si cambian los `{marcadores}`. Para otro idioma: agrega su diccionario, súmalo a `SUPPORTED` y a `NAMES` en `i18n.py`, y una sección en `installer/nimbo.iss`.
