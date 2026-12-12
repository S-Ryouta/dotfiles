#!/bin/bash
set -euo pipefail
root=$(cd "$(dirname "$0")" && pwd -P)
backup="$HOME/.dotfiles-backups/$(date +%Y%m%d-%H%M%S)-$$"
umask 077
git config --file "$root/git/.gitconfig" --list >/dev/null
append() {
  local target="$HOME/$1" line="$2"
  if [ -L "$target" ]; then
    echo "Refusing to edit symlink: $target" >&2
    exit 1
  fi
  if [ -f "$target" ] && grep -Fqx -- "$line" "$target"; then return; fi
  mkdir -p "$backup"
  if [ -f "$target" ]; then cp -p "$target" "$backup/$1"; else echo "$1" >> "$backup/created"; fi
  printf '\n%s\n' "$line" >> "$target"
  echo "Updated $target"
}
printf -v quoted '%q' "$root"
append .zshrc "DOTFILES_ROOT=$quoted; . \"\$DOTFILES_ROOT/shell/init.sh\""
append .bashrc "DOTFILES_ROOT=$quoted; . \"\$DOTFILES_ROOT/bash/.bashrc\""
if ! grep -qsE '^[[:space:]]*(source|[.])[[:space:]].*bashrc' "$HOME/.bash_profile"; then
  append .bash_profile ". $quoted/bash/.bash_profile"
fi
if ! git config --file "$HOME/.gitconfig" --get-all include.path | grep -Fxq "$root/git/.gitconfig"; then
  append .gitconfig "$(printf '[include]\n    path = "%s/git/.gitconfig"' "$root")"
fi
if [ -d "$backup" ]; then echo "Backup: $backup"; fi
