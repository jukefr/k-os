#!/usr/bin/env bash
# Install K-OS branding and the K-OS Dracula theme on an Omarchy system.

set -euo pipefail

REPO_DIR=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)

"$REPO_DIR/bin/k-os-brand" apply "$@"

if command -v omarchy >/dev/null 2>&1; then
  echo "==> Activating K-OS Dracula theme..."
  omarchy theme set "K-OS Dracula"
fi

echo
"$REPO_DIR/bin/k-os-brand" status
