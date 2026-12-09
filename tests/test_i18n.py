import ast
import contextlib
import io
import os
import re
import unittest
from pathlib import Path
from unittest import mock

from nimbo import cli, i18n
from nimbo.lang_en import EN
from nimbo.i18n import tr
from tests.test_phase23 import Base

NIMBO = Path(__file__).resolve().parent.parent / "nimbo"
# Textos que el código traduce desde una variable (menú lateral, estados, valores por defecto)
DYNAMIC = [
    "Plan",
    "Historial",
    "Proyectos",
    "Sugerencias",
    "Vigilante",
    "Ajustes",
    "Hecho",
    "Deshecho",
    "No estaba",
    "Corregido",
    "Continuar",
    "Cancelar",
    "Todo en orden",
    "Sistema",
    "Claro",
    "Oscuro",
    "Solo nombres",
    "Nombres + contenido",
]


def _keys_in_code():
    keys = set()
    for f in NIMBO.glob("*.py"):
        if f.name in ("lang_en.py", "i18n.py"):
            continue
        for n in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "tr" and n.args:
                a = n.args[0]
                if isinstance(a, ast.Constant) and isinstance(a.value, str):
                    keys.add(a.value)
    return keys


def _fields(text):
    return sorted(re.findall(r"\{([A-Za-z_0-9]+)[^{}]*\}", text))


class Catalog(unittest.TestCase):
    def test_every_text_in_the_code_has_an_english_translation(self):
        missing = sorted(k for k in _keys_in_code() | set(DYNAMIC) if k not in EN)
        self.assertEqual(missing, [], "faltan traducciones al inglés")

    def test_translations_keep_the_same_placeholders_and_line_breaks(self):
        for es, en in EN.items():
            self.assertEqual(_fields(es), _fields(en), es)
            self.assertEqual(es.startswith(("\n", "\r")), en.startswith(("\n", "\r")), es)

    def test_no_unused_translations(self):
        unused = sorted(k for k in EN if k not in _keys_in_code() | set(DYNAMIC))
        self.assertEqual(unused, [], "traducciones que ya no se usan")


class Switching(Base):
    def setUp(self):
        super().setUp()
        home = self.tmp / "h"
        home.mkdir()
        p = mock.patch.dict(os.environ, {"NIMBO_HOME": str(home), "NIMBO_LANG": "es"})
        p.start()
        self.addCleanup(p.stop)
        i18n.reset()
        self.addCleanup(i18n.reset)

    def test_spanish_is_the_identity_and_english_translates_with_arguments(self):
        self.assertEqual(tr("Plan"), "Plan")
        self.assertEqual(tr("Listo: {v0} movidos", v0=3), "Listo: 3 movidos")
        i18n.set_language("en")
        self.assertEqual(tr("Listo: {v0} movidos", v0=3), "Done: 3 moved")
        self.assertEqual(tr("Texto que no está en el diccionario"), "Texto que no está en el diccionario")

    def test_choice_is_saved_and_detected_again(self):
        i18n.set_language("en", persist=True)
        with mock.patch.dict(os.environ, {"NIMBO_LANG": ""}):
            i18n.reset()
            self.assertEqual(i18n.current(), "en")
        i18n.set_language("es", persist=True)
        with mock.patch.dict(os.environ, {"NIMBO_LANG": ""}):
            i18n.reset()
            self.assertEqual(i18n.current(), "es")

    def test_cli_lang_command(self):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            self.assertEqual(cli.main(["lang", "en"]), 0)
            self.assertEqual(cli.main(["lang"]), 0)
        out = buf.getvalue()
        self.assertIn("Language saved: English", out)
        self.assertIn("Current language: English", out)

    def test_cli_help_and_messages_in_english(self):
        i18n.set_language("en")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cli.main(["pin", "--list"])
        self.assertEqual(rc, 0)
        self.assertIn("Nothing is pinned", buf.getvalue())

    def test_window_builds_and_switches_language_live(self):
        from nimbo import ui
        from nimbo.lab import create_lab

        lab = self.tmp / "lab"
        create_lab(lab)
        app = ui.App(layout_root=str(lab), db=str(self.tmp / "ui.db"))
        try:
            app.update()
            app._set_language("English")
            app.update()
            self.assertEqual(i18n.current(), "en")
            for key in ("plan", "historial", "proyectos", "ia", "vigilante", "ajustes"):
                app.show(key)
                app.update()
            texts = []

            def walk(w):
                with contextlib.suppress(Exception):
                    t = w.cget("text")
                    if isinstance(t, str):
                        texts.append(t)
                for c in w.winfo_children():
                    walk(c)

            walk(app)
            self.assertIn("Settings", texts)
            self.assertIn("Appearance", texts)
            app._set_language("Español")
            app.update()
            self.assertEqual(i18n.current(), "es")
        finally:
            app.quit_app()


if __name__ == "__main__":
    unittest.main()
