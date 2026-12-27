# Caffeine Mint

<p align="center">
  <img src="icon.svg" alt="Caffeine Mint" width="160">
</p>

Icono de bandeja para Cinnamon y GNOME. Mientras está activado, el equipo no se
suspende ni bloquea la pantalla por inactividad ni al cerrar la tapa.

[English](README.md)

## Instalación

Descarga el `.deb` de la [última versión][release] y ábrelo, o instálalo desde un
terminal:

    sudo apt install ./caffeine-mint_*_all.deb

Para que se abra al iniciar sesión, añádelo a «Aplicaciones al inicio».

GNOME necesita la extensión AppIndicator, que Ubuntu ya incluye.

Con cada versión se publica también un script, `caffeine-mint`, que funciona sin
instalar nada. En GNOME necesita el paquete `gir1.2-ayatanaappindicator3-0.1`.

## Uso

Caffeine Mint se activa al abrirlo. Cuando está desactivado, la cafetera de la
bandeja aparece vacía.

En Cinnamon, haz clic izquierdo en el icono para activarlo o desactivarlo, y clic
derecho para abrir el menú. En GNOME, los dos botones abren el menú.

Con «Mantener activo durante», en el menú, se desactiva solo al cabo de un tiempo.

### Tapa del portátil

El portátil sigue encendido con la tapa cerrada. Desactiva Caffeine Mint antes de
guardarlo en una mochila, porque podría sobrecalentarse.

Si prefieres que se suspenda al cerrar la tapa, desmarca «Seguir activo con la tapa
cerrada» en el menú o ábrelo con `--no-lid`. La opción del menú vuelve a estar
marcada la próxima vez que se abre Caffeine Mint.

En Cinnamon, ignorar la tapa cambia a «No hacer nada» la acción de la tapa en la
configuración de energía. El ajuste anterior vuelve al desactivar Caffeine Mint o
salir. Si se va la luz, abre de nuevo Caffeine Mint para recuperarlo.

### Línea de órdenes

    caffeine-mint             # abrir y activar
    caffeine-mint --no-lid    # lo mismo, pero suspender al cerrar la tapa
    caffeine-mint --off       # abrir desactivado
    caffeine-mint --quit      # salir

Si Caffeine Mint ya está abierto, `--lid`, `--no-lid` y `--off` cambian su estado.

Está en español e inglés, y usa el idioma del sistema. Para cambiarlo:

    LANGUAGE=en caffeine-mint

## Desarrollo

    ./caffeine_mint.py
    GVFS_DISABLE_FUSE=1 dbus-run-session -- xvfb-run -a python3 -m unittest discover -s tests

## Licencia

[MIT](LICENSE)

[release]: https://github.com/aparedero/caffeine-mint/releases/latest
