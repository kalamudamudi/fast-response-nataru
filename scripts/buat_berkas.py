"""Ubah keluaran laporan_harian.py menjadi laporan.docx dan paparan.pptx, siap diunggah ke Drive.

Dipakai di sesi cloud: kedua berkas diunggah dengan Drive create_file (otomatis menjadi Google Docs/Slides),
sehingga update_doc dan update_presentation tidak perlu dikirimi JSON yang panjang.
Butuh LibreOffice (soffice), python-docx, dan python-pptx.

Pemakaian: python3 -I buat_berkas.py OUT_DIR
"""
import json
import os
import subprocess
import sys

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt as DPt
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Emu, Pt

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rapikan_doc import LEBAR_HALAMAN, POLA  # noqa: E402


def buat_docx(out):
    subprocess.run(["soffice", "--headless", "--infilter=HTML (StarWriter)", "--convert-to",
                    "docx:MS Word 2007 XML", "--outdir", out, os.path.join(out, "laporan.html")],
                   check=True, stdout=subprocess.DEVNULL)
    path = os.path.join(out, "laporan.docx")
    d = Document(path)
    for s in d.sections:
        s.page_width, s.page_height = DPt(595), DPt(842)
        s.left_margin = s.right_margin = s.top_margin = s.bottom_margin = DPt(72)
    for p in d.paragraphs:
        if p.text.startswith("Laporan update yang diterima"):
            p.paragraph_format.keep_with_next = True
        if p.style.name.startswith("Heading"):
            p.paragraph_format.keep_with_next = True
            for r in p.runs:
                r.font.color.rgb = None
    for t in d.tables:
        pct = POLA.get((t.cell(0, 0).text.strip(), len(t.columns)))
        t.alignment = WD_TABLE_ALIGNMENT.LEFT
        t.autofit = False
        for i, row in enumerate(t.rows):
            pr = row._tr.get_or_add_trPr()
            pr.append(OxmlElement("w:cantSplit"))
            if i == 0:
                pr.append(OxmlElement("w:tblHeader"))
            for c, w in zip(row.cells, pct or []):
                c.width = DPt(LEBAR_HALAMAN * w / 100)
        if pct:
            tw = t._tbl.tblPr.find(qn("w:tblW"))
            if tw is not None:
                tw.set(qn("w:type"), "dxa")
                tw.set(qn("w:w"), str(LEBAR_HALAMAN * 20))
            for g, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), pct):
                g.set(qn("w:w"), str(int(LEBAR_HALAMAN * w / 100 * 20)))
    d.save(path)


def warna(o):
    c = o.get("opaqueColor", o)["rgbColor"]
    return RGBColor(*(round(c[k] * 255) for k in ("red", "green", "blue")))


def isi(fill, props):
    fill.solid()
    fill.fore_color.rgb = warna(props["solidFill"]["color"])


def gaya(font, st):
    if "fontFamily" in st:
        font.name = st["fontFamily"]
    if "fontSize" in st:
        font.size = Pt(st["fontSize"]["magnitude"])
    if "bold" in st:
        font.bold = st["bold"]
    if "foregroundColor" in st:
        font.color.rgb = warna(st["foregroundColor"])


def pecah_run(tf, a, z, st):
    """Terapkan gaya pada karakter a..z; run dipecah di batasnya."""
    import copy
    pos = 0
    for p in tf.paragraphs:
        for r in list(p.runs):
            n = len(r.text)
            s, e = max(a - pos, 0), min(z - pos, n)
            if s < e:
                txt = r.text
                for bag, kena in ((txt[:s], False), (txt[s:e], True), (txt[e:], False)):
                    if bag:
                        baru = copy.deepcopy(r._r)
                        r._r.addprevious(baru)
                        run = next(x for x in p.runs if x._r is baru)
                        run.text = bag
                        if kena:
                            gaya(run.font, st)
                r._r.getparent().remove(r._r)
            pos += n
        pos += 1


