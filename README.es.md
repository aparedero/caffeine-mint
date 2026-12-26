# Caffeine Mint

<p align="center">
  <img src="icon.svg" alt="Caffeine Mint" width="160">
</p>

Icono de bandeja que evita que Cinnamon y GNOME suspendan o bloqueen el equipo
por inactividad.

[English](README.md)

## Instalar

Descarga `caffeine-mint` de la [última versión][release] y ejecuta:

    sudo install -m 755 caffeine-mint /usr/local/bin/

Linux Mint ya trae todo lo necesario. En GNOME, instala
`gir1.2-ayatanaappindicator3-0.1` y activa la extensión AppIndicator (Ubuntu ya
la incluye).

## Usar

    caffeine-mint          # arranca y mantiene el equipo activo
    caffeine-mint --off    # arranca desactivado
    caffeine-mint --quit

Cafetera llena: activo. Cafetera vacía: inactivo. En Cinnamon, el clic izquierdo
activa o desactiva y el derecho abre el menú. En GNOME, cualquier clic abre el
menú, que también permite activarlo durante un tiempo.

Si ya está abierto, `--on` y `--off` cambian su estado.

La interfaz sigue el idioma del sistema: español o inglés. Para forzar uno:

    LANGUAGE=es caffeine-mint

Cerrar la tapa y suspender o bloquear a mano siguen funcionando.

## Licencia

[MIT](LICENSE)

[release]: https://github.com/aparedero/caffeine-mint/releases/latest
