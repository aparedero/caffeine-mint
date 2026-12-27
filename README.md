# Caffeine Mint

<p align="center">
  <img src="icon.svg" alt="Caffeine Mint" width="160">
</p>

Tray icon for Cinnamon and GNOME. While it is on, the computer does not suspend
or lock the screen when idle or when you close the lid.

[Español](README.es.md)

## Install

Download the `.deb` from the [latest release][release] and open it, or install
it from a terminal:

    sudo apt install ./caffeine-mint_*_all.deb

To open it at login, add it to Startup Applications.

GNOME needs the AppIndicator extension, which Ubuntu already includes.

Releases also include a `caffeine-mint` script that runs without installing. On
GNOME it needs the `gir1.2-ayatanaappindicator3-0.1` package.

## Usage

Caffeine Mint turns on when you open it. The coffee pot in the tray is empty when
it is off.

On Cinnamon, left-click the icon to turn it on or off, and right-click it to open
the menu. On GNOME, both buttons open the menu.

Use "Keep awake for" in the menu to have it turn off after a while.

### Laptop lid

The laptop keeps running with the lid closed. Turn Caffeine Mint off before you put
it in a bag, or it may overheat.

If you want the lid to suspend the laptop as usual, deselect "Stay awake with the
lid closed" in the menu, or open it with `--no-lid`. The menu option is selected
again the next time you open Caffeine Mint.

On Cinnamon, ignoring the lid changes the lid action in Power Management to "Do
nothing". Your previous setting comes back when you turn Caffeine Mint off or
quit. After a power cut, open Caffeine Mint again to restore it.

### Command line

    caffeine-mint             # open and turn on
    caffeine-mint --no-lid    # same, but suspend when the lid is closed
    caffeine-mint --off       # open turned off
    caffeine-mint --quit

If Caffeine Mint is already open, `--lid`, `--no-lid` and `--off` change its state.

It is available in English and Spanish, and uses the system language. To change it:

    LANGUAGE=es caffeine-mint

## Development

    ./caffeine_mint.py
    GVFS_DISABLE_FUSE=1 dbus-run-session -- xvfb-run -a python3 -m unittest discover -s tests

## License

[MIT](LICENSE)

[release]: https://github.com/aparedero/caffeine-mint/releases/latest
