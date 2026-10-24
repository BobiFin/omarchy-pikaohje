from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from bindings import (build_bindings, display_combo, load_bindings, load_theme,
                      matches, parse_runtime, source_index)
from translations import translate


def runtime(key="K", description="Keybindings", mask=64, dispatcher="__lua", submap="", flags="d"):
    return (f"bind{flags}\n\tmodmask: {mask}\n\tsubmap: {submap}\n\tkey: {key}\n"
            f"\tkeycode: 0\n\tdescription: {description}\n\tdispatcher: {dispatcher}\n\targ: 74\n\n")


class ReaderTests(unittest.TestCase):
    def test_active_defaults_and_custom_override(self):
        with tempfile.TemporaryDirectory() as directory:
            default = Path(directory) / "defaults.lua"
            custom = Path(directory) / "bindings.lua"
            default.write_text('o.bind("SUPER + K", "Keybindings", "command")\n'
                               'o.bind("SUPER + F", "Full screen", "command")\n')
            custom.write_text('hl.unbind("SUPER + K")\n'
                              'o.bind("SUPER + K", "Oma ohje", "dangerous command")\n')
            index, paths, warnings = source_index([default, custom])
            bindings = build_bindings(runtime(description="Oma ohje"), index)
            self.assertEqual(len(bindings), 1)
            self.assertEqual(bindings[0].description, "Oma ohje")
            self.assertIn(str(custom) + ":2", bindings[0].source)
            self.assertEqual(len(paths), 2)
            self.assertEqual(warnings, [])

    def test_comments_and_lua_code_are_not_executed(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.lua"
            marker = Path(directory) / "must-not-exist"
            path.write_text(f'os.execute("touch {marker}")\n'
                            '-- o.bind("SUPER + Q", "Comment", "rm command")\n'
                            '--[[ o.bind("SUPER + F", "Comment", "exec") ]]\n'
                            'o.bind("SUPER + K", "Oma ohje", "touch marker")\n')
            index, _, _ = source_index([path])
            self.assertEqual(len(index), 1)
            self.assertFalse(marker.exists())

    def test_nil_description_and_special_character(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "config.lua"
            path.write_text("o.bind('SUPER + COMMA', nil, 'unknown command')\n")
            index, _, _ = source_index([path])
            b = build_bindings(runtime(key="comma", description=""), index)[0]
            self.assertIn("kuvaus puuttuu", b.description)
            self.assertIn(str(path), b.source)

    def test_full_key_not_repeated_and_number_keycodes(self):
        self.assertEqual(display_combo(65, "SUPER + SHIFT + code:10"), "Super + Shift + 1")
        self.assertEqual(display_combo(64, "code:19"), "Super + 0")
        self.assertEqual(display_combo(0, "code:201"), "CODE:201")
        self.assertEqual(display_combo(0, "mouse:272"), "Hiiri vasen")

    def test_empty_key_uses_keycode(self):
        text = runtime(key="").replace("keycode: 0", "keycode: 10")
        self.assertEqual(build_bindings(text, [])[0].keys, "Super + 1")

    def test_submap_and_flags_preserved(self):
        b = build_bindings(runtime(submap="capture", flags="rel"), [])[0]
        self.assertIn("Alitila: capture", b.context)
        self.assertIn("vapautettaessa", b.context)
        self.assertIn("toistuu", b.context)
        self.assertIn("lukittuna", b.context)

    def test_dynamic_lua_binding_uses_live_description(self):
        b = build_bindings(runtime(description="Switch to workspace 9", key="code:18"), [])[0]
        self.assertEqual(b.description, "Siirry työtilaan 9")
        self.assertEqual(b.keys, "Super + 9")

    def test_finnish_english_keys_and_accent_insensitive_multiword_search(self):
        b = build_bindings(runtime(description="Screenshot", key="PRINT"), [])[0]
        for query in ("kuvakaappaus", "screenshot", "SUPER print", "OTA kuva", ""):
            self.assertTrue(matches(b, query), query)
        self.assertFalse(matches(b, "kuvakaappaus ei-osu"))
        theme = build_bindings(runtime(description="Theme menu"), [])[0]
        self.assertTrue(matches(theme, "vaihda teemaa"))
        light = build_bindings(runtime(description="Keyboard brightness up"), [])[0]
        self.assertTrue(matches(light, "nappaimiston"))

    def test_runtime_no_command_dispatch(self):
        from subprocess import CompletedProcess
        with patch("bindings.subprocess.run", return_value=CompletedProcess([], 0, runtime(), "")) as run:
            result, _, _ = load_bindings()
        self.assertTrue(result)
        self.assertEqual(run.call_count, 1)
        self.assertEqual(run.call_args.args[0], ["hyprctl", "binds"])

    def test_unreadable_sources_warn(self):
        index, _, warnings = source_index([Path("/nonexistent-pikaohje-file")])
        self.assertFalse(index)
        self.assertEqual(len(warnings), 1)

    def test_bad_runtime_reports_error(self):
        from subprocess import CompletedProcess
        for result in (CompletedProcess([], 1, "", "error"), CompletedProcess([], 0, "", "")):
            with patch("bindings.subprocess.run", return_value=result), self.assertRaises(RuntimeError):
                load_bindings()

    def test_theme_reads_current_palette_and_ignores_css_injection(self):
        with tempfile.TemporaryDirectory() as directory:
            home = Path(directory)
            base = home / ".local/state/omarchy/current"
            (base / "theme").mkdir(parents=True)
            (base / "theme.name").write_text("oma-teema")
            (base / "theme/colors.toml").write_text('accent = "#123456"\nbackground = "evil; css"\n')
            colors, name = load_theme(home)
            self.assertEqual(colors["accent"], "#123456")
            self.assertEqual(name, "oma-teema")
            self.assertTrue(colors["background"].startswith("#"))

    def test_unknown_user_descriptions_are_kept(self):
        self.assertEqual(translate("Oma SSH-yhteys"), "Oma SSH-yhteys")
        self.assertEqual(translate("Bar panel 4"), "Avaa yläpalkin paneeli 4")


if __name__ == "__main__":
    unittest.main()
