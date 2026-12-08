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
