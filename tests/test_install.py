from pathlib import Path
import tempfile
import unittest

from bindings import Binding
from install_shortcut import install


class InstallerTests(unittest.TestCase):
    def test_backup_preserves_original_and_second_install_changes_nothing(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bindings.lua"
            original = '-- Oma alkuperäinen asetus\no.bind("SUPER + Q", "Oma", "program")\n'
            path.write_text(original)
            backup = install(path, [], "python3 '/tmp/project with spaces/pikaohje.py'")
            self.assertEqual(backup.read_text(), original)
            self.assertTrue(path.read_text().startswith(original))
            self.assertIn("SUPER + CTRL + F1", path.read_text())
            content = path.read_bytes()
            self.assertIsNone(install(path, [], "python3 '/tmp/project with spaces/pikaohje.py'"))
            self.assertEqual(path.read_bytes(), content)

    def test_conflict_leaves_config_untouched(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bindings.lua"
            path.write_text("-- oma")
            binding = Binding("Super + Ctrl + F1", "Muu", "Muu", "", "", 68, "F1")
            with self.assertRaises(RuntimeError):
                install(path, [binding], "python3 app.py")
            self.assertEqual(path.read_text(), "-- oma")
            self.assertEqual(list(Path(directory).glob("*.bak*")), [])

    def test_different_existing_block_not_overwritten(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "bindings.lua"
            path.write_text("-- BEGIN omarchy-pikaohje\n-- oma muutos\n")
            with self.assertRaises(RuntimeError):
                install(path, [], "python3 app.py")
            self.assertIn("oma muutos", path.read_text())
