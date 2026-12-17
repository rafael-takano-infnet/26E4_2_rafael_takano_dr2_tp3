#!/usr/bin/env python3
"""Build docs/rafael_takano_DR2_TP3.PDF from docs/ex00.md + evidence files (Edge headless)."""
import html
import subprocess
from pathlib import Path

import markdown

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
EDGE = "/mnt/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe"
APPENDIX = [
    "docs/ex01_comandos.txt",
    "docs/vi_operacoes.txt",
    "ex11/config_vi.txt",
    "ex06_ex07/tp3-heartbeat.service",
    "ex06_ex07/tp3-heartbeat.sh",
    "ex12/Dockerfile",
    "ex12/app.py",
]
CSS = """
body { font-family: 'Segoe UI', Arial, sans-serif; font-size: 10.5pt; line-height: 1.45; margin: 0 8mm; color: #111; }
h1 { font-size: 18pt; border-bottom: 2px solid #333; } h2 { font-size: 14pt; margin-top: 18pt; border-bottom: 1px solid #aaa; page-break-after: avoid; }
table { border-collapse: collapse; width: 100%; margin: 6pt 0; font-size: 9pt; } th, td { border: 1px solid #bbb; padding: 3pt 5pt; vertical-align: top; } th { background: #eee; }
code { font-family: Consolas, monospace; font-size: 9pt; background: #f2f2f2; padding: 0 2px; }
pre { background: #f6f6f6; border: 1px solid #ddd; padding: 6pt; font-size: 8pt; white-space: pre-wrap; page-break-inside: avoid; }
img { max-width: 100%; display: block; margin: 6pt auto; border: 1px solid #444; page-break-inside: avoid; }
.cover { height: 260mm; display: flex; flex-direction: column; justify-content: space-between; text-align: center; page-break-after: always; }
.cover .inst { font-size: 14pt; font-weight: bold; line-height: 1.8; margin-top: 10mm; }
.cover .title { font-size: 22pt; font-weight: bold; } .cover .sub { font-size: 13pt; margin-top: 8pt; }
.cover .foot { font-size: 12pt; line-height: 1.8; margin-bottom: 10mm; }
h2 + p, h2 + ul { page-break-before: avoid; } .appendix { page-break-before: always; }
"""


COVER = """<section class="cover">
<div class="inst">INSTITUTO INFNET<br>ESCOLA SUPERIOR DE TECNOLOGIA<br>GRADUAÇÃO EM ENGENHARIA DE SOFTWARE</div>
<div><div class="title">DR2 – Teste de Performance – TP3</div>
<div class="sub">Gerenciamento de aplicativos, pacotes, containers e<br>sistemas de inicialização no Linux</div>
<div class="sub">26T4-ENG-R2C2N2L1-CICP-L2</div></div>
<div class="foot">Aluno: Rafael Takano<br>16 de dez. de 2026</div>
</section>"""


def main():
    md = (DOCS / "ex00.md").read_text()
    body = markdown.markdown(md, extensions=["tables", "fenced_code"])
    parts = ['<h1 class="appendix">Anexos – arquivos de evidência</h1>']
    for rel in APPENDIX:
        parts.append(f"<h2>{rel}</h2><pre>{html.escape((ROOT / rel).read_text())}</pre>")
    page = f"<!doctype html><html lang='pt-BR'><head><meta charset='utf-8'><title>DR2 TP3 - Rafael Takano</title><style>{CSS}</style></head><body>{COVER}{body}{''.join(parts)}</body></html>"
    out_html = DOCS / "relatorio.html"
    out_html.write_text(page)
    out_pdf = DOCS / "rafael_takano_DR2_TP3.PDF"
    win = lambda p: subprocess.check_output(["wslpath", "-w", str(p)], text=True).strip()
    subprocess.run([EDGE, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={win(out_pdf)}", "file:///" + win(out_html).replace("\\", "/")],
                   check=True, cwd="/mnt/c", stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    print(out_pdf, out_pdf.stat().st_size)


if __name__ == "__main__":
    main()
