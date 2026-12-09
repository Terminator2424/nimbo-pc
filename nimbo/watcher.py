"""Modo vigilante: cada cierto tiempo revisa Descargas/Escritorio y ordena lo nuevo.

Sin dependencias externas (sondeo por tiempo). Aprende de tus correcciones cada ~10 ciclos.
"""

from __future__ import annotations

import os
import sqlite3
import time
from datetime import datetime
from pathlib import Path
from collections.abc import Callable

from .i18n import tr
from .classifier import Layout, build_plan
from .journal import apply_plan
from .learning import detect_corrections, load_rules
from .protect import Protection


def _tail(path: str) -> str:
    parts = Path(path).parent.parts
    return "/".join(parts[-2:])


def watch(
    conn: sqlite3.Connection,
    inbox: list[Path],
    layout: Layout,
    protection: Protection,
    *,
    apply: bool | Callable[[], bool],
    interval: float = 30,
    settle: float = 60,
    deep: bool = False,
    max_cycles: int | None = None,
    log: Callable[[str], None] = print,
    sleep: Callable[[float], None] = time.sleep,
    should_stop: Callable[[], bool] = lambda: False,
    learn_every: int = 10,
    notify: Callable[[str], None] | None = None,
) -> int:
    cycles = 0
    last_state: tuple | None = None
    try:
        while (max_cycles is None or cycles < max_cycles) and not should_stop():
            cycles += 1
            stamp = datetime.now().strftime("%H:%M:%S")
            try:
                if cycles % learn_every == 0:
                    roots = [layout.pictures, layout.videos, layout.music, layout.documents, layout.downloads]
                    for msg in detect_corrections(conn, [r for r in roots if r.is_dir()], inbox):
                        log(f"[{stamp}] {msg}")
                plan = build_plan(inbox, layout, protection, deep=deep, settle_seconds=settle, rules=load_rules(conn))
                do_apply = apply() if callable(apply) else apply
                state = (len(plan.moves), len(plan.skipped), do_apply)
                if state != last_state:  # solo avisa cuando algo cambia (no cada 30 s)
                    last_state = state
                    modo = tr("moviendo de verdad") if do_apply else tr("SOLO SIMULACIÓN (nada se mueve)")
                    log(
                        tr(
                            "[{stamp}] Revisé las carpetas: {v0} por mover, {v1} se quedan quietos · {modo}",
                            stamp=stamp,
                            v0=len(plan.moves),
                            v1=len(plan.skipped),
                            modo=modo,
                        )
                    )
                    if not do_apply:
                        for m in plan.moves:
                            log(
                                tr(
                                    "[{stamp}]   (simulación) {v0} → {v1}  [{v2}]",
                                    stamp=stamp,
                                    v0=os.path.basename(m.src),
                                    v1=_tail(m.dst),
                                    v2=m.reason,
                                )
                            )
                if plan.moves and do_apply:
                    r = apply_plan(conn, plan, layout, protection, inbox, kind="watch")
                    last_state = None  # tras mover, vuelve a resumir
                    log(
                        tr(
                            "[{stamp}] movidos {v0}, a cuarentena {v1}, omitidos {v2}, fallidos {v3} (lote {v4})",
                            stamp=stamp,
                            v0=r.done,
                            v1=r.quarantined,
                            v2=len(r.skipped),
                            v3=len(r.failed),
                            v4=r.batch_id,
                        )
                    )
                    for f in r.failed:
                        log(f"[{stamp}]   fallo: {f}")
                    if notify and (r.done or r.quarantined):
                        notify(tr("Moví {v0} archivo(s). Puedes deshacerlo en Historial.", v0=r.done + r.quarantined))
            except Exception as e:  # el vigilante nunca debe morirse por un error puntual
                log(tr("[{stamp}] error en este ciclo (sigo vigilando): {e}", stamp=stamp, e=e))
            if (max_cycles is None or cycles < max_cycles) and not should_stop():
                sleep(interval)
    except KeyboardInterrupt:
        log("Vigilante detenido.")
    return cycles
