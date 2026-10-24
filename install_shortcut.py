#!/usr/bin/env python3
"""Lisää vapaa Super + Ctrl + F1 käyttäjän bindings.lua-tiedostoon varmuuskopioiden."""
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
    except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
        print("Virhe: " + str(error), file=sys.stderr)
        return 1
    print("Pikanäppäin: Super + Ctrl + F1")
    print("Varmuuskopio: " + str(backup) if backup else "Pikanäppäin on jo asennettu.")
    print("Varmista asetukset: hyprctl reload ja hyprctl configerrors")
    return 0


if __name__ == "__main__":
    sys.exit(main())
