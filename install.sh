#!/usr/bin/env bash
# Install K-OS branding and the K-OS Dracula theme on an Omarchy system.

set -euo pipefail

REPO_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)

"$REPO_DIR/bin/k-os-brand" apply "$@"

if command -v omarchy >/dev/null 2>&1; then
  echo "==> Activating K-OS Dracula theme..."
  omarchy theme set "K-OS Dracula"
  if command -v omarchy-icons-set >/dev/null 2>&1 \
    && [[ -d "${OMARCHY_PATH:-/usr/share/omarchy}/icons/arcade" || -d "$HOME/.config/omarchy/icons/arcade" ]]; then
    echo "==> Activating Arcade icon set..."
    OMARCHY_PATH="${OMARCHY_PATH:-/usr/share/omarchy}" omarchy icons set arcade
  fi
fi

echo
"$REPO_DIR/bin/k-os-brand" status
