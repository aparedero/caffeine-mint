# Caffeine Mint

<p align="center">
  <img src="icon.svg" alt="Caffeine Mint" width="160">
</p>

Icono de bandeja que evita que Cinnamon y GNOME suspendan o bloqueen el equipo
por inactividad.

[English](README.md)

## Instalar

Descarga el `.deb` de la [última versión][release] y ábrelo, o ejecuta:

    sudo apt install ./caffeine-mint_*_all.deb

Añade Caffeine Mint al menú de aplicaciones. Para que arranque con la sesión,
añádelo en «Aplicaciones al inicio». GNOME necesita además la extensión
AppIndicator (Ubuntu ya la incluye).

Para usarlo sin instalar, descarga `caffeine-mint` y dale permiso de ejecución.
Linux Mint ya trae todo lo necesario; en GNOME, instala
`gir1.2-ayatanaappindicator3-0.1`.

## Usar

    caffeine-mint          # arranca y mantiene el equipo activo
    caffeine-mint --lid    # también con la tapa cerrada
    caffeine-mint --off    # arranca desactivado
    caffeine-mint --quit

Cafetera llena: activo. Cafetera vacía: inactivo. En Cinnamon, el clic izquierdo
activa o desactiva y el derecho abre el menú. En GNOME, cualquier clic abre el
menú, que también permite activarlo durante el tiempo que elijas, hasta un día.

Si ya está abierto, `--on`, `--lid` y `--off` cambian su estado.

La interfaz sigue el idioma del sistema: español o inglés. Para forzar uno:

    LANGUAGE=es caffeine-mint

Suspender o bloquear a mano sigue funcionando, y cerrar la tapa también, salvo
que elijas «Seguir activo con la tapa cerrada» en el menú. Al salir se olvida
esa elección. **No guardes el portátil en una mochila con ella activada**: sigue
encendido, se calienta y gasta batería.

Cinnamon no ofrece otra forma de ignorar la tapa, así que mientras tanto su
ajuste aparece como «No hacer nada». Caffeine Mint recupera el tuyo al
desactivarse o cerrarse, o la próxima vez que arranque si hubo un corte de luz.

## Licencia

[MIT](LICENSE)

[release]: https://github.com/aparedero/caffeine-mint/releases/latest
