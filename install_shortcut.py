#!/usr/bin/env python3
"""Asenna pikanäppäin, sovellusvalikon käynnistin ja kuvake käyttäjälle."""
from datetime import datetime
import json
from pathlib import Path
import shlex
import shutil
import subprocess
import sys

from bindings import load_bindings

START = "-- BEGIN omarchy-pikaohje"
END = "-- END omarchy-pikaohje"
COMBO = "SUPER + CTRL + F1"


def desktop_argument(value):
    """Lainaa Exec-argumentti desktop-tiedoston kahden jäsennyskierroksen läpi."""
    value = str(value).replace("%", "%%")
    for character in ('\\', '"', '`', '$'):
        value = value.replace(character, '\\' + character)
    return '"' + value.replace('\\', '\\\\') + '"'


def install_launcher(home, script, executable):
    data = home / ".local/share"
    icon = data / "icons/hicolor/scalable/apps/fi.tomi.OmarchyPikaohje.svg"
    desktop = data / "applications/fi.tomi.OmarchyPikaohje.desktop"
    icon.parent.mkdir(parents=True, exist_ok=True)
    desktop.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(script.parent / "assets/omarchy-pikaohje.svg", icon)
    command = " ".join(desktop_argument(arg) for arg in (executable, script))
    desktop.write_text(
        "[Desktop Entry]\nType=Application\nName=Omarchy-pikaohje\n"
        "Comment=Suomenkielinen haettava pikanäppäinohje\n"
        f"Exec={command}\nIcon=fi.tomi.OmarchyPikaohje\n"
        "Terminal=false\nCategories=Utility;Documentation;\n"
        "Keywords=Omarchy;pikaohje;pikanäppäimet;ohje;shortcuts;help;\n"
        "StartupWMClass=fi.tomi.OmarchyPikaohje\n", encoding="utf-8")
    if shutil.which("update-desktop-database"):
        subprocess.run(["update-desktop-database", str(desktop.parent)], check=True, timeout=10)
    if shutil.which("gtk-update-icon-cache"):
        subprocess.run(["gtk-update-icon-cache", "-f", "-t", str(data / "icons/hicolor")],
                       check=True, timeout=10)
    return desktop


def install(path, bindings, command):
    original = path.read_text()
    block = (f'{START}\no.bind("{COMBO}", "Suomenkielinen pikanäppäinohje", '
             + json.dumps(command, ensure_ascii=False) + f')\n{END}\n')
    if START in original or END in original:
        if block in original:
            return None
        raise RuntimeError("Tiedostossa on erilainen pikaohjeasetus. Tarkista se käsin; mitään ei muutettu.")
    if any(binding.mask == 68 and binding.key == "F1" for binding in bindings):
        raise RuntimeError("Super + Ctrl + F1 on jo käytössä. Mitään ei muutettu.")
    backup = path.with_name(path.name + ".bak.pikaohje." + datetime.now().strftime("%Y%m%d-%H%M%S-%f"))
    shutil.copy2(path, backup)
    path.write_text(original + ("\n" if original.endswith("\n") else "\n\n") + block)
    return backup


def main():
    try:
        bindings, _, _ = load_bindings()
        script = Path(__file__).resolve().with_name("pikaohje.py")
        command = shlex.join([sys.executable, str(script)])
        backup = install(Path.home() / ".config/hypr/bindings.lua", bindings, command)
        desktop = install_launcher(Path.home(), script, sys.executable)
    except (OSError, RuntimeError, subprocess.SubprocessError) as error:
        print("Virhe: " + str(error), file=sys.stderr)
        return 1
    print("Pikanäppäin: Super + Ctrl + F1")
    print("Varmuuskopio: " + str(backup) if backup else "Pikanäppäin on jo asennettu.")
    print("Sovellusvalikon käynnistin: " + str(desktop))
    print("Varmista asetukset: hyprctl reload ja hyprctl configerrors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
