#!/usr/bin/env bash
set -Eeuo pipefail
upstream=$(realpath "${1:?Pass an isolated Apache Superset 4.1.2 checkout}")
script_dir=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
if [[ $(git -c safe.directory="$upstream" -C "$upstream" rev-parse HEAD) != 72538bda06c0deef2140e0df65bf0a13bcddb16c ]]; then
    echo 'Expected the upstream 4.1.2 commit' >&2
    exit 1
fi
if [[ $(node --version) != v18.19.1 || $(npm --version) != 10.2.4 ]]; then
    echo 'Use Node 18.19.1 and npm 10.2.4 for this build' >&2
    exit 1
fi
python3 "$script_dir/register.py" "$upstream"
cd "$upstream/superset-frontend"
# npm 10 resolves this ranged transitive dependency above the committed lock.
node -e 'const fs = require("node:fs"); const path = "package.json"; const pkg = JSON.parse(fs.readFileSync(path)); pkg.overrides["@types/offscreencanvas"] = "2019.7.0"; fs.writeFileSync(path, JSON.stringify(pkg, null, 2) + "\n");'
PUPPETEER_SKIP_CHROMIUM_DOWNLOAD=true npm ci --legacy-peer-deps --no-audit --no-fund
# Superset 4.1.2's lock records these peers, but legacy peer resolution omits
# them from node_modules. Install them separately so npm does not rewrite the
# locked dependency tree (notably ajv/ajv-keywords required by webpack).
peer_dir=${BLOOMATLAS_PEER_DIR:-$(dirname "$upstream")/bloomatlas-superset-peers}
mkdir -p "$peer_dir"
npm install --prefix "$peer_dir" --no-save --package-lock=false \
    --legacy-peer-deps --no-audit --no-fund \
    @react-spring/web@9.7.3 global-box@1.2.0 currencyformatter.js@1.0.5
cp -a "$peer_dir/node_modules/@react-spring" node_modules/
cp -a "$peer_dir/node_modules/global-box" node_modules/
cp -a "$peer_dir/node_modules/currencyformatter.js" node_modules/
NODE_OPTIONS=--max-old-space-size=${BLOOMATLAS_BUILD_HEAP_MB:-4500} NODE_ENV=production BABEL_ENV=production \
    node node_modules/webpack/bin/webpack.js --mode production --no-devtool --no-optimization-minimize
test -s "$upstream/superset/static/assets/manifest.json"
