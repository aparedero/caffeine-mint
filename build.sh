#!/bin/sh
set -eu
umask 022
cd "$(dirname "$0")"

version=$(sed -n 's/^VERSION = "\(.*\)"$/\1/p' caffeine_mint.py)
commit=$(git describe --always --dirty --abbrev=7 --exclude '*')
SOURCE_DATE_EPOCH=$(git log -1 --format=%ct)
export SOURCE_DATE_EPOCH

rm -rf dist
mkdir dist
sed "s/^COMMIT = \"dev\"$/COMMIT = \"$commit\"/" caffeine_mint.py > dist/caffeine-mint
grep -qx "COMMIT = \"$commit\"" dist/caffeine-mint
chmod 755 dist/caffeine-mint

root=$(mktemp -d)
trap 'rm -rf "$root"' EXIT
chmod 755 "$root"
install -D -m 755 dist/caffeine-mint "$root/usr/bin/caffeine-mint"
install -D -m 644 packaging/caffeine-mint.desktop "$root/usr/share/applications/caffeine-mint.desktop"
install -D -m 644 icon.svg "$root/usr/share/icons/hicolor/scalable/apps/caffeine-mint.svg"
install -D -m 644 LICENSE "$root/usr/share/doc/caffeine-mint/copyright"
mkdir "$root/DEBIAN"
sed "s/@VERSION@/$version/" packaging/control > "$root/DEBIAN/control"
# Older Debian releases cannot read Ubuntu's default zstd compression.
dpkg-deb --root-owner-group -Zxz --build "$root" "dist/caffeine-mint_${version}_all.deb"

cd dist
sha256sum caffeine-mint ./*.deb | sed 's| \./| |' > SHA256SUMS
