import os

from gi.repository import Gio, GLib

XML = """<node><interface name="org.gnome.SessionManager">
<method name="Inhibit"><arg type="s" direction="in"/><arg type="u" direction="in"/>
<arg type="s" direction="in"/><arg type="u" direction="in"/><arg type="u" direction="out"/></method>
<method name="Uninhibit"><arg type="u" direction="in"/></method>
</interface>
<interface name="org.freedesktop.login1.Manager">
<method name="Inhibit"><arg type="s" direction="in"/><arg type="s" direction="in"/>
<arg type="s" direction="in"/><arg type="s" direction="in"/><arg type="h" direction="out"/></method>
</interface></node>"""


def on_call(_conn, _sender, _path, _iface, method, params, invocation):
    args = params.unpack()
    if method == "Inhibit":
        print("inhibit", args[3], flush=True)
        invocation.return_value(GLib.Variant("(u)", (7,)))
    else:
        print("uninhibit", args[0], flush=True)
        invocation.return_value(None)


def on_inhibit_lid(_conn, _sender, _path, _iface, _method, params, invocation):
    print("lid", *params.unpack()[::3], flush=True)
    lock, held = os.pipe()
    GLib.io_add_watch(lock, GLib.PRIORITY_DEFAULT, GLib.IOCondition.HUP, on_lid_released)
    fds = Gio.UnixFDList.new_from_array([held])
    invocation.return_value_with_unix_fd_list(GLib.Variant("(h)", (0,)), fds)


def on_lid_released(lock, _condition):
    os.close(lock)
    print("lid released", flush=True)
    return GLib.SOURCE_REMOVE


bus = Gio.bus_get_sync(Gio.BusType.SESSION)
session_manager, login_manager = Gio.DBusNodeInfo.new_for_xml(XML).interfaces
bus.register_object("/org/gnome/SessionManager", session_manager, on_call, None, None)
bus.register_object("/org/freedesktop/login1", login_manager, on_inhibit_lid, None, None)
Gio.bus_own_name_on_connection(bus, "org.freedesktop.login1", Gio.BusNameOwnerFlags.NONE, None, None)
Gio.bus_own_name_on_connection(bus, "org.gnome.SessionManager", Gio.BusNameOwnerFlags.NONE,
                               lambda *_: print("ready", flush=True), None)
GLib.MainLoop().run()
