#!/usr/bin/env python3
"""Omarchyn suomenkielinen, vain tietoa näyttävä pikanäppäinohje."""
import argparse
import json
from pathlib import Path
import subprocess
import sys

from bindings import load_bindings, load_theme, matches


def create_application():
    import gi
    gi.require_version("Gtk", "4.0")
    gi.require_version("Gdk", "4.0")
    from gi.repository import Gdk, Gio, Gtk, Pango
    Gtk.Window.set_default_icon_name("fi.tomi.OmarchyPikaohje")

    class Pikaohje(Gtk.Application):
        def __init__(self):
            super().__init__(application_id="fi.tomi.OmarchyPikaohje",
                             flags=Gio.ApplicationFlags.DEFAULT_FLAGS)
            self.window = None
            self.rows = []
            self.bindings = []
            self.visible_count = 0
            self.css = Gtk.CssProvider()

        def do_activate(self):
            if self.window:
                self.window.present()
                self.search.grab_focus()
                return
            self.window = Gtk.ApplicationWindow(application=self, title="Omarchy-pikaohje")
            self.window.set_default_size(980, 720)
            self.window.add_css_class("pikaohje")
            header = Gtk.HeaderBar()
            header.set_title_widget(Gtk.Label(label="OMARCHY  /  PIKAOHJE"))
            self.window.set_titlebar(header)
            content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=16)
            for side in ("top", "bottom", "start", "end"):
                getattr(content, "set_margin_" + side)(24)
            self.window.set_child(content)
            title = Gtk.Label(label="Pikanäppäimet", xalign=0)
            title.add_css_class("title")
            content.append(title)
            subtitle = Gtk.Label(label="Löydä oikea yhdistelmä. Kokeile hakua: kuvakaappaus, ääni tai työtila.", xalign=0)
            subtitle.set_wrap(True)
            subtitle.add_css_class("muted")
            content.append(subtitle)
            self.search = Gtk.SearchEntry(placeholder_text="Hae toimintoa tai näppäinyhdistelmää…")
            self.search.set_hexpand(True)
            self.search.connect("changed", self.update_filter)
            self.search.connect("stop-search", lambda *_: self.window.close())
            content.append(self.search)
            info = Gtk.Box(spacing=12)
            self.counter = Gtk.Label(xalign=0, hexpand=True)
            self.counter.add_css_class("muted")
            info.append(self.counter)
            reload_button = Gtk.Button(label="Päivitä")
            reload_button.set_tooltip_text("Lue nykyiset näppäinasetukset ja teema uudelleen")
            reload_button.connect("clicked", self.refresh)
            info.append(reload_button)
            content.append(info)
            self.listbox = Gtk.ListBox(selection_mode=Gtk.SelectionMode.NONE)
            self.listbox.add_css_class("bindings")
            scroll = Gtk.ScrolledWindow(vexpand=True, hexpand=True)
            scroll.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
            scroll.set_child(self.listbox)
            content.append(scroll)
            self.message = Gtk.Label(xalign=0, wrap=True)
            self.message.add_css_class("muted")
            content.append(self.message)
            footer = Gtk.Label(label="Super = Windows / ⌘  ·  Esc sulkee  ·  Tämä ohje ei suorita toimintoja", xalign=0, wrap=True)
            footer.add_css_class("muted")
            content.append(footer)
            keys = Gtk.EventControllerKey()
            keys.set_propagation_phase(Gtk.PropagationPhase.CAPTURE)
            keys.connect("key-pressed", self.on_key)
            self.window.add_controller(keys)
            self.refresh()
            self.window.present()
            self.search.grab_focus()

        def on_key(self, _controller, keyval, _keycode, _state):
            if keyval == Gdk.KEY_Escape:
                self.window.close()
                return True
            return False

        def apply_theme(self):
            c, self.theme_name = load_theme()
            css = f"""
                window.pikaohje, .pikaohje headerbar {{ background: {c['background']}; color: {c['foreground']}; }}
                .pikaohje .title {{ font-size: 30px; font-weight: 700; }}
                .pikaohje .muted {{ color: {c['light_foreground']}; font-size: 13px; }}
                .pikaohje entry {{ background: {c['lighter_background']}; color: {c['foreground']};
                    border: 1px solid {c['accent']}; border-radius: 10px; padding: 12px; }}
                .pikaohje button {{ background: {c['lighter_background']}; color: {c['foreground']}; border-radius: 8px; }}
                .pikaohje .bindings {{ background: {c['background']}; color: {c['foreground']}; }}
                .pikaohje .bindings row {{ border-bottom: 1px solid {c['lighter_background']}; padding: 14px 8px; }}
                .pikaohje .shortcut {{ color: {c['accent']}; font-family: monospace; font-size: 13px; font-weight: 700; }}
                .pikaohje .action {{ font-size: 15px; font-weight: 600; }}
            """
            self.css.load_from_data(css.encode())
            Gtk.StyleContext.add_provider_for_display(Gdk.Display.get_default(), self.css,
                                                     Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)

        def refresh(self, *_args):
            self.apply_theme()
            try:
                bindings, sources, warnings = load_bindings()
            except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
                self.message.set_text("Lukeminen epäonnistui: " + str(error))
                return
            self.bindings = bindings
            self.source_count = len(sources)
            for row, _binding in self.rows:
                self.listbox.remove(row)
            self.rows = []
            for binding in self.bindings:
                row = Gtk.ListBoxRow(activatable=False, selectable=False)
                box = Gtk.Box(spacing=24)
                shortcut = Gtk.Label(label=binding.keys, xalign=0, width_chars=28)
                shortcut.set_wrap(True)
                shortcut.set_wrap_mode(Pango.WrapMode.WORD_CHAR)
                shortcut.add_css_class("shortcut")
                box.append(shortcut)
                details = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5, hexpand=True)
                action = Gtk.Label(label=binding.description, xalign=0, wrap=True)
                action.add_css_class("action")
                details.append(action)
                if "/.config/hypr/" in binding.source:
                    origin = "Oma asetus · " + Path(binding.source).name
                elif "/usr/share/omarchy/" in binding.source:
                    origin = "Omarchyn oletus · " + Path(binding.source).name
                else:
                    origin = binding.source.replace(str(Path.home()), "~")
                if binding.context:
                    origin += " · " + binding.context
                source = Gtk.Label(label=origin, xalign=0, wrap=True)
                source.add_css_class("muted")
                details.append(source)
                row.set_tooltip_text(binding.original + "\n" + binding.source)
                box.append(details)
                row.set_child(box)
                self.listbox.append(row)
                self.rows.append((row, binding))
            self.warnings = warnings
            self.update_filter()

        def update_filter(self, *_args):
            query = self.search.get_text()
            count = 0
            for row, binding in self.rows:
                visible = matches(binding, query)
                row.set_visible(visible)
                count += int(visible)
            self.visible_count = count
            total = len(self.bindings)
            self.counter.set_text(f"{count} / {total} yhdistelmää  ·  Teema: {getattr(self, 'theme_name', 'Omarchy')}")
            if not count and total:
                self.message.set_text("Ei osumia. Kokeile lyhyempää hakua tai toista sanaa.")
            elif hasattr(self, "source_count"):
                warning = " · ".join(getattr(self, "warnings", []))
                self.message.set_text(warning or f"Aktiiviset sidonnat Hyprlandista · {self.source_count} asetustiedostoa luettu")

    return Pikaohje()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--list", action="store_true", help="Näytä ohje päätteessä ilman ikkunaa")
    parser.add_argument("--json", action="store_true", help="Näytä aktiiviset sidonnat JSON-muodossa")
    parser.add_argument("--query", default="", help="Rajaa päätetulostetta hakusanalla")
    args = parser.parse_args()
    if args.list or args.json:
        try:
            bindings, sources, warnings = load_bindings()
        except (OSError, RuntimeError, subprocess.TimeoutExpired) as error:
            print("Virhe: " + str(error), file=sys.stderr)
            return 1
        selected = [binding for binding in bindings if matches(binding, args.query)]
        if args.json:
            print(json.dumps({"bindings": [b.to_dict() for b in selected], "sources": sources,
                              "warnings": warnings}, ensure_ascii=False, indent=2))
        else:
            for binding in selected:
                print(f"{binding.keys:35} {binding.description}")
            print(f"\n{len(selected)} / {len(bindings)} yhdistelmää")
            for warning in warnings:
                print(warning, file=sys.stderr)
        return 0
    try:
        app = create_application()
    except (ImportError, ValueError) as error:
        print("GTK 4 / PyGObject puuttuu: " + str(error), file=sys.stderr)
        return 1
    return app.run([sys.argv[0]])


if __name__ == "__main__":
    sys.exit(main())
