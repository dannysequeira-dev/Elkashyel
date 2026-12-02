# Elkashyel — Interactive shell

export EDITOR=nvim
export VISUAL=nvim

# History
HISTFILE="$HOME/.zsh_history"
HISTSIZE=50000
SAVEHIST=20000

unsetopt INC_APPEND_HISTORY INC_APPEND_HISTORY_TIME

setopt SHARE_HISTORY
setopt HIST_IGNORE_ALL_DUPS
setopt HIST_REDUCE_BLANKS
setopt HIST_IGNORE_SPACE

# Navigation
setopt AUTO_PUSHD
setopt PUSHD_IGNORE_DUPS
setopt PUSHD_SILENT

# Keyboard
bindkey -e

# Command correction and sudo editing
# Only initialize an already installed correction tool. Never auto-install it.
if (( $+commands[thefuck] )); then
    eval "$(thefuck --alias fuck)"
elif (( $+commands[pay-respects] )); then
    eval "$(pay-respects zsh --alias fuck --nocnf)"
fi

# Double Escape toggles sudo on the current command or recalls the last one.
# It edits the buffer only; the operator must press Enter to execute.
_elkashyel_sudo_command() {
    if [[ -z "$BUFFER" ]]; then
        zle up-history || return
    fi
    if [[ "$BUFFER" == 'sudo '* ]]; then
        BUFFER="${BUFFER#sudo }"
    else
        BUFFER="sudo $BUFFER"
    fi
    CURSOR=${#BUFFER}
}
zle -N elkashyel-sudo-command _elkashyel_sudo_command
bindkey -M emacs zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list \
    'm:{a-zA-Z}={A-Za-z}'

# Personal aliases
alias ls='eza --group-directories-first --icons=auto'
alias l='ls'
alias ll='ls -lh'
alias la='ls -a'
alias lla='ls -lha'
alias lt='ls --tree --level=2'

alias vim='nvim'
alias v='nvim'
alias b='bat'
alias reload-zsh='exec zsh'

# Fuzzy finder
export FZF_DEFAULT_COMMAND='fd --hidden --strip-cwd-prefix --exclude .git'

export FZF_CTRL_T_COMMAND="$FZF_DEFAULT_COMMAND"

export FZF_ALT_C_COMMAND='fd --type=d --hidden --strip-cwd-prefix --exclude .git'

export FZF_DEFAULT_OPTS='
  --layout=reverse
  --height=60%
  --border=rounded
  --color=bg:#111B30,bg+:#1C2942
  --color=fg:#E2E8F5,fg+:#E2E8F5
  --color=hl:#89B4FA,hl+:#D4A94D
  --color=pointer:#D4A94D,marker:#D4A94D
  --color=prompt:#D4A94D,border:#344762
'

export FZF_CTRL_T_OPTS="--preview 'if [ -d {} ]; then eza --tree --level=2 --color=always {}; else bat --color=always --line-range :200 {}; fi'"

export FZF_ALT_C_OPTS="--preview 'eza --tree --level=2 --color=always {}'"

# Prompt
export STARSHIP_CONFIG="$HOME/.config/elkashyel/starship.toml"
ZLE_RPROMPT_INDENT=0

# Autosuggestions
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE="fg=#586D8D"
ZSH_AUTOSUGGEST_STRATEGY=(history)

if (( ! $+functions[_zsh_autosuggest_start] )); then
    if [[ -r /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh ]]; then
        source /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh
    fi
fi

# Syntax highlighting
if (( ! $+functions[_zsh_highlight] )); then
    if [[ -r /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh ]]; then
        source /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
    fi
fi
alias screensaver='quickshell -n -p "$HOME/.config/elkashyel/screensaver"'
\e\e' elkashyel-sudo-command

# Completion
zstyle ':completion:*' menu select
zstyle ':completion:*' matcher-list \
    'm:{a-zA-Z}={A-Za-z}'

# Personal aliases
alias ls='eza --group-directories-first --icons=auto'
alias l='ls'
alias ll='ls -lh'
alias la='ls -a'
alias lla='ls -lha'
alias lt='ls --tree --level=2'

alias vim='nvim'
alias v='nvim'
alias b='bat'
alias reload-zsh='exec zsh'

# Fuzzy finder
export FZF_DEFAULT_COMMAND='fd --hidden --strip-cwd-prefix --exclude .git'

export FZF_CTRL_T_COMMAND="$FZF_DEFAULT_COMMAND"

export FZF_ALT_C_COMMAND='fd --type=d --hidden --strip-cwd-prefix --exclude .git'

export FZF_DEFAULT_OPTS='
  --layout=reverse
  --height=60%
  --border=rounded
  --color=bg:#111B30,bg+:#1C2942
  --color=fg:#E2E8F5,fg+:#E2E8F5
  --color=hl:#89B4FA,hl+:#D4A94D
  --color=pointer:#D4A94D,marker:#D4A94D
  --color=prompt:#D4A94D,border:#344762
'

export FZF_CTRL_T_OPTS="--preview 'if [ -d {} ]; then eza --tree --level=2 --color=always {}; else bat --color=always --line-range :200 {}; fi'"

export FZF_ALT_C_OPTS="--preview 'eza --tree --level=2 --color=always {}'"

# Prompt
export STARSHIP_CONFIG="$HOME/.config/elkashyel/starship.toml"
ZLE_RPROMPT_INDENT=0

# Autosuggestions
ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE="fg=#586D8D"
ZSH_AUTOSUGGEST_STRATEGY=(history)

if (( ! $+functions[_zsh_autosuggest_start] )); then
    if [[ -r /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh ]]; then
        source /usr/share/zsh/plugins/zsh-autosuggestions/zsh-autosuggestions.zsh
    fi
fi

# Syntax highlighting
if (( ! $+functions[_zsh_highlight] )); then
    if [[ -r /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh ]]; then
        source /usr/share/zsh/plugins/zsh-syntax-highlighting/zsh-syntax-highlighting.zsh
    fi
fi
alias screensaver='quickshell -n -p "$HOME/.config/elkashyel/screensaver"'
