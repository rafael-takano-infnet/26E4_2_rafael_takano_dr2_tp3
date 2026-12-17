#!/usr/bin/env python3
"""Run shell commands and render their output as a terminal-style PNG screenshot.

Usage: shot.py NAME "cmd1" ["cmd2" ...]
Writes docs/screenshots/NAME.png and docs/logs/NAME.txt.
"""
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent.parent
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"
FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
SIZE = 15
MAX_COLS = 140
BG, FG, PROMPT_USER, PROMPT_PATH = (30, 30, 30), (220, 220, 220), (138, 226, 52), (114, 159, 207)


def prompt_path():
    cwd = os.getcwd()
    home = str(Path.home())
    return "~" + cwd[len(home):] if cwd.startswith(home) else cwd


def run(cmd):
    env = dict(os.environ, PATH=f"{ROOT/'tools'/'bin'}:{os.environ['PATH']}",
               SYSTEMD_COLORS="0", SYSTEMD_PAGER="", PAGER="cat", COLUMNS=str(MAX_COLS), TERM="dumb")
    p = subprocess.run(["bash", "-c", cmd], stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                       env=env, text=True, errors="replace")
    return p.stdout.expandtabs(8)


def wrap(line):
    while len(line) > MAX_COLS:
        yield line[:MAX_COLS]
        line = line[MAX_COLS:]
    yield line


def main():
    if sys.argv[1] == "--text":
        return render_text(sys.argv[2], Path(sys.argv[3]).read_text())
    name, cmds = sys.argv[1], sys.argv[2:]
    user = f"{os.environ.get('USER', 'user')}@Infnet"
    rows = []  # (kind, text)
    log = []
    for cmd in cmds:
        out = run(cmd)
        rows.append(("prompt", cmd))
        log.append(f"{user}:{prompt_path()}$ {cmd}")
        for line in out.rstrip("\n").split("\n") if out.strip() else []:
            for part in wrap(line):
                rows.append(("out", part))
            log.append(line)
    rows.append(("prompt", ""))

    font = ImageFont.truetype(FONT, SIZE)
    bold = ImageFont.truetype(FONT_BOLD, SIZE)
    cw = font.getbbox("M")[2]
    lh = SIZE + 5
    bar, pad = 30, 12
    width = max(80, max(len(t) + len(user) + len(prompt_path()) + 3 if k == "prompt" else len(t) for k, t in rows))
    width = min(width, MAX_COLS) * cw + 2 * pad
    height = bar + len(rows) * lh + 2 * pad
    img = Image.new("RGB", (width, height), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, bar], fill=(60, 60, 60))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([10 + i * 20, 9, 22 + i * 20, 21], fill=c)
    d.text((80, 7), f"{user}: {prompt_path()}  —  {name}", font=font, fill=(200, 200, 200))
    y = bar + pad
    for kind, text in rows:
        x = pad
        if kind == "prompt":
            d.text((x, y), user, font=bold, fill=PROMPT_USER); x += len(user) * cw
            d.text((x, y), ":", font=font, fill=FG); x += cw
            p = prompt_path()
            d.text((x, y), p, font=bold, fill=PROMPT_PATH); x += len(p) * cw
            d.text((x, y), "$ " + text, font=font, fill=FG)
        else:
            d.text((x, y), text, font=font, fill=FG)
        y += lh
    (ROOT / "docs" / "screenshots").mkdir(parents=True, exist_ok=True)
    (ROOT / "docs" / "logs").mkdir(parents=True, exist_ok=True)
    img.save(ROOT / "docs" / "screenshots" / f"{name}.png")
    (ROOT / "docs" / "logs" / f"{name}.txt").write_text("\n".join(log) + "\n")
    print("\n".join(log))


def render_text(name, text):
    """Render a captured screen (e.g. tmux capture-pane) as-is, without a prompt."""
    lines = text.rstrip("\n").split("\n")
    font = ImageFont.truetype(FONT, SIZE)
    cw = font.getbbox("M")[2]
    lh = SIZE + 5
    bar, pad = 30, 12
    width = max(80, max(len(l) for l in lines)) * cw + 2 * pad
    img = Image.new("RGB", (width, bar + len(lines) * lh + 2 * pad), BG)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, width, bar], fill=(60, 60, 60))
    for i, c in enumerate([(255, 95, 86), (255, 189, 46), (39, 201, 63)]):
        d.ellipse([10 + i * 20, 9, 22 + i * 20, 21], fill=c)
    d.text((80, 7), f"vim  —  {name}", font=font, fill=(200, 200, 200))
    for i, line in enumerate(lines):
        d.text((pad, bar + pad + i * lh), line, font=font, fill=FG)
    img.save(ROOT / "docs" / "screenshots" / f"{name}.png")
    (ROOT / "docs" / "logs" / f"{name}.txt").write_text(text)


if __name__ == "__main__":
    main()
