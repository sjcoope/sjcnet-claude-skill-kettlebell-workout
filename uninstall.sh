#!/usr/bin/env bash
set -euo pipefail

INSTALL_DIR="$HOME/.claude/skills/kettlebell"

if [ -L "$INSTALL_DIR" ]; then
  rm "$INSTALL_DIR"
  echo "Removed symlink: $INSTALL_DIR"
elif [ -d "$INSTALL_DIR" ]; then
  echo "Found a real directory at $INSTALL_DIR — not removing automatically."
  echo "If you want to remove it, run: rm -rf $INSTALL_DIR"
else
  echo "Nothing to uninstall at $INSTALL_DIR"
fi
