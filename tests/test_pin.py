import contextlib
import io
import json
import os
import unittest
from pathlib import Path
from unittest import mock

from nimbo import cli
from nimbo import config as cfg
from nimbo.protect import Protection
from tests.test_phase23 import Base


class PinTests(Base):
    def run_cli(self, *argv):
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = cli.main([*argv])
        return rc, buf.getvalue()

    def setUp(self):
        super().setUp()
        self.home = self.tmp / "home"
        self.home.mkdir()
        patcher = mock.patch.dict(os.environ, {"NIMBO_HOME": str(self.home)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_pinned_file_is_blocked_but_neighbours_are_not(self):
        box = self.root / "Escritorio"
        box.mkdir(parents=True, exist_ok=True)
        keep = box / "presupuesto.xlsx"
        other = box / "otro.xlsx"
        keep.write_bytes(b"1")
        other.write_bytes(b"2")
        prot = Protection(pinned=[keep])
        self.assertIn("fijado", prot.blocked_reason(str(keep), str(box)) or "")
        self.assertIsNone(prot.blocked_reason(str(other), str(box)))

    def test_pinned_folder_covers_its_content(self):
        box = self.root / "Escritorio"
        folder = box / "Importante"
        folder.mkdir(parents=True, exist_ok=True)
        f = folder / "a.xlsx"
        f.write_bytes(b"1")
        prot = Protection(pinned=[folder])
        self.assertIn("fijado", prot.blocked_reason(str(f), str(box)) or "")

    def test_cli_pin_list_remove_and_from_system(self):
        f = self.root / "Escritorio" / "clave.xlsx"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b"1")
        rc, out = self.run_cli("pin", str(f))
        self.assertEqual(rc, 0)
        self.assertIn("Fijado", out)
        self.assertEqual(json.loads((self.home / "config.json").read_text(encoding="utf-8"))["pinned_files"], [str(f)])
        self.assertIn("clave.xlsx", self.run_cli("pin", "--list")[1])
        prot = Protection.from_system()
        self.assertTrue(prot.blocked_reason(str(f), str(f.parent)))
        self.run_cli("pin", str(f))  # repetir no duplica
        self.assertEqual(len(cfg.load_user_config()["pinned_files"]), 1)
        rc, out = self.run_cli("pin", "--remove", str(f))
        self.assertEqual(rc, 0)
        self.assertEqual(cfg.load_user_config()["pinned_files"], [])
        self.assertFalse(Protection.from_system().blocked_reason(str(f), str(f.parent)))

    def test_cli_pin_missing_path_fails(self):
        rc, out = self.run_cli("pin", str(Path(self.root) / "no-existe.xlsx"))
        self.assertEqual(rc, 1)
        self.assertIn("No existe", out)


if __name__ == "__main__":
    unittest.main()


class PinShellTests(Base):
    def setUp(self):
        super().setUp()
        home = self.tmp / "home2"
        home.mkdir()
        patcher = mock.patch.dict(os.environ, {"NIMBO_HOME": str(home)})
        patcher.start()
        self.addCleanup(patcher.stop)

    def test_toggle_pins_then_releases(self):
        from nimbo import pins

        f = self.root / "Escritorio" / "x.xlsx"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b"1")
        self.assertEqual(pins.toggle([str(f)]), ([str(f)], []))
        self.assertEqual(pins.list_pins(), [str(f)])
        self.assertEqual(pins.toggle([str(f)]), ([], [str(f)]))
        self.assertEqual(pins.list_pins(), [])
        self.assertIn("Fijado: x.xlsx", pins.message_for([str(f)], []))
        self.assertIn("Soltado", pins.message_for([], [str(f)]))

    def test_running_protection_sees_new_pins_immediately(self):
        from nimbo import pins

        f = self.root / "Escritorio" / "vivo.xlsx"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b"1")
        prot = Protection.from_system()  # como el vigilante: se crea una sola vez
        self.assertIsNone(prot.blocked_reason(str(f), str(f.parent)))
        pins.pin([str(f)])
        self.assertIn("fijado", prot.blocked_reason(str(f), str(f.parent)) or "")
        pins.unpin([str(f)])
        self.assertIsNone(prot.blocked_reason(str(f), str(f.parent)))

    def test_change_is_seen_even_if_file_time_does_not_move(self):
        """Regresión Windows: con mtime de poca resolución, fijar y soltar seguidos no se notaba."""
        from nimbo import pins

        f = self.root / "Escritorio" / "rapido.xlsx"
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_bytes(b"1")
        prot = Protection.from_system()
        pins.pin([str(f)])
        self.assertTrue(prot.blocked_reason(str(f), str(f.parent)))
        cfgfile = cfg.user_config_path()
        stamp = cfgfile.stat().st_mtime_ns
        pins.unpin([str(f)])
        os.utime(cfgfile, ns=(stamp, stamp))  # misma hora que antes
        self.assertIsNone(prot.blocked_reason(str(f), str(f.parent)))

    def test_run_shell_without_paths_is_an_error(self):
        from nimbo import pins

        self.assertEqual(pins.run_shell([]), 2)
        with mock.patch.object(pins, "_toast") as toast:
            f = self.root / "a.xlsx"
            f.write_bytes(b"1")
            self.assertEqual(pins.run_shell([str(f)]), 0)
            toast.assert_called_once()
