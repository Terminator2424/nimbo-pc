"""`nimbo doctor`: autodiagnóstico para auditoría (no modifica nada)."""

from __future__ import annotations
from .i18n import tr

import os
import platform
import shutil
import sqlite3
import sys

from . import __version__
from . import ai as ailib
from . import config as cfg

OK, WARN, ERR = "OK", "AVISO", "ERROR"


def run_checks(conn: sqlite3.Connection, layout, inbox, protection) -> list[tuple[str, str, str]]:
    r: list[tuple[str, str, str]] = []
    r.append(
        (
            OK,
            tr("versión"),
            tr(
                "Nimbo {__version__} · Python {v0} · {v1}",
                __version__=__version__,
                v0=sys.version.split()[0],
                v1=platform.platform(),
            ),
        )
    )
    ok = conn.execute("PRAGMA integrity_check").fetchone()[0]
    r.append((OK if ok == "ok" else ERR, tr("base de datos"), f"integridad: {ok}"))
    n_moves = conn.execute("SELECT COUNT(*) FROM moves WHERE status='done'").fetchone()[0]
    gone = [row for row in conn.execute("SELECT dst FROM moves WHERE status='done'") if not os.path.lexists(row[0])]
    r.append(
        (
            OK if not gone else WARN,
            "historial",
            tr("{n_moves} movimientos vigentes; {v0} ya no están en su destino", n_moves=n_moves, v0=len(gone))
            + (tr(" (los movió alguien más; `learn` los analiza)") if gone else ""),
        )
    )
    cfgd = cfg.load_user_config()
    r.append((OK, "config.json", f"{cfg.user_config_path()} ({len(cfgd)} claves)" if cfgd else tr("sin personalizar")))
    _, problem = ailib.ai_status()
    if cfgd.get("ai"):
        r.append((OK if not problem else ERR, "IA local", problem or tr("servidor local válido")))
    else:
        r.append((OK, "IA local", tr("no configurada (opcional)")))
    missing = [str(p) for p in inbox if not p.is_dir()]
    r.append(
        (
            OK if not missing else WARN,
            tr("carpetas de entrada"),
            ", ".join(str(p) for p in inbox) if not missing else tr("no existen: {missing}", missing=missing),
        )
    )
    r.append(
        (
            OK,
            "zonas protegidas",
            tr("{v0} rutas protegidas además de los nombres reservados", v0=len(protection.prefixes)),
        )
    )
    r.append(
        (
            OK if shutil.which("git") else WARN,
            "git",
            "disponible"
            if shutil.which("git")
            else tr("no encontrado: no se podrá verificar repos con `git status` al mover proyectos"),
        )
    )
    r.append((OK, "datos", str(cfg.data_dir())))
    return r
