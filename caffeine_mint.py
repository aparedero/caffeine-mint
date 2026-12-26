#!/usr/bin/python3
# Copyright (c) 2026 Alejandro Paredero
# SPDX-License-Identifier: MIT
"""Tray icon that keeps the computer awake and unlocked on Cinnamon and GNOME."""
import os
import signal
import sys

import gi

gi.require_version("GdkPixbuf", "2.0")
gi.require_version("Gtk", "3.0")
from gi.repository import GdkPixbuf, Gio, GLib, Gtk

VERSION = "0.3.0"
COMMIT = "dev"
APP_ID = "io.github.aparedero.CaffeineMint"
PROFILE = "github.com/aparedero"
REPO = f"{PROFILE}/caffeine-mint"

ICON_DIR = os.path.join(GLib.get_user_runtime_dir(), "caffeine-mint")
ICON = """<svg xmlns="http://www.w3.org/2000/svg" width="24" height="24" viewBox="0 0 24 24">
  <g fill="{fill}" stroke="{stroke}" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round">
    <path d="M2.5 6.5H16L14 12.2H6.5z"/>
    <path d="M6.5 15H14L16 22H4.5z"/>
    <path d="M5.5 6.5L10.2 4L15 6.5M10.2 4V2M16 7.5H20.5V14.5" fill="none"/>
  </g>
</svg>
"""
# Cinnamon does not load "-symbolic" icons from a path, so these are plain colour icons.
ICONS = {
    "caffeine-mint-on": ICON.format(stroke="#f0a030", fill="#f0a030"),
    "caffeine-mint-off": ICON.format(stroke="#a0a0a0", fill="none"),
}

DURATIONS = {"30 minutes": 30, "1 hour": 60, "2 hours": 120, "4 hours": 240}

SPANISH = {
    "Keep awake": "Mantener activo",
    "Keep awake for": "Mantener activo durante",
    "30 minutes": "30 minutos",
    "1 hour": "1 hora",
    "2 hours": "2 horas",
    "4 hours": "4 horas",
    "About": "Acerca de",
    "Quit": "Salir",
    "On": "Activo",
    "On until {}": "Activo hasta las {}",
    "Off": "Inactivo",
    "The session manager refused the request": "El gestor de sesión ha rechazado la petición",
    "Keeps the computer awake and unlocked": "Mantiene el equipo encendido y sin bloquear",
    "Keep the computer awake (default)": "Mantener el equipo activo (por defecto)",
    "Start switched off, or switch off the running instance":
        "Arrancar desactivado, o desactivar la instancia abierta",
    "Close the running instance": "Cerrar la instancia abierta",
    "Show the version": "Mostrar la versión",
    "Install gir1.2-xapp-1.0 or gir1.2-ayatanaappindicator3-0.1":
        "Instala gir1.2-xapp-1.0 o gir1.2-ayatanaappindicator3-0.1",
}


def language():
    for name in GLib.get_language_names():
        if name[:2] in ("en", "es"):
            return name[:2]
    return "en"


def _(text):
    return SPANISH[text] if language() == "es" else text


def full_version():
    return f"{VERSION} ({COMMIT})"


def icon_path(name):
    return os.path.join(ICON_DIR, f"{name}.svg")


def write_icons():
    os.makedirs(ICON_DIR, exist_ok=True)
    for name, svg in ICONS.items():
        with open(icon_path(name), "w", encoding="utf-8") as file:
            file.write(svg)


class XAppTray:
    def __init__(self, menu, on_click):
        gi.require_version("XApp", "1.0")
        from gi.repository import XApp

        self.icon = XApp.StatusIcon()
        self.icon.set_name("caffeine-mint")
        self.icon.set_secondary_menu(menu)
        self.icon.connect("activate", self.on_activate, on_click)

    def on_activate(self, _icon, button, _time, on_click):
        if button == 1:
            on_click()

    def update(self, icon, text):
        self.icon.set_icon_name(icon_path(icon))
        self.icon.set_tooltip_text(text)


class IndicatorTray:
    """GNOME's AppIndicator extension only opens the menu; it has no click event."""

    def __init__(self, menu, _on_click):
        gi.require_version("AyatanaAppIndicator3", "0.1")
        from gi.repository import AyatanaAppIndicator3 as Indicator

        self.icon = Indicator.Indicator.new_with_path(
            "caffeine-mint", "caffeine-mint-off",
            Indicator.IndicatorCategory.APPLICATION_STATUS, ICON_DIR)
        self.icon.set_status(Indicator.IndicatorStatus.ACTIVE)
        self.icon.set_menu(menu)

    def update(self, icon, text):
        self.icon.set_icon_full(icon, text)
        self.icon.set_title(text)


def create_tray(menu, on_click):
    trays = [XAppTray, IndicatorTray]
    if "GNOME" in os.environ.get("XDG_CURRENT_DESKTOP", ""):
        trays.reverse()
    for tray in trays:
        try:
            return tray(menu, on_click)
        except ValueError:
            continue
    sys.exit(_("Install gir1.2-xapp-1.0 or gir1.2-ayatanaappindicator3-0.1"))


