# Shared interactive setup for Bash and Zsh.
case $- in *i*) ;; *) return 0 ;; esac
[ -z "${_dotfiles_loaded:-}" ] || return 0
_dotfiles_loaded=1
_dotfiles_shell=bash
[ -z "${ZSH_VERSION:-}" ] || _dotfiles_shell=zsh

if ! command -v brew >/dev/null; then
  for _dotfiles_prefix in /opt/homebrew /usr/local; do
    if [ -x "$_dotfiles_prefix/bin/brew" ]; then
      eval "$("$_dotfiles_prefix/bin/brew" shellenv "$_dotfiles_shell")"
      break
    fi
  done
fi
if command -v brew >/dev/null; then
  _brew_prefix=${HOMEBREW_PREFIX:-$(brew --prefix)}
  if [ "$_dotfiles_shell" = bash ]; then
    for _dotfiles_file in "$_brew_prefix/etc/profile.d/bash_completion.sh" "$_brew_prefix/etc/bash_completion"; do
      if [ -r "$_dotfiles_file" ]; then . "$_dotfiles_file"; break; fi
    done
  fi
  for _dotfiles_sdk in "$_brew_prefix/share/google-cloud-sdk" "$_brew_prefix/Caskroom/google-cloud-sdk/latest/google-cloud-sdk"; do
    if [ -d "$_dotfiles_sdk" ]; then
      for _dotfiles_file in "$_dotfiles_sdk/path.$_dotfiles_shell.inc" "$_dotfiles_sdk/completion.$_dotfiles_shell.inc"; do
        [ ! -r "$_dotfiles_file" ] || . "$_dotfiles_file"
      done
      break
    fi
  done
fi
. "$DOTFILES_ROOT/bash/.bash_aliases"
for _dotfiles_manager in goenv nodenv; do
  if command -v "$_dotfiles_manager" >/dev/null; then eval "$("$_dotfiles_manager" init -)"; fi
done
_launcher="$HOME/.config/broot/launcher/$_dotfiles_shell/br"
[ ! -r "$_launcher" ] || . "$_launcher"
if [ -x "$HOME/.local/bin/zoxide" ]; then
  case ":$PATH:" in
    *":$HOME/.local/bin:"*) ;;
    *) export PATH="$PATH:$HOME/.local/bin" ;;
  esac
fi
if command -v zoxide >/dev/null; then eval "$(zoxide init "$_dotfiles_shell")"; fi
if command -v starship >/dev/null; then eval "$(starship init "$_dotfiles_shell")"; fi
if command -v direnv >/dev/null && ! typeset -f _direnv_hook >/dev/null; then
  eval "$(direnv hook "$_dotfiles_shell")"
fi
unset _dotfiles_shell _brew_prefix _launcher _dotfiles_prefix _dotfiles_file _dotfiles_sdk _dotfiles_manager
