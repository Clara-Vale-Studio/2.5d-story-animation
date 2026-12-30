#!/usr/bin/env bash
set -eu
root="$(cd "$(dirname "$0")" && pwd)"
case "${1:-}" in
  codex) dest="$HOME/.agents/skills" ;;
  claude) dest="$HOME/.claude/skills" ;;
  antigravity) dest="${2:-$PWD}/.agents/skills" ;;
  *) echo 'Usage: bash install.sh codex|claude|antigravity [workspace]' >&2; exit 2 ;;
esac
dest="$dest/stickman-story-animation"
mkdir -p "$(dirname "$dest")"
mkdir "$dest" || { echo "Choose a fresh location. Existing skills are kept." >&2; exit 1; }
cd "$root"
cp -R SKILL.md README.md LICENSE NOTICE agents scripts references examples assets docs requirements*.txt cues.json lines.json "$dest/"
echo "Installed in $dest"
