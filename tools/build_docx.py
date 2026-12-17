#!/usr/bin/env python3
"""Build docs/rafael_takano_DR2_TP3.docx from the Infnet template (tools/templates/modelo_TP.docx).

The template's cover page is kept and filled in; docs/ex00.md (report + screenshots)
and the evidence files are appended after it as native Word content.
"""
import re
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "docs"
TEMPLATE = ROOT / "tools" / "templates" / "modelo_TP.docx"
OUT = DOCS / "rafael_takano_DR2_TP3.docx"
APPENDIX = [
    "docs/ex01_comandos.txt",
    "docs/vi_operacoes.txt",
    "ex11/config_vi.txt",
    "ex06_ex07/tp3-heartbeat.service",
    "ex06_ex07/tp3-heartbeat.sh",
    "ex12/Dockerfile",
    "ex12/app.py",
]
COVER = {
    "PROJETO DE BLOCO - Desenvolvimento Front-End": "DR2 – Teste de Performance",
    " TP 2": " TP 3",
    "Alunos: ": "Aluno: ",
    "Luisa": "Rafael Takano",
    " Hering Bell de Otero.": "",
    "25 de mai. de 2022": "16 de dez. de 2026",
}
FONT = "Source Sans Pro"
MONO = "Consolas"
TEXT_W = 11940 - 1500 - 1680  # page width minus template margins (twips)
EMU_PER_TWIP = 635
NUM_BULLET, NUM_DECIMAL = 1, 2  # abstractNum ids added to numbering.xml


