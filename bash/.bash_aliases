if command -v eza >/dev/null; then alias ls='eza'; fi
alias ll='ls -alF'
alias dce='docker compose exec'
alias dyl='docker compose exec web yarn lint --fix'
alias drub='docker compose exec web bundle exec rubocop -A'
alias drsp='docker compose exec web bundle exec rspec'

if command -v sk >/dev/null; then
  skcd() {
    local dir
    dir=$(find "${1:-.}" -type d 2>/dev/null | sk) && [ -n "$dir" ] && cd -- "$dir"
  }
  if command -v fd >/dev/null && command -v bat >/dev/null; then
    btprev() { fd -t f | sk --preview 'bat --style=numbers --color=always --line-range :500 {}'; }
  fi
fi
