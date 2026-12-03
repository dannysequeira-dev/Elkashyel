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

# Command correction: initialize only an existing installation.
if (( $+commands[thefuck] )); then
    eval "$(thefuck --alias fuck)"
elif (( $+commands[pay-respects] )); then
    eval "$(pay-respects zsh --alias fuck --nocnf)"
fi

# Double Escape edits the buffer; Enter is still required to execute.
_elkashyel_sudo_command() {
    if [[ -z "$BUFFER" ]]; then
        zle up-history || return
    fi
    if [[ -z "$BUFFER" ]]; then
        return
    fi
    if [[ "$BUFFER" == 'sudo '* ]]; then
        BUFFER="${BUFFER#sudo }"
    else
        BUFFER="sudo $BUFFER"
    fi
    CURSOR=${#BUFFER}
}
zle -N elkashyel-sudo-command _elkashyel_sudo_command
# 40 hundredths of a second between escape presses.
KEYTIMEOUT=40
bindkey -M emacs '^[^[' elkashyel-sudo-command
bindkey -M viins '^[^[' elkashyel-sudo-command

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

# Productivity tools: use existing binaries, never download during startup.
if (( $+functions[fuck] || $+aliases[fuck] )); then
    alias fk=fuck
fi
if (( $+commands[lazygit] )); then
    alias lg=lazygit
fi
if (( $+commands[delta] )); then
    gdiff() { git -c core.pager=delta -c delta.navigate=true diff "$@"; }
    gshow() { git -c core.pager=delta -c delta.navigate=true show "$@"; }
fi

if (( $+commands[fzf] )); then
    if (( ! $+widgets[fzf-file-widget] )); then
        _elkashyel_fzf_init="$(fzf --zsh)" && eval "$_elkashyel_fzf_init"
        unset _elkashyel_fzf_init
    fi
    if (( $+commands[fd] )); then
        _fzf_compgen_path() { fd --hidden --exclude .git . "$1"; }
        _fzf_compgen_dir() { fd --type=d --hidden --exclude .git . "$1"; }
    fi
    # Only source the explicit user-local checkout provisioned by elkashyel-plugins.
    if [[ -r "$HOME/.local/share/elkashyel/plugins/fzf-git/fzf-git.sh" ]] &&
       (( ! $+_elkashyel_fzf_git_loaded )); then
        source "$HOME/.local/share/elkashyel/plugins/fzf-git/fzf-git.sh" &&
            typeset -g _elkashyel_fzf_git_loaded=1
    fi
    # Omarchy may defer compinit and rebind Tab before every prompt.
    # Initialize completion if needed, preserving the normal compinit audit.
    if [[ -r "$HOME/.local/share/elkashyel/plugins/fzf-tab/fzf-tab.plugin.zsh" ]] &&
       (( ! $+_elkashyel_fzf_tab_loaded && ! $+functions[enable-fzf-tab] )); then
        if (( ! $+functions[compdef] )); then
            autoload -Uz compinit
            compinit -D
        fi
        if (( $+functions[compdef] )); then
            # Let fzf-tab capture the native completion router, including **.
            if (( $+widgets[_omarchy-route-complete-or-expand] )); then
                bindkey -M emacs '^I' _omarchy-route-complete-or-expand
            fi
            source "$HOME/.local/share/elkashyel/plugins/fzf-tab/fzf-tab.plugin.zsh" &&
                typeset -g _elkashyel_fzf_tab_loaded=1
        fi
    fi
    # Reassert only our enabled plugin's binding after native precmd hooks.
    # Do not remove or replace Omarchy's completion functions.
    if (( $+_elkashyel_fzf_tab_loaded && $+widgets[fzf-tab-complete] )); then
        _elkashyel_bind_completion() {
            if (( $+_ftb_orig_widget && $+widgets[fzf-tab-complete] )); then
                bindkey -M emacs '^I' fzf-tab-complete
                bindkey -M viins '^I' fzf-tab-complete
            fi
        }
        autoload -Uz add-zsh-hook
        add-zsh-hook -d precmd _elkashyel_bind_completion 2>/dev/null || true
        add-zsh-hook precmd _elkashyel_bind_completion
        _elkashyel_bind_completion
    fi
fi

if (( $+commands[zoxide] && ! $+functions[z] )); then
    _elkashyel_zoxide_init="$(zoxide init zsh)" && eval "$_elkashyel_zoxide_init"
    unset _elkashyel_zoxide_init
fi

# These hooks are opt-in: existing history and approved .envrc files are sensitive.
if [[ "${ELKASHYEL_ENABLE_ATUIN:-0}" == 1 ||
      ( -z "${ELKASHYEL_ENABLE_ATUIN:-}" && -f "$HOME/.config/elkashyel/enable-atuin" ) ]] &&
   (( $+commands[atuin] && ! $+_elkashyel_atuin_loaded )); then
    export ATUIN_AUTO_SYNC=false ATUIN_UPDATE_CHECK=false
    export ATUIN_ENTER_ACCEPT=false ATUIN_SECRETS_FILTER=true
    export ATUIN_DAEMON_ENABLED=false ATUIN_OUTPUT_ENABLED=false
    export ATUIN_NOBIND=true
    # ATUIN_NOBIND preserves FZF and avoids version-specific init flags.
    if _elkashyel_atuin_init="$(atuin init zsh)"; then
        eval "$_elkashyel_atuin_init"
        if (( $+widgets[atuin-search] )); then
            bindkey -M emacs '^R' atuin-search
        elif (( $+widgets[_atuin_search_widget] )); then
            bindkey -M emacs '^R' _atuin_search_widget
        fi
        typeset -g _elkashyel_atuin_loaded=1
    fi
    unset _elkashyel_atuin_init
fi
if [[ "${ELKASHYEL_ENABLE_DIRENV:-0}" == 1 ||
      ( -z "${ELKASHYEL_ENABLE_DIRENV:-}" && -f "$HOME/.config/elkashyel/enable-direnv" ) ]] &&
   (( $+commands[direnv] && ! $+_elkashyel_direnv_loaded )); then
    _elkashyel_direnv_init="$(direnv hook zsh)" &&
        eval "$_elkashyel_direnv_init" &&
        typeset -g _elkashyel_direnv_loaded=1
    unset _elkashyel_direnv_init
fi

# fnm manages project Node versions after the native Mise startup.
# A working, explicitly configured fnm is required; do not install runtimes here.
if [[ "${ELKASHYEL_ENABLE_FNM:-1}" == 1 ]] &&
   (( $+commands[fnm] && ! $+functions[_fnm_autoload_hook] )); then
    if _elkashyel_fnm_init="$(fnm env --shell zsh --use-on-cd --resolve-engines=false 2>/dev/null)"; then
        eval "$_elkashyel_fnm_init"
    fi
    unset _elkashyel_fnm_init
fi


# Optional Ignideck integration: the upstream installer generates functions but
# does not edit .zshrc, which is owned by Elkashyel's activation transaction.
if [[ -f "$HOME/.config/elkashyel/enable-ignideck" &&
      ! -L "$HOME/.config/elkashyel/enable-ignideck" &&
      "$(<"$HOME/.config/elkashyel/enable-ignideck")" == "575b1e3c1ee5acd019d7a7cd8b4f1c4fdd8763e9" &&
      -r "$HOME/.local/share/ignideck/shell/ignideck.sh" &&
      ! -L "$HOME/.local/share/ignideck/shell/ignideck.sh" ]] &&
   (( ! $+_elkashyel_ignideck_loaded )); then
    _elkashyel_ignideck_conflict=0
    for _elkashyel_ignideck_command in ignideck workstation claude-native claude-routed \
        claude-auto claude-auto-status claude-auto-resume claude-auto-native claude-auto-policy \
        omni-start omni-stop omni-status omni-health omni-models omni-dashboard omni-admin \
        omni-credential claude-fast claude-dev claude-arch claude-qa claude-improve claude-graph-refresh; do
        if whence -- "$_elkashyel_ignideck_command" >/dev/null 2>&1; then
            _elkashyel_ignideck_conflict=1
            break
        fi
    done
    if (( ! _elkashyel_ignideck_conflict )); then
        source "$HOME/.local/share/ignideck/shell/ignideck.sh" &&
            typeset -g _elkashyel_ignideck_loaded=1
    fi
    unset _elkashyel_ignideck_command _elkashyel_ignideck_conflict
fi
# End optional Ignideck integration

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