class Builder:
    def __init__(self):
        self.body = []
        self.images = []  # (rId, media name, source path)
        self.nums = []  # (numId, abstractNumId)
        self.next_num = 1
        self.figure = 0

    # ---- inline -------------------------------------------------------
    def runs(self, text, size=22, bold=False, italic=False, mono=False):
        out = []
        for tok in re.split(r"(`[^`]+`|\*\*[^*]+\*\*|(?<!\w)_[^_]+_(?!\w))", text):
            if not tok:
                continue
            b, i, m = bold, italic, mono
            if tok.startswith("`") and tok.endswith("`"):
                tok, m = tok[1:-1], True
            elif tok.startswith("**"):
                tok, b = tok[2:-2], True
            elif tok.startswith("_") and tok.endswith("_") and len(tok) > 2:
                tok, i = tok[1:-1], True
            # nested `code` inside **bold**
            if b and "`" in tok:
                out.extend(self.runs(tok, size, True, i, m))
                continue
            out.append(self.run(tok, size, b, i, m))
        return "".join(out)

    @staticmethod
    def run(text, size=22, bold=False, italic=False, mono=False, color=None):
        font = MONO if mono else FONT
        rpr = f'<w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:cs="{font}" w:eastAsia="{font}"/>'
        rpr += "<w:b/><w:bCs/>" if bold else ""
        rpr += "<w:i/><w:iCs/>" if italic else ""
        rpr += f'<w:color w:val="{color}"/>' if color else ""
        if mono:
            size = min(size, 19)
        rpr += f'<w:sz w:val="{size}"/><w:szCs w:val="{size}"/>'
        if mono:
            rpr += '<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>'
        return f'<w:r><w:rPr>{rpr}</w:rPr><w:t xml:space="preserve">{escape(text)}</w:t></w:r>'

    # ---- blocks -------------------------------------------------------
    def para(self, inner, ppr=""):
        self.body.append(f"<w:p><w:pPr>{ppr}</w:pPr>{inner}</w:p>")

    def heading(self, level, text):
        size = {1: 34, 2: 28, 3: 24}[level]
        before = {1: 360, 2: 300, 3: 200}[level]
        border = '<w:pBdr><w:bottom w:val="single" w:sz="8" w:space="4" w:color="404040"/></w:pBdr>' if level == 1 else ""
        ppr = (f'<w:pStyle w:val="Heading{level}"/><w:keepNext/><w:keepLines/>{border}'
               f'<w:spacing w:before="{before}" w:after="120"/><w:ind w:left="0" w:hanging="0" w:firstLine="0"/>')
        self.para(self.runs(text, size, bold=True), ppr)

    def text(self, text):
        self.para(self.runs(text), '<w:spacing w:before="0" w:after="120" w:line="276" w:lineRule="auto"/><w:jc w:val="both"/>')

    def new_list(self, abstract):
        num_id = self.next_num
        self.next_num += 1
        self.nums.append((num_id, abstract))
        return num_id

    def list_item(self, text, num_id, level):
        ppr = (f'<w:numPr><w:ilvl w:val="{level}"/><w:numId w:val="{num_id}"/></w:numPr>'
               '<w:spacing w:before="0" w:after="60" w:line="264" w:lineRule="auto"/>')
        self.para(self.runs(text), ppr)

    def quote(self, text):
        ppr = ('<w:pBdr><w:left w:val="single" w:sz="18" w:space="8" w:color="7F7F7F"/></w:pBdr>'
               '<w:shd w:val="clear" w:color="auto" w:fill="F7F7F7"/>'
               '<w:spacing w:before="60" w:after="120"/><w:ind w:left="200" w:right="200"/>')
        self.para(self.runs(text, 21, italic=True), ppr)

    def rule(self):
        self.para("", '<w:pBdr><w:bottom w:val="single" w:sz="6" w:space="1" w:color="A6A6A6"/></w:pBdr><w:spacing w:before="120" w:after="120"/>')

    def page_break(self):
        self.body.append('<w:p><w:r><w:br w:type="page"/></w:r></w:p>')

    def code(self, lines):
        inner = []
        for n, line in enumerate(lines):
            if n:
                inner.append("<w:r><w:br/></w:r>")
            inner.append(self.run(line.expandtabs(4), 16, mono=True))
        ppr = ('<w:pBdr><w:top w:val="single" w:sz="4" w:space="4" w:color="D9D9D9"/>'
               '<w:left w:val="single" w:sz="4" w:space="4" w:color="D9D9D9"/>'
               '<w:bottom w:val="single" w:sz="4" w:space="4" w:color="D9D9D9"/>'
               '<w:right w:val="single" w:sz="4" w:space="4" w:color="D9D9D9"/></w:pBdr>'
               '<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>'
               '<w:spacing w:before="60" w:after="160" w:line="240" w:lineRule="auto"/><w:ind w:left="80" w:right="80"/>')
        self.para("".join(inner).replace('<w:shd w:val="clear" w:color="auto" w:fill="F2F2F2"/>', ""), ppr)

    def table(self, rows):
        ncols = len(rows[0])
        lens = [max(min(len(r[c]) if c < len(r) else 0, 60) for r in rows) + 6 for c in range(ncols)]
        widths = [int(TEXT_W * l / sum(lens)) for l in lens]
        widths[-1] = TEXT_W - sum(widths[:-1])
        border = '<w:{0} w:val="single" w:sz="4" w:space="0" w:color="A6A6A6"/>'
        borders = "".join(border.format(s) for s in ("top", "left", "bottom", "right", "insideH", "insideV"))
        xml = [f'<w:tbl><w:tblPr><w:tblW w:w="{TEXT_W}" w:type="dxa"/><w:tblBorders>{borders}</w:tblBorders>'
               '<w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="80" w:type="dxa"/><w:right w:w="80" w:type="dxa"/></w:tblCellMar>'
               '</w:tblPr><w:tblGrid>' + "".join(f'<w:gridCol w:w="{w}"/>' for w in widths) + "</w:tblGrid>"]
        for r, row in enumerate(rows):
            trpr = "<w:trPr><w:tblHeader/><w:cantSplit/></w:trPr>" if r == 0 else "<w:trPr><w:cantSplit/></w:trPr>"
            xml.append(f"<w:tr>{trpr}")
            for c in range(ncols):
                cell = row[c] if c < len(row) else ""
                shd = '<w:shd w:val="clear" w:color="auto" w:fill="D9D9D9"/>' if r == 0 else ""
                xml.append(f'<w:tc><w:tcPr><w:tcW w:w="{widths[c]}" w:type="dxa"/>{shd}</w:tcPr>'
                           f'<w:p><w:pPr><w:spacing w:before="40" w:after="40"/></w:pPr>{self.runs(cell, 18, bold=(r == 0))}</w:p></w:tc>')
            xml.append("</w:tr>")
        xml.append("</w:tbl>")
        self.body.append("".join(xml))
        self.para("", '<w:spacing w:before="0" w:after="60"/>')

    def image(self, path):
        self.figure += 1
        n = len(self.images) + 1
        rid, media = f"rIdTp3Img{n}", f"tp3_{n:02d}_{path.name}"
        self.images.append((rid, media, path))
        w, h = Image.open(path).size
        cx, cy = w * 9525, h * 9525  # 96 dpi
        max_cx, max_cy = TEXT_W * EMU_PER_TWIP, 8.6 * 914400
        scale = min(1, max_cx / cx, max_cy / cy)
        cx, cy = int(cx * scale), int(cy * scale)
        did = 1000 + n
        drawing = (
            f'<w:r><w:drawing><wp:inline distT="0" distB="0" distL="0" distR="0"><wp:extent cx="{cx}" cy="{cy}"/>'
            f'<wp:docPr id="{did}" name="Figura {n}" descr="{escape(path.name)}"/>'
            '<wp:cNvGraphicFramePr><a:graphicFrameLocks noChangeAspect="1"/></wp:cNvGraphicFramePr>'
            '<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/picture"><pic:pic>'
            f'<pic:nvPicPr><pic:cNvPr id="{did}" name="{escape(media)}"/><pic:cNvPicPr/></pic:nvPicPr>'
            f'<pic:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></pic:blipFill>'
            f'<pic:spPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="{cx}" cy="{cy}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></pic:spPr></pic:pic></a:graphicData></a:graphic>'
            "</wp:inline></w:drawing></w:r>")
        self.para(drawing, '<w:keepNext/><w:spacing w:before="120" w:after="40"/><w:jc w:val="center"/>')
        self.para(self.run(f"Figura {self.figure} – {path.name}", 18, italic=True, color="595959"),
                  '<w:spacing w:before="0" w:after="200"/><w:jc w:val="center"/>')

    # ---- markdown subset used by docs/ex00.md -------------------------
    def markdown(self, md):
        lines = md.split("\n")
        i, lists = 0, {}
        while i < len(lines):
            line = lines[i]
            stripped = line.strip()
            m_list = re.match(r"^(\s*)([-*]|\d+\.) (.*)$", line)
            if not m_list:
                lists = {}
            if not stripped:
                i += 1
            elif stripped.startswith("```"):
                j = i + 1
                while not lines[j].strip().startswith("```"):
                    j += 1
                self.code(lines[i + 1:j])
                i = j + 1
            elif m := re.match(r"^(#{1,3}) (.*)$", line):
                self.heading(len(m.group(1)), m.group(2))
                i += 1
            elif stripped == "---":
                self.rule()
                i += 1
            elif m := re.match(r"^!\[[^\]]*\]\(([^)]+)\)$", stripped):
                self.image(DOCS / m.group(1))
                i += 1
            elif stripped.startswith("|"):
                rows = []
                while i < len(lines) and lines[i].strip().startswith("|"):
                    cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                    if not all(re.fullmatch(r":?-+:?", c) for c in cells):
                        rows.append(cells)
                    i += 1
                self.table(rows)
            elif stripped.startswith(">"):
                self.quote(stripped.lstrip("> "))
                i += 1
            elif m_list:
                level = 1 if len(m_list.group(1)) >= 2 else 0
                abstract = NUM_BULLET if m_list.group(2) in "-*" else NUM_DECIMAL
                lists = {k: v for k, v in lists.items() if k[0] <= level}
                if (level, abstract) not in lists:
                    lists[(level, abstract)] = self.new_list(abstract)
                self.list_item(m_list.group(3), lists[(level, abstract)], level)
                i += 1
            else:
                self.text(stripped)
                i += 1


