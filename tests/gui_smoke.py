"""Käynnistä erikseen oikeassa työpöytäistunnossa; lähettää tekstiä ja Escin wtypellä."""
import json
from pathlib import Path
import subprocess
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from pikaohje import create_application
from bindings import matches
from gi.repository import GLib

app = create_application()
checks = []
failure = []


def fail(error):
    failure.append(str(error))
    app.quit()
    return False


def type_query():
    try:
        assert app.window and app.window.get_mapped(), "Ikkuna ei avautunut"
        assert app.visible_count == len(app.bindings) > 0
        checks.append("Ikkuna näkyy ja kaikki sidonnat ladattu")
        subprocess.run(["hyprctl", "dispatch", 'hl.dsp.focus({ window = "class:^fi.tomi.OmarchyPikaohje$" })'],
                       check=True, capture_output=True, timeout=5)
        subprocess.run(["wtype", "kuvakaappaus"], check=True, timeout=5)
        GLib.timeout_add(400, check_query)
    except Exception as error:
        return fail(error)
    return False


def check_query():
    try:
        assert app.search.get_text() == "kuvakaappaus"
        assert 0 < app.visible_count < len(app.bindings)
        assert all(row.get_visible() == matches(binding, "kuvakaappaus") for row, binding in app.rows)
        checks.append(f"Kirjoitettu haku suodatti {app.visible_count}/{len(app.bindings)} riviä")
        subprocess.run(["wtype", "-k", "Return"], check=True, timeout=5)
        GLib.timeout_add(200, check_enter)
    except Exception as error:
        return fail(error)
    return False


def check_enter():
    try:
        assert app.window.get_mapped(), "Enter sulki ikkunan"
        checks.append("Enter ei suorita valittua toimintoa")
        subprocess.run(["wtype", "-k", "Escape"], check=True, timeout=5)
    except Exception as error:
        return fail(error)
    return False


def timeout():
    return fail("Käyttöliittymätestin 15 sekunnin aikaraja ylittyi")


GLib.timeout_add(1000, type_query)
GLib.timeout_add(15000, timeout)
app.run([sys.argv[0]])
if not failure and len(checks) == 3:
    checks.append("Esc sulki ikkunan ja sovellus päättyi")
else:
    failure.append("Kaikki käyttöliittymätarkistukset eivät valmistuneet")
print(json.dumps({"checks": checks, "errors": failure}, ensure_ascii=False, indent=2))
sys.exit(1 if failure else 0)
