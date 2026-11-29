#
# ~/.bashrc
#

# If not running interactively, don't do anything
[[ $- != *i* ]] && return

alias ls='ls --color=auto'
alias grep='grep --color=auto'
PS1='[\u@\h \W]\$ '

fastfetch
PS1='\[\e[38;2;233;30;99m\]╭─ \u@\h \[\e[38;2;74;14;47m\]\w\[\e[0m\]\n\[\e[38;2;233;30;99m\]╰─ \[\e[38;2;74;14;47m\]❯ \[\e[0m\]'
eval "$(fnm env --use-on-cd)"

# Created by `pipx` on 2026-08-15 14:21:51
export PATH="$PATH:$HOME/.local/bin"
