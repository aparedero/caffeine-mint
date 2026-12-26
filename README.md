# Caffeine Mint

<p align="center">
  <img src="icon.svg" alt="Caffeine Mint" width="160">
</p>

A tray icon that stops Cinnamon and GNOME from suspending or locking the computer
when it is idle.

[Español](README.es.md)

## Install

Download the `.deb` from the [latest release][release] and open it, or:

    sudo apt install ./caffeine-mint_*_all.deb

It adds Caffeine Mint to the applications menu. To start it with your session,
add it in Startup Applications. GNOME also needs the AppIndicator extension
(Ubuntu ships with it).

To run it without installing, download `caffeine-mint` instead and make it
executable. Linux Mint already has everything it needs; on GNOME, install
`gir1.2-ayatanaappindicator3-0.1`.

## Use

    caffeine-mint          # start and keep the computer awake
    caffeine-mint --off    # start switched off
    caffeine-mint --quit

A full coffee pot means on, an empty one means off. On Cinnamon, left-click to
switch and right-click for the menu. On GNOME, any click opens the menu. The
menu can also keep the computer awake for a set time.

With an instance already running, `--on` and `--off` switch it.

The interface follows the system language: Spanish or English. To force one:

    LANGUAGE=es caffeine-mint

Closing the lid, suspending and locking by hand still work.

## Develop

    ./caffeine_mint.py
    GVFS_DISABLE_FUSE=1 dbus-run-session -- xvfb-run -a python3 -m unittest discover -s tests

## License

[MIT](LICENSE)

[release]: https://github.com/aparedero/caffeine-mint/releases/latest
