#!/usr/bin/env sh
set -eu

skill_name='produce-professional-wechat-articles'
script_dir=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
source_dir="$script_dir/skill/$skill_name"
mode='install'

if [ "${1:-}" = '--uninstall' ]; then
  mode='uninstall'
  shift
fi

if [ "$#" -gt 1 ]; then
  echo 'Usage: ./install.sh [--uninstall] [destination]' >&2
  exit 2
fi

if [ "$#" -eq 1 ]; then
  destination=$1
elif [ -n "${CODEX_HOME:-}" ]; then
  destination="$CODEX_HOME/skills"
else
  destination="${HOME}/.codex/skills"
fi

destination=$(python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$destination")
target=$(python3 -c 'import os,sys; print(os.path.realpath(sys.argv[1]))' "$destination/$skill_name")
parent=$(dirname -- "$target")

if [ "$parent" != "$destination" ] || [ "$(basename -- "$target")" != "$skill_name" ]; then
  echo 'Refusing unsafe target path.' >&2
  exit 1
fi

if [ "$mode" = 'uninstall' ]; then
  if [ ! -d "$target" ]; then
    echo "Skill is not installed at $target"
    exit 0
  fi
  rm -rf -- "$target"
  echo "Removed $target"
  exit 0
fi

if [ ! -d "$source_dir" ]; then
  echo "Skill source not found: $source_dir" >&2
  exit 1
fi
if [ -e "$target" ]; then
  echo "Target already exists; nothing was overwritten: $target" >&2
  exit 1
fi

mkdir -p -- "$destination"
cp -R -- "$source_dir" "$target"
echo "Installed $skill_name to $target"
