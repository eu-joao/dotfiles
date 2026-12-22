set -gx LANG pt_BR.UTF-8
set -gx LC_ALL pt_BR.UTF-8
set -gx EDITOR nvim
set -gx MANPAGER "sh -c 'col -bx | bat -l man -p'"
set -g fish_greeting

fish_add_path -g $HOME/.local/bin

if test -x /home/linuxbrew/.linuxbrew/bin/brew
    /home/linuxbrew/.linuxbrew/bin/brew shellenv fish | source

    for dir in completions vendor_completions.d
        if test -d $HOMEBREW_PREFIX/share/fish/$dir
            and not contains $HOMEBREW_PREFIX/share/fish/$dir $fish_complete_path
            set -p fish_complete_path $HOMEBREW_PREFIX/share/fish/$dir
        end
    end
end

if status is-interactive
    abbr -a .. "cd .."
    abbr -a ~ "cd ~"
    abbr -a e exit

    alias l="eza --classify --color=always --all --sort=type --icons=always"
    alias ls="eza --classify --color=always --all --sort=type --icons=always"
    alias lt="eza --classify --color=always --all --sort=type --tree --level=2 --icons=always"
    alias lg="eza --classify --color=always --all --sort=type --long --header --links --no-user --icons=always"

    alias vi=nvim
    alias vim=nvim
    alias i=nvim

    alias cat=bat
    alias dl=yt-dlp
    alias neofetch=fastfetch

    alias gs="git status"
    alias gc="git commit"
    alias gl="git log"
end

if status is-interactive; and type -q fzf
    fzf --fish | source
end

export SSH_AUTH_SOCK=/home/abacate/.bitwarden-ssh-agent.sock

if test -f ~/.config/fish/themes/current.fish
    source ~/.config/fish/themes/current.fish
end