def numbering_xml(original, nums):
    def lvl(ilvl, fmt, text, font=None):
        rpr = f'<w:rPr><w:rFonts w:ascii="{font}" w:hAnsi="{font}" w:hint="default"/></w:rPr>' if font else ""
        return (f'<w:lvl w:ilvl="{ilvl}"><w:start w:val="1"/><w:numFmt w:val="{fmt}"/><w:lvlText w:val="{text}"/>'
                f'<w:lvlJc w:val="left"/><w:pPr><w:ind w:left="{360 + ilvl * 360}" w:hanging="360"/></w:pPr>{rpr}</w:lvl>')
    bullets = lvl(0, "bullet", "•", "Symbol").replace("•", "") + lvl(1, "bullet", "o", "Courier New")
    decimal = lvl(0, "decimal", "%1.") + lvl(1, "lowerLetter", "%2)")
    xml = (f'<w:abstractNum w:abstractNumId="{NUM_BULLET}"><w:multiLevelType w:val="hybridMultilevel"/>{bullets}</w:abstractNum>'
           f'<w:abstractNum w:abstractNumId="{NUM_DECIMAL}"><w:multiLevelType w:val="hybridMultilevel"/>{decimal}</w:abstractNum>')
    for num_id, abstract in nums:
        xml += (f'<w:num w:numId="{num_id}"><w:abstractNumId w:val="{abstract}"/>'
                '<w:lvlOverride w:ilvl="0"><w:startOverride w:val="1"/></w:lvlOverride></w:num>')
    assert original.rstrip().endswith("/>") and "<w:abstractNum" not in original, "unexpected numbering.xml"
    return original.rstrip()[:-2] + ">" + xml + "</w:numbering>"


