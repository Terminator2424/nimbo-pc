"""Archivos y carpetas fijados: Nimbo nunca los mueve.

Lo usan la línea de comandos (`pin`), la ventana (Plan y Ajustes) y el clic derecho del Explorador.
Las escrituras usan un candado simple porque el Explorador lanza un proceso por archivo seleccionado.
"""

from __future__ import annotations

import contextlib
import logging
import os
import time
from collections.abc import Iterable

from . import config as cfg
from .i18n import tr
from .pathutil import norm

log = logging.getLogger(__name__)
KEY = "pinned_files"


class _Lock:
    """Candado por archivo (sobrevive a procesos); si no se logra en 5 s, sigue sin él antes que fallar."""

    def __init__(self) -> None:
        self.path = str(cfg.user_config_path()) + ".lock"
        self.held = False

    def __enter__(self) -> _Lock:
        cfg.user_config_path().parent.mkdir(parents=True, exist_ok=True)
        deadline = time.monotonic() + 5
        while not self.held:
            try:
                os.close(os.open(self.path, os.O_CREAT | os.O_EXCL | os.O_WRONLY))
                self.held = True
            except FileExistsError:
                with contextlib.suppress(OSError):
                    if time.time() - os.path.getmtime(self.path) > 10:  # candado huérfano
                        os.remove(self.path)
                        continue
                if time.monotonic() > deadline:
                    break
                time.sleep(0.05)
            except OSError:
                break
        return self

    def __exit__(self, *_exc) -> None:
        if self.held:
            with contextlib.suppress(OSError):
                os.remove(self.path)


def list_pins() -> list[str]:
    return [str(p) for p in cfg.load_user_config().get(KEY) or []]


def pin(paths: Iterable[str]) -> list[str]:
    """Fija las rutas; devuelve las que se agregaron (las ya fijadas se ignoran)."""
    targets = [os.path.abspath(p) for p in paths]
    added: list[str] = []
    with _Lock():
        cur = list_pins()
        have = {norm(p) for p in cur}
        for p in targets:
            if norm(p) not in have:
                cur.append(p)
                have.add(norm(p))
                added.append(p)
        if added:
            cfg.save_user_config({KEY: cur})
    return added


def unpin(paths: Iterable[str]) -> list[str]:
    """Quita las rutas fijadas; devuelve las que se quitaron."""
    keys = {norm(os.path.abspath(p)) for p in paths}
    with _Lock():
        cur = list_pins()
        left = [p for p in cur if norm(p) not in keys]
        removed = [p for p in cur if norm(p) in keys]
        if removed:
            cfg.save_user_config({KEY: left})
    return removed


def toggle(paths: Iterable[str]) -> tuple[list[str], list[str]]:
    """Fija lo que no estaba fijado y suelta lo que sí. Devuelve (fijados, soltados)."""
    targets = [os.path.abspath(p) for p in paths]
    pinned: list[str] = []
    released: list[str] = []
    with _Lock():
        cur = list_pins()
        for p in targets:
            key = norm(p)
            hit = [q for q in cur if norm(q) == key]
            if hit:
                cur = [q for q in cur if norm(q) != key]
                released.append(p)
            else:
                cur.append(p)
                pinned.append(p)
        if pinned or released:
            cfg.save_user_config({KEY: cur})
    return pinned, released


def _label(paths: list[str]) -> str:
    name = os.path.basename(paths[0].rstrip("\\/")) or paths[0]
    return name if len(paths) == 1 else tr("{name} y {v0} más", name=name, v0=len(paths) - 1)


def message_for(pinned: list[str], released: list[str]) -> str:
    lines = []
    if pinned:
        lines.append(tr("Fijado: {v0}\nNimbo ya no lo moverá.", v0=_label(pinned)))
    if released:
        lines.append(tr("Soltado: {v0}\nNimbo volverá a ordenarlo.", v0=_label(released)))
    return "\n\n".join(lines)


def _toast(text: str) -> None:
    """Aviso pequeño abajo a la derecha que se cierra solo."""
    import tkinter as tk

    try:
        root = tk.Tk()
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        root.configure(bg="#2C2C2E")
        tk.Label(
            root, text=text, justify="left", fg="#FFFFFF", bg="#2C2C2E", font=("Segoe UI", 11), padx=22, pady=14
        ).pack()
        root.update_idletasks()
        w, h = root.winfo_reqwidth(), root.winfo_reqheight()
        x, y = root.winfo_screenwidth() - w - 24, root.winfo_screenheight() - h - 72
        root.geometry(f"{w}x{h}+{x}+{y}")
        root.after(2600, root.destroy)
        root.mainloop()
    except Exception:  # un aviso que no sale no debe romper el clic derecho
        log.debug("no se pudo mostrar el aviso", exc_info=True)


def run_shell(paths: list[str]) -> int:
    """Lo que ejecuta el clic derecho «Fijar en Nimbo»: alterna fijado/suelto y avisa."""
    paths = [p for p in paths if p]
    if not paths:
        return 2
    pinned, released = toggle(paths)
    msg = message_for(pinned, released)
    if msg:
        _toast(msg)
    return 0