class App(Gtk.Application):
    def __init__(self):
        super().__init__(application_id=APP_ID, flags=Gio.ApplicationFlags.HANDLES_COMMAND_LINE)
        for name, description in (
            ("on", _("Keep the computer awake (default)")),
            ("off", _("Start switched off, or switch off the running instance")),
            ("quit", _("Close the running instance")),
            ("version", _("Show the version")),
        ):
            self.add_main_option(name, 0, GLib.OptionFlags.NONE, GLib.OptionArg.NONE,
                                 description, None)
        self.cookie = 0
        self.timer = 0
        self.about = None

    def do_handle_local_options(self, options):
        if options.contains("version"):
            print(f"Caffeine Mint {full_version()}")
            return 0
        return -1

    def do_startup(self):
        Gtk.Application.do_startup(self)
        write_icons()
        self.tray = create_tray(self.build_menu(), self.toggle)
        self.update(_("Off"))
        self.hold()
        for signum in (signal.SIGINT, signal.SIGTERM):
            GLib.unix_signal_add(GLib.PRIORITY_DEFAULT, signum, self.quit)

    def do_command_line(self, command_line):
        options = command_line.get_options_dict()
        if options.contains("quit"):
            self.quit()
        elif options.contains("off"):
            self.switch_off()
        else:
            self.switch_on()
        return 0

    def do_shutdown(self):
        self.release_inhibitor()
        Gtk.Application.do_shutdown(self)

    def build_menu(self):
        durations = Gtk.Menu()
        for label, minutes in DURATIONS.items():
            self.add_item(durations, _(label), self.switch_on, minutes)

        menu = Gtk.Menu()
        self.check = Gtk.CheckMenuItem(label=_("Keep awake"))
        self.check_handler = self.check.connect("toggled", lambda _item: self.toggle())
        menu.append(self.check)
        menu.append(Gtk.MenuItem(label=_("Keep awake for"), submenu=durations))
        menu.append(Gtk.SeparatorMenuItem())
        self.add_item(menu, _("About"), self.show_about)
        self.add_item(menu, _("Quit"), self.quit)
        menu.show_all()
        return menu

    @staticmethod
    def add_item(menu, label, callback, *args):
        item = Gtk.MenuItem(label=label)
        item.connect("activate", lambda _item: callback(*args))
        menu.append(item)

    def toggle(self):
        if self.cookie:
            self.switch_off()
        else:
            self.switch_on()

    def switch_on(self, minutes=None):
        self.cancel_timer()
        if not self.cookie:
            self.cookie = self.inhibit(
                None,
                Gtk.ApplicationInhibitFlags.SUSPEND | Gtk.ApplicationInhibitFlags.IDLE,
                _("Keeps the computer awake and unlocked"))
        if not self.cookie:
            self.update(_("The session manager refused the request"))
            return
        if minutes is None:
            self.update(_("On"))
            return
        self.timer = GLib.timeout_add_seconds(minutes * 60, self.on_timeout)
        end = GLib.DateTime.new_now_local().add_minutes(minutes)
        self.update(_("On until {}").format(end.format("%H:%M")))

    def switch_off(self):
        self.cancel_timer()
        self.release_inhibitor()
        self.update(_("Off"))

    def release_inhibitor(self):
        if self.cookie:
            self.uninhibit(self.cookie)
            self.cookie = 0

    def cancel_timer(self):
        if self.timer:
            GLib.source_remove(self.timer)
            self.timer = 0

    def on_timeout(self):
        self.timer = 0
        self.switch_off()
        return GLib.SOURCE_REMOVE

    def update(self, status):
        with self.check.handler_block(self.check_handler):
            self.check.set_active(bool(self.cookie))
        icon = "caffeine-mint-on" if self.cookie else "caffeine-mint-off"
        self.tray.update(icon, f"Caffeine Mint: {status}")

    def show_about(self):
        if self.about:
            self.about.present()
            return
        logo = GdkPixbuf.Pixbuf.new_from_file_at_size(icon_path("caffeine-mint-on"), 96, 96)
        self.about = Gtk.AboutDialog(
            program_name="Caffeine Mint",
            version=full_version(),
            comments=_("Keeps the computer awake and unlocked"),
            website=f"https://{REPO}",
            website_label=REPO,
            copyright="© 2026 Alejandro Paredero",
            logo=logo,
            icon=logo)
        profile = Gtk.LinkButton(uri=f"https://{PROFILE}", label="@aparedero", visible=True)
        self.about.get_content_area().pack_end(profile, False, False, 0)
        self.about.connect("response", lambda dialog, _response: dialog.destroy())
        self.about.connect("destroy", self.on_about_destroyed)
        self.about.present()

    def on_about_destroyed(self, _dialog):
        self.about = None


if __name__ == "__main__":
    sys.exit(App().run(sys.argv))
