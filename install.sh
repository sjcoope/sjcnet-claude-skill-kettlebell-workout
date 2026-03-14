#!/usr/bin/env bash
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "$0")/skill" && pwd)"
INSTALL_DIR="$HOME/.claude/skills/kettlebell"

echo "Installing kettlebell skill..."
echo "  Source: $SKILL_DIR"
echo "  Target: $INSTALL_DIR"

# Back up existing real directory (not a symlink)
if [ -d "$INSTALL_DIR" ] && [ ! -L "$INSTALL_DIR" ]; then
  echo "  Backing up existing directory to ${INSTALL_DIR}.backup"
  mv "$INSTALL_DIR" "${INSTALL_DIR}.backup"
fi

# Remove existing symlink
if [ -L "$INSTALL_DIR" ]; then
  rm "$INSTALL_DIR"
fi

# Create parent directory if needed
mkdir -p "$(dirname "$INSTALL_DIR")"

# Create symlink — edits to the project are immediately live, no update step needed
ln -s "$SKILL_DIR" "$INSTALL_DIR"

echo ""
echo "Done. Use /kettlebell in Claude Code to manage your workouts."
echo "Edit files in $SKILL_DIR — changes are live immediately."
