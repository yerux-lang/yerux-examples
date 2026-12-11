#!/usr/bin/env python3
"""GTK 3 shell for the shop's native Yonder catalogue and checkout."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import subprocess

import gi

gi.require_version("Gtk", "3.0")
gi.require_version("GdkPixbuf", "2.0")
from gi.repository import GdkPixbuf, GLib, Gtk


def frame(binary, port, product=None):
    command = ["catalog", str(port)] if product is None else ["buy", str(port), str(product)]
    return subprocess.run([binary, *command, "--svg"], capture_output=True,
                          check=True, timeout=8).stdout


def image(data):
    loader = GdkPixbuf.PixbufLoader.new_with_type("svg")
    loader.write(data)
    loader.close()
    return loader.get_pixbuf()


def desktop(binary, port):
    window = Gtk.Window(title="Stationery shop")
    window.connect("destroy", Gtk.main_quit)
    window.set_border_width(12)
    window.set_default_size(600, 240)

    content = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    window.add(content)
    canvas = Gtk.Image()
    scroll = Gtk.ScrolledWindow()
    scroll.add(canvas)
    content.pack_start(scroll, True, True, 0)

    controls = Gtk.Box(spacing=8)
    content.pack_start(controls, False, False, 0)
    controls.pack_start(Gtk.Label(label="Product ID"), False, False, 0)
    product = Gtk.SpinButton.new_with_range(1, 2**31 - 1, 1)
    controls.pack_start(product, False, False, 0)
    refresh = Gtk.Button(label="Refresh")
    buy = Gtk.Button(label="Buy one")
    controls.pack_start(refresh, False, False, 0)
    controls.pack_start(buy, False, False, 0)
    status = Gtk.Label(xalign=0)
    status.set_line_wrap(True)
    content.pack_start(status, False, False, 0)

    def display(future):
        try:
            canvas.set_from_pixbuf(image(future.result()))
            status.set_text("")
        except subprocess.CalledProcessError as error:
            status.set_text(error.stderr.decode(errors="replace").strip() or "Shop request failed")
        except (GLib.Error, OSError, subprocess.TimeoutExpired) as error:
            status.set_text(str(error))
        controls.set_sensitive(True)
        return False

    with ThreadPoolExecutor(max_workers=1) as jobs:
        def load(selection=None):
            controls.set_sensitive(False)
            status.set_text("Contacting the shop…")
            jobs.submit(frame, binary, port, selection).add_done_callback(
                lambda result: GLib.idle_add(display, result)
            )

        refresh.connect("clicked", lambda _: load())
        buy.connect("clicked", lambda _: load(product.get_value_as_int()))
        window.show_all()
        load()
        Gtk.main()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("binary", help="path to the compiled shop executable")
    parser.add_argument("port", type=int, help="local port of the shop server")
    parser.add_argument("--smoke", action="store_true", help=argparse.SUPPRESS)
    args = parser.parse_args()
    if args.smoke:
        # Decode the actual Yonder SVG used by the GTK canvas.
        pixbuf = image(frame(args.binary, args.port))
        assert pixbuf.get_width() > 0 and pixbuf.get_height() > 0
    else:
        desktop(args.binary, args.port)


if __name__ == "__main__":
    main()
