# Regenera requirements.txt y requirements-dev.txt (con hashes) desde pyproject.toml. Requiere uv:  pip install uv
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
uv pip compile pyproject.toml --extra ui --extra pdf --universal --generate-hashes --python-version 3.11 -o requirements.txt
uv pip compile pyproject.toml --extra ui --extra pdf --extra dev --universal --generate-hashes --python-version 3.11 -o requirements-dev.txt
Write-Host "Listo. Revisa el diff y haz commit de los dos archivos."
