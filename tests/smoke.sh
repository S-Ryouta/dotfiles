#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
export HOME="$tmp/home with spaces"
mkdir "$HOME"
unset ZDOTDIR GIT_CONFIG_GLOBAL
printf '[user]\n  name = Test\n' > "$HOME/.gitconfig"
echo 'export LOCAL_SETTING=ok' > "$HOME/.zshrc"
./install.sh
test -z "$(./install.sh)"
test "$(git config --global --includes user.name)" = Test
test "$(git config --global --includes alias.st)" = status
test "$(cat "$HOME"/.dotfiles-backups/*/.zshrc)" = 'export LOCAL_SETTING=ok'
for file in bash/.bash* shell/init.sh install.sh; do bash -n "$file"; done
zsh -n shell/init.sh
PATH=/usr/bin:/bin zsh -ic '[[ $LOCAL_SETTING = ok ]] && alias ll && alias drsp'
PATH=/usr/bin:/bin bash --noprofile --rcfile "$HOME/.bashrc" -ic 'alias ll && alias drsp'
