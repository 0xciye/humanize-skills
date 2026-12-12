#!/usr/bin/env python3
"""build the docx fixtures: bad.docx breaks every c1/c2 rule, clean.docx should pass check_docx."""
import re
import shutil
import tempfile
import zipfile
from pathlib import Path

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_COLOR_INDEX
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Mm, Pt, RGBColor

HERE = Path(__file__).parent / "fixtures"


def Shade(cell, fill):
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    cell._tc.get_or_add_tcPr().append(shd)


def MakeBad(path):
    doc = Document()  # letter size, 1 inch margins, calibri theme, blue headings
    doc.add_heading("Báo Cáo Tiến Độ Dự Án", level=1)
    p = doc.add_paragraph()
    r = p.add_run("Trong bối cảnh chuyển đổi số, dự án đóng vai trò quan trọng.")
    r.font.name = "Arial"
    r.font.color.rgb = RGBColor(0xC0, 0x00, 0x00)
    p.add_run(" Chỗ này được tô vàng.").font.highlight_color = WD_COLOR_INDEX.YELLOW
    p.add_run(' Hệ thống gọi là "kho thông minh".')
    table = doc.add_table(rows=2, cols=2)
    table.style = "Table Grid"
    for i, row in enumerate(table.rows):
        for j, cell in enumerate(row.cells):
            cell.text = f"ô {i}{j}"
    Shade(table.rows[0].cells[0], "4472C4")
    Shade(table.rows[0].cells[1], "4472C4")
    doc.save(path)


def MakeClean(path):
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Mm(210), Mm(297)
    sec.top_margin = sec.bottom_margin = Mm(20)
    sec.left_margin, sec.right_margin = Mm(30), Mm(15)
    doc.add_heading("I. Tiến độ dự án", level=1)
    p = doc.add_paragraph("Dự án hoàn thành 3 trên 5 hạng mục trong tháng 11/2026.")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.first_line_indent = Mm(10)
    for r in p.runs:
        r.font.size = Pt(13)
    table = doc.add_table(rows=2, cols=2)
    table.style = "Table Grid"
    for i, row in enumerate(table.rows):
        for j, cell in enumerate(row.cells):
            cell.text = f"ô {i}{j}"
    doc.save(path)
    Sanitize(path)


def Sanitize(path):
    # strip every color, highlight, shading and font from styles/theme, then force times new roman
    tmp = Path(tempfile.mkdtemp()) / "x.docx"
    with zipfile.ZipFile(path) as src, zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as dst:
        for item in src.infolist():
            data = src.read(item.filename)
            if item.filename == "word/styles.xml":
                s = data.decode("utf-8")
                s = re.sub(r"<w:color [^>]*/>", "", s)
                s = re.sub(r"<w:shd [^>]*/>", "", s)
                s = re.sub(r"<w:highlight [^>]*/>", "", s)
                s = re.sub(r'(<w:(?:top|left|bottom|right|insideH|insideV|start|end)\b[^>]*?) w:color="[^"]*"', r'\1 w:color="000000"', s)
                s = re.sub(r"<w:rFonts [^>]*/>", "", s)
                tnr = '<w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/>'
                s = re.sub(r"<w:rPrDefault><w:rPr>", "<w:rPrDefault><w:rPr>" + tnr, s)
                data = s.encode("utf-8")
            elif re.match(r"word/theme/theme\d*\.xml$", item.filename):
                s = data.decode("utf-8")
                s = re.sub(r'<a:latin typeface="[^"]*"', '<a:latin typeface="Times New Roman"', s)
                data = s.encode("utf-8")
            dst.writestr(item, data)
    shutil.move(tmp, path)


if __name__ == "__main__":
    MakeBad(HERE / "bad.docx")
    MakeClean(HERE / "clean.docx")
    print("wrote", HERE / "bad.docx", HERE / "clean.docx")
