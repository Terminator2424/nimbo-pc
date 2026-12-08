import unittest

import customtkinter as ctk

from nimbo.ui_widgets import Style, button


class ButtonFitTests(unittest.TestCase):
    def test_button_is_never_narrower_than_its_text(self):
        root = ctk.CTk()
        self.addCleanup(root.destroy)
        st = Style("#007AFF")
        text = "Buscar en mi usuario con un texto bastante largo"
        b = button(root, st, text, lambda: None, "primary", 50)
        self.assertGreaterEqual(b.cget("width"), st.headline.measure(text))

    def test_requested_width_is_kept_when_text_is_short(self):
        root = ctk.CTk()
        self.addCleanup(root.destroy)
        b = button(root, Style("#007AFF"), "OK", lambda: None, "primary", 220)
        self.assertEqual(b.cget("width"), 220)


if __name__ == "__main__":
    unittest.main()


class HeaderLayoutTests(unittest.TestCase):
    def test_header_buttons_keep_their_width_in_a_narrow_window(self):
        """Regresión: el subtítulo largo le quitaba el sitio al botón de la izquierda y lo cortaba."""
        from nimbo.ui_widgets import header

        root = ctk.CTk()
        self.addCleanup(root.destroy)
        root.geometry("700x400")
        st = Style("#007AFF")
        page = ctk.CTkFrame(root)
        page.pack(fill="both", expand=True)
        act = header(
            page,
            st,
            "Proyectos",
            "Los encuentro por su contenido (git, package.json…), aunque se llamen 1234567. Nada se mueve.",
        )
        b2 = button(act, st, "Todos los discos", lambda: None, "secondary", 150)
        b2.pack(side="right", padx=(8, 0))
        b1 = button(act, st, "Buscar en mi usuario", lambda: None, "primary", 180)
        b1.pack(side="right")
        root.update_idletasks()
        root.update()
        for b in (b1, b2):
            self.assertEqual(b.winfo_width(), b.winfo_reqwidth())
