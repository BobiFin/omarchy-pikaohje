"""Lue aktiiviset Hyprland-sidonnat ja asetusten lähdetiedot suorittamatta Luaa."""
from dataclasses import asdict, dataclass
import ast
import os
from pathlib import Path
import re
import subprocess
import unicodedata

from translations import translate

MODIFIERS = {"SHIFT": 1, "CAPS": 2, "CTRL": 4, "CONTROL": 4, "ALT": 8,
             "MOD2": 16, "MOD3": 32, "SUPER": 64, "LOGO": 64, "MOD5": 128}
KEY_NAMES = {"RETURN": "Enter", "SPACE": "Välilyönti", "ESCAPE": "Esc",
             "LEFT": "←", "RIGHT": "→", "UP": "↑", "DOWN": "↓", "TAB": "Tab",
             "BACKSPACE": "Askelpalautin", "DELETE": "Delete", "PRINT": "Print",
             "COMMA": ",", "PERIOD": ".", "SLASH": "/", "MINUS": "−", "EQUAL": "=",
             "MOUSE:272": "Hiiri vasen", "MOUSE:273": "Hiiri oikea",
             "MOUSE_DOWN": "Rulla alas", "MOUSE_UP": "Rulla ylös"}
LITERAL = r'''(?:"(?:\\.|[^"\\])*"|'(?:\\.|[^'\\])*')'''
TOKENS = re.compile(LITERAL + r"|--\[(=*)\[.*?\]\1\]|--[^\n]*", re.S)
BIND = re.compile(r"\bo\.(?:bind|bind_toggle)\s*\(\s*(" + LITERAL + r")\s*,\s*(" + LITERAL + r"|nil)\s*,")


def normal_key(key):
    return key.rsplit(" + ", 1)[-1].strip().upper()


def split_combo(combo):
    parts = [part.strip().upper() for part in combo.split(" + ")]
    mask = 0
    for part in parts[:-1]:
        mask |= MODIFIERS.get(part, 0)
    return mask, parts[-1]


def display_combo(mask, key):
    parts = [name for name, bit in (("Super", 64), ("Ctrl", 4), ("Alt", 8),
                                    ("Shift", 1), ("Caps", 2), ("Mod2", 16),
                                    ("Mod3", 32), ("Mod5", 128)) if mask & bit]
    key = normal_key(key)
    # Hyprlandin code:-arvot ovat XKB-koodeja, eivät evdev-koodeja.
    if key.startswith("CODE:") and key[5:].isdigit() and 10 <= int(key[5:]) <= 19:
        key = str((int(key[5:]) - 9) % 10)
    parts.append(KEY_NAMES.get(key, key))
    return " + ".join(parts)


@dataclass(frozen=True)
class Binding:
    keys: str
    description: str
    original: str
    source: str
    context: str
    mask: int
    key: str

    def to_dict(self):
        return asdict(self)


def parse_runtime(text):
    records = []
    current = None
    for line in text.splitlines():
        if re.fullmatch(r"bind[a-z]*", line.strip()):
            current = {"flags": line.strip()[4:]}
            records.append(current)
        elif current is not None and line.startswith("\t") and ": " in line:
            key, value = line.lstrip().split(": ", 1)
            current[key] = value.strip()
    return records


def source_index(paths):
    """Indeksoi kirjaimelliset o.bind-kutsut vain lähdeviitteitä varten.

    Varsinainen voimassaolo ja dynaamiset Lua-sidonnat tulevat Hyprlandilta.
    Lähdetekstin koodia ei koskaan suoriteta.
    """
    index, loaded, warnings = [], [], []
    for path in paths:
        path = Path(path)
        try:
            text = path.read_text()
        except OSError:
            warnings.append(f"Asetustiedostoa ei voi lukea: {path}")
            continue
        loaded.append(str(path))
        text = TOKENS.sub(lambda m: "\n" * m[0].count("\n") if m[0].startswith("--") else m[0], text)
        for match in BIND.finditer(text):
            try:
                combo = ast.literal_eval(match[1])
                desc = None if match[2] == "nil" else ast.literal_eval(match[2])
                mask, key = split_combo(combo)
            except (ValueError, SyntaxError):
                continue
            line = text.count("\n", 0, match.start()) + 1
            index.append((mask, key, desc, f"{path}:{line}"))
    return index, loaded, warnings