def buat_pptx(out):
    pr = Presentation()
    pr.slide_width, pr.slide_height = Emu(9144000), Emu(5143500)
    hal, obj = {}, {}
    rata = {"START": PP_ALIGN.LEFT, "CENTER": PP_ALIGN.CENTER}
    jangkar = {"TOP": MSO_ANCHOR.TOP, "MIDDLE": MSO_ANCHOR.MIDDLE}
    bentuk = {"ROUND_RECTANGLE": MSO_SHAPE.ROUNDED_RECTANGLE, "RECTANGLE": MSO_SHAPE.RECTANGLE}
    for q in json.load(open(os.path.join(out, "slides.json"), encoding="utf-8")):
        (k, v), = q.items()
        if k == "createSlide":
            hal[v["objectId"]] = pr.slides.add_slide(pr.slide_layouts[6])
        elif k == "updatePageProperties":
            isi(hal[v["objectId"]].background.fill, v["pageProperties"]["pageBackgroundFill"])
        elif k in ("createShape", "createTable"):
            ep = v["elementProperties"]
            sh = hal[ep["pageObjectId"]].shapes
            kotak = [Emu(int(x)) for x in (ep["transform"]["translateX"], ep["transform"]["translateY"],
                                           ep["size"]["width"]["magnitude"], ep["size"]["height"]["magnitude"])]
            if k == "createTable":
                o = sh.add_table(v["rows"], v["columns"], *kotak)
                tp = o._element.graphic.graphicData.tbl.tblPr
                tp.set("bandRow", "0")
                tp.set("firstRow", "0")
                tp.find(qn_a("tableStyleId")).text = "{5940675A-B579-460E-94D1-54222C63F5DA}"  # hanya garis kisi
            elif v["shapeType"] == "TEXT_BOX":
                o = sh.add_textbox(*kotak)
            else:
                o = sh.add_shape(bentuk[v["shapeType"]], *kotak)
                o.shadow.inherit = False
            if k == "createShape":
                o.text_frame.word_wrap = True
            o.name = v["objectId"]
            obj[v["objectId"]] = o
        elif k == "updateShapeProperties":
            o, sp = obj[v["objectId"]], v["shapeProperties"]
            o.text_frame.vertical_anchor = jangkar[sp["contentAlignment"]]
            if "shapeBackgroundFill" in sp:
                isi(o.fill, sp["shapeBackgroundFill"])
                o.line.fill.background()
        elif k in ("insertText", "updateTextStyle"):
            o = obj[v["objectId"]]
            loc = v.get("cellLocation")
            tf = o.table.cell(loc["rowIndex"], loc["columnIndex"]).text_frame if loc else o.text_frame
            if k == "insertText":
                tf.text = v["text"]
            elif v["textRange"]["type"] == "ALL":
                for p in tf.paragraphs:
                    for r in p.runs:
                        gaya(r.font, v["style"])
            else:
                pecah_run(tf, v["textRange"]["startIndex"], v["textRange"]["endIndex"], v["style"])
        elif k == "updateParagraphStyle":
            for p in obj[v["objectId"]].text_frame.paragraphs:
                p.alignment = rata[v["style"]["alignment"]]
                p.space_after = Pt(v["style"]["spaceBelow"]["magnitude"])
        elif k == "createParagraphBullets":
            for p in obj[v["objectId"]].text_frame.paragraphs:
                pp = p._p.get_or_add_pPr()
                pp.set("marL", "285750")
                pp.set("indent", "-285750")
                b = pp.makeelement(qn_a("buChar"), {"char": "•"})
                pp.append(b)
        elif k == "updateTableColumnProperties":
            for c in v["columnIndices"]:
                obj[v["objectId"]].table.columns[c].width = Emu(v["tableColumnProperties"]["columnWidth"]["magnitude"])
        elif k == "updateTableCellProperties":
            l, t = v["tableRange"], obj[v["objectId"]].table
            for c in range(l["columnSpan"]):
                isi(t.cell(l["location"]["rowIndex"], l["location"]["columnIndex"] + c).fill,
                    v["tableCellProperties"]["tableCellBackgroundFill"])
        elif k != "deleteObject":
            raise ValueError(k)
    pr.save(os.path.join(out, "paparan.pptx"))


def qn_a(t):
    return "{http://schemas.openxmlformats.org/drawingml/2006/main}" + t


if __name__ == "__main__":
    buat_docx(sys.argv[1])
    buat_pptx(sys.argv[1])
