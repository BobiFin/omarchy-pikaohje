from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from bindings import Binding
from install_shortcut import install, install_launcher


class InstallerTests(unittest.TestCase):
    def test_launcher_installs_icon_and_preserves_exec_arguments(self):
        from gi.repository import Gio, GLib
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            project = home / 'projekti $nimi `testi` % "lainaus" \\ polku'
            (project / "assets").mkdir(parents=True)
            svg = Path(__file__).resolve().parents[1] / "assets/omarchy-pikaohje.svg"
            (project / "assets/omarchy-pikaohje.svg").write_bytes(svg.read_bytes())
            script = project / "pikaohje.py"
            with patch("install_shortcut.shutil.which", return_value=None):
                desktop = install_launcher(home, script, "/usr/bin/python3")
            app = Gio.DesktopAppInfo.new_from_filename(str(desktop))
            self.assertIsNotNone(app)
            self.assertTrue(app.should_show())
            # GLib expands field codes when launching; inspect the parsed Exec here.
            valid, argv = GLib.shell_parse_argv(app.get_commandline())
            self.assertTrue(valid)
            self.assertEqual(argv, ["/usr/bin/python3", str(script).replace("%", "%%")])
            self.assertEqual(app.get_icon().to_string(), "fi.tomi.OmarchyPikaohje")
            self.assertEqual((home / ".local/share/icons/hicolor/scalable/apps/fi.tomi.OmarchyPikaohje.svg").read_bytes(), svg.read_bytes())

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