def config_paths(home=None, omarchy=None):
    home = home or Path.home()
    omarchy = omarchy or Path(os.environ.get("OMARCHY_PATH", "/usr/share/omarchy"))
    # Oletukset ensin, käyttäjän lähdeviitteet viimeiseksi.
    paths = sorted((omarchy / "default/hypr").rglob("*.lua"))
    paths += sorted((home / ".local/state/omarchy/current/theme").glob("*.lua"))
    paths += sorted((home / ".config/hypr").rglob("*.lua"))
    return paths


def build_bindings(text, index):
    result = []
    for record in parse_runtime(text):
        try:
            mask = int(record.get("modmask", "0"))
        except ValueError:
            continue
        key = normal_key(record.get("key", ""))
        if not key and record.get("keycode", "0") != "0":
            key = "CODE:" + record["keycode"]
        if not key:
            continue
        original = record.get("description", "")
        source = "Hyprland · aktiivinen sidonta"
        for source_mask, source_key, desc, location in reversed(index):
            if (source_mask, source_key) == (mask, key) and (desc == original or (desc is None and not original)):
                source = location
                break
        description = translate(original)
        if not original:
            if key.startswith("SWITCH:ON:"):
                description = "Kannettavan kannen sulkemistoiminto"
            elif key.startswith("SWITCH:OFF:"):
                description = "Kannettavan kannen avaamistoiminto"
            else:
                description = "Oma toiminto · kuvaus puuttuu asetuksista"
        contexts = []
        if record.get("submap"):
            contexts.append("Alitila: " + record["submap"])
        flags = record.get("flags", "")
        if "r" in flags:
            contexts.append("vapautettaessa")
        if "e" in flags:
            contexts.append("toistuu pidettäessä")
        if "m" in flags:
            contexts.append("hiirellä")
        if "l" in flags:
            contexts.append("toimii myös lukittuna")
        result.append(Binding(display_combo(mask, key), description, original, source,
                              " · ".join(contexts), mask, key))
    return sorted(set(result), key=lambda b: (b.description.casefold(), b.keys, b.context))


def normalize(text):
    return "".join(c for c in unicodedata.normalize("NFKD", text.casefold())
                   if not unicodedata.combining(c))


def matches(binding, query):
    haystack = normalize(" ".join((binding.keys, binding.key, binding.description,
                                   binding.original, binding.source, binding.context)))
    return all(word in haystack for word in normalize(query).split())


def load_bindings():
    process = subprocess.run(["hyprctl", "binds"], capture_output=True, text=True, timeout=5)
    if process.returncode:
        raise RuntimeError("Hyprlandin sidontoja ei voi lukea. Käynnistä ohjelma Hyprland-istunnossa.")
    index, sources, warnings = source_index(config_paths())
    bindings = build_bindings(process.stdout, index)
    if not bindings:
        raise RuntimeError("Hyprland ei palauttanut yhtään näppäinsidontaa.")
    return bindings, sources, warnings


def load_theme(home=None):
    home = home or Path.home()
    base = home / ".local/state/omarchy/current"
    colors = dict(background="#101820", foreground="#f0f0e8", accent="#b8d4a0",
                  lighter_background="#1c2830", selection="#304038", light_foreground="#b0b8b0")
    try:
        text = (base / "theme/colors.toml").read_text()
        for key, value in re.findall(r'^([a-z_]+)\s*=\s*"(#[0-9a-fA-F]{6})"', text, re.M):
            if key in colors:
                colors[key] = value
        name = (base / "theme.name").read_text().strip()
    except OSError:
        name = "Omarchy"
    return colors, name
