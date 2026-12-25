#!/bin/bash
# Linux only: Remotion packages in ./app and the headless Chrome that captures full pictures. (Normal Chrome scrambles about half of the pictures here.)
[ "$(uname)" = Darwin ] && { echo "Linux only. On a Mac run npm install with the package.json in this folder."; exit 1; }
set -e; H="$(cd "$(dirname "$0")" && pwd)"; mkdir -p app ~/chs; cp "$H/package.json" app/; (cd app && npm install --no-audit --no-fund --silent) &
V=$(google-chrome --version | grep -o '[0-9.]*' | head -1); D=~/chs/chrome-headless-shell-linux64; [ -x $D/chrome-headless-shell ] || { curl -sf -o ~/chs/c.zip https://storage.googleapis.com/chrome-for-testing-public/$V/linux64/chrome-headless-shell-linux64.zip; unzip -qo ~/chs/c.zip -d ~/chs; }
wait; echo "ready: export SHELL_CHROME=$D/chrome-headless-shell"
