#!/bin/sh
set -eu
cd "$(dirname "$0")"

commit=$(git describe --always --dirty --abbrev=7 --exclude '*')
mkdir -p dist
sed "s/^COMMIT = \"dev\"$/COMMIT = \"$commit\"/" caffeine_mint.py > dist/caffeine-mint
grep -qx "COMMIT = \"$commit\"" dist/caffeine-mint
chmod 755 dist/caffeine-mint
cd dist
sha256sum caffeine-mint > SHA256SUMS
