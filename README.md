# Caffeine Mint

<p align="center">
  <img src="icon.svg" alt="Caffeine Mint" width="160">
</p>

Tray icon for Cinnamon and GNOME. While it is on, the computer does not suspend
or lock the screen when idle.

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

Closing the lid suspends the laptop as usual. To avoid that, select "Stay awake
with the lid closed" in the menu. You have to select it again each time you open
Caffeine Mint. Turn it off before you put the laptop in a bag, or it may overheat.

On Cinnamon, this changes the lid action in Power Management to "Do nothing". Your
previous setting comes back when you turn Caffeine Mint off or quit. After a power
cut, open Caffeine Mint again to restore it.

### Command line

    caffeine-mint          # open and turn on
    caffeine-mint --lid    # same, and ignore the lid
    caffeine-mint --off    # open turned off
    caffeine-mint --quit

If Caffeine Mint is already open, `--lid` and `--off` change its state.

It is available in English and Spanish, and uses the system language. To change it:

    LANGUAGE=es caffeine-mint

## Development

    ./caffeine_mint.py
    GVFS_DISABLE_FUSE=1 dbus-run-session -- xvfb-run -a python3 -m unittest discover -s tests

## License

[MIT](LICENSE)

[release]: https://github.com/aparedero/caffeine-mint/releases/latest
