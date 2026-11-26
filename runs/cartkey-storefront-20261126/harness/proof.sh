#!/usr/bin/env bash
set -euo pipefail
HARNESS=$(cd "$(dirname "$0")" && pwd)
cd "$HARNESS/.."
proof_dir=$(realpath "$3")
chrome_dir=$(realpath "${CARTKEY_CHROMIUM_DIR:?Set the Chromium headless-shell directory}")
timeout 36 sudo -n /usr/bin/bwrap --unshare-net --unshare-pid --unshare-ipc --unshare-uts --die-with-parent --new-session --clearenv \
  --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib64 /lib64 \
  --proc /proc --dev /dev --perms 1777 --tmpfs /tmp --dir /etc --ro-bind /etc/fonts /etc/fonts \
  --ro-bind "$(realpath "${CARTKEY_NODE:-$(command -v node)}")" /agent-node \
  --ro-bind "$(realpath "${CARTKEY_PLAYWRIGHT:?Set the playwright-core package directory}")" /playwright \
  --ro-bind "$chrome_dir" /chromium --ro-bind "$HARNESS/browser.cjs" /browser.cjs \
  --ro-bind "$PWD/site" /site --bind "$proof_dir" /proof --chdir /site \
  --setenv PATH /usr/bin:/bin --setenv HOME /tmp --setenv LIBGL_ALWAYS_SOFTWARE 1 -- \
  /usr/bin/setpriv --reuid="$(id -u)" --regid="$(id -g)" --clear-groups --no-new-privs \
  /agent-node /browser.cjs "$1" "$2"
