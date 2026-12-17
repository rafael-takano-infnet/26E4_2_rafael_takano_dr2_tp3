#!/usr/bin/env bash
# Drives a real vim session inside tmux with the keystrokes of Exercise 11,
# capturing the screen after each step (docs/screenshots/ex11_*.png).
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT"
S=tmp3vi
PY="$ROOT/.venv/bin/python $ROOT/tools/shot.py"
rm -f ex11/config_vi.txt ex11/vi_keystrokes.log
tmux kill-session -t $S 2>/dev/null || true
tmux new-session -d -s $S -x 110 -y 24 -c "$ROOT"

keys() { tmux send-keys -t $S "$@"; sleep 0.4; }
snap() { tmux capture-pane -t $S -p > "$ROOT/docs/logs/.pane"; $PY --text "$1" "$ROOT/docs/logs/.pane"; rm "$ROOT/docs/logs/.pane"; }

# 1. abrir/criar o arquivo no vim (-W grava todas as teclas digitadas)
keys "vim --clean -W ex11/vi_keystrokes.log ex11/config_vi.txt" Enter
keys ":set number hlsearch" Enter
snap ex11_01_abrir

# 2. modo de insercao com i: conteudo estruturado
keys i
for l in "[server]" "host = 127.0.0.1" "port = 8080" "log_level = info" "[database]" "host = localhost" "user = admin"; do
    keys -l "$l"; keys Enter
done
keys BSpace Escape
snap ex11_02_insercao_i

# 3a. O: abre linha ACIMA da primeira linha
keys g g O
keys -l "# config_vi.txt - arquivo criado no vi (DR2 TP3)"; keys Escape
# 3a. o: abre linha ABAIXO de log_level
keys -l "/log_level"; keys Enter o
keys -l "timeout = 30"; keys Escape
# 3a. A/a: acrescenta ao final da linha port (move com $ e usa a)
keys -l "/port"; keys Enter '$' a
keys -l "   # porta HTTP"; keys Escape
snap ex11_03_insercao_O_o_a

# 3b. yy + p: copia a linha "host = 127.0.0.1" e cola ao final do arquivo
keys -l "/^host = 127"; keys Enter y y G p
snap ex11_04_yank_paste

# 3c. dd: apaga a linha "user = admin"
keys -l "/^user"; keys Enter d d
snap ex11_05_dd

# 3d. u (undo) e Ctrl-r (redo)
keys u
snap ex11_06_undo
keys C-r
snap ex11_07_redo

# 4. busca com /
keys g g; keys -l "/log_level"; keys Enter
snap ex11_08_busca

# 5. substituicao global
keys -l ":%s/\\<host\\>/hostname/g"; keys Enter
snap ex11_09_substituicao

# 6. salvar e sair
keys -l ":wq"; keys Enter
sleep 0.5
keys clear Enter
keys "cat -n ex11/config_vi.txt" Enter; keys "cat -v ex11/vi_keystrokes.log | fold -w 100; echo" Enter
sleep 0.5
snap ex11_10_wq_resultado
tmux kill-session -t $S
