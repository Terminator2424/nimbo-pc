"""Idioma de la interfaz: español (base) e inglés.

El código usa `tr("texto en español")`; si el idioma es inglés se busca la traducción en `lang_en.EN`.
Un texto sin traducción se muestra en español (nunca falla). Orden para decidir el idioma:
variable NIMBO_LANG, `language` en config.json, el idioma elegido en el instalador (registro) y el de Windows.
"""

from __future__ import annotations

import locale
import os
import sys

from . import config as cfg

SUPPORTED = ("es", "en")
NAMES = {"es": "Español", "en": "English"}
_state: dict[str, str | None] = {"lang": None}


def _pick(value: object) -> str | None:
    v = str(value or "").strip().lower()
    if v.startswith(("es", "spanish")):
        return "es"
    if v.startswith(("en", "english")):
        return "en"
    return None


def _from_registry() -> str | None:
    if sys.platform != "win32":
        return None
    try:
        import winreg

        with winreg.OpenKey(winreg.HKEY_CURRENT_USER, r"Software\Nimbo") as key:
            return _pick(winreg.QueryValueEx(key, "Language")[0])
    except OSError:
        return None


def _from_system() -> str:
    if sys.platform == "win32":
        try:
            import ctypes

            lang_id = ctypes.windll.kernel32.GetUserDefaultUILanguage() & 0x3FF
            return "es" if lang_id == 0x0A else "en"
        except (AttributeError, OSError):
            pass
    name = locale.getlocale()[0] or os.environ.get("LANG", "")
    return _pick(name) or "en"


def detect() -> str:
    env = _pick(os.environ.get("NIMBO_LANG"))
    if env:
        return env
    saved = _pick(cfg.load_user_config().get("language"))
    return saved or _from_registry() or _from_system()


def current() -> str:
    lang = _state["lang"]
    if lang is None:
        lang = _state["lang"] = detect()
    return lang


def set_language(code: str, persist: bool = False) -> str:
    """Cambia el idioma en vivo; con persist=True lo guarda en config.json."""
    lang = _state["lang"] = _pick(code) or "es"
    if persist:
        cfg.save_user_config({"language": lang})
    return lang


def reset() -> None:
    """Vuelve a detectar el idioma (para pruebas)."""
    _state["lang"] = None


def tr(text: str, **kw: object) -> str:
    """Traduce `text` (escrito en español). Con argumentos, rellena las {llaves} después de traducir."""
    if current() == "en":
        from .lang_en import EN

        text = EN.get(text, text)
    return text.format(**kw) if kw else text