def main():
    b = Builder()
    b.page_break()
    b.markdown((DOCS / "ex00.md").read_text())
    b.page_break()
    b.heading(1, "Anexos – arquivos de evidência")
    for rel in APPENDIX:
        b.heading(2, f"`{rel}`")
        b.code((ROOT / rel).read_text().rstrip("\n").split("\n"))

    src = zipfile.ZipFile(TEMPLATE)
    parts = {n: src.read(n) for n in src.namelist()}

    doc = parts["word/document.xml"].decode()
    for old, new in COVER.items():
        tag = f'<w:t xml:space="preserve">{escape(old)}</w:t>'
        assert doc.count(tag) == 1, f"cover text not found: {old!r}"
        doc = doc.replace(tag, f'<w:t xml:space="preserve">{escape(new)}</w:t>')
    # the template ends with a stray paragraph containing just "L": drop it
    doc, n = re.subn(r'<w:p [^>]*w14:paraId="00000019">.*?</w:p>', "", doc)
    assert n == 1
    doc = doc.replace("<w:sectPr>", "".join(b.body) + "<w:sectPr>", 1)
    parts["word/document.xml"] = doc.encode()

    rels = parts["word/_rels/document.xml.rels"].decode()
    new_rels = "".join(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="media/{media}"/>'
                       for rid, media, _ in b.images)
    parts["word/_rels/document.xml.rels"] = rels.replace("</Relationships>", new_rels + "</Relationships>").encode()
    parts["word/numbering.xml"] = numbering_xml(parts["word/numbering.xml"].decode(), b.nums).encode()
    for _, media, path in b.images:
        parts[f"word/media/{media}"] = path.read_bytes()

    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", parts.pop("[Content_Types].xml"))
        for name, data in parts.items():
            z.writestr(name, data)
    print(OUT, OUT.stat().st_size, f"{len(b.images)} images")


if __name__ == "__main__":
    main()
