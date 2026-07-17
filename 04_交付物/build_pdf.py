# -*- coding: utf-8 -*-
"""将开题报告 Markdown 转为排版干净的 PDF（中文，零系统依赖）。"""
import re, os
from fpdf import FPDF

SRC = r"F:/飞书AI先锋大赛_星迈创新/开题报告与方案框架.md"
OUT = r"F:/飞书AI先锋大赛_星迈创新/04_交付物/开题报告.pdf"
FONT = r"C:/Windows/Fonts/simhei.ttf"

PAGE_W, PAGE_H = 210, 297
L, R, T = 18, 18, 18
CONTENT_W = PAGE_W - L - R

class PDF(FPDF):
    def header(self):
        if self.page_no() == 1:
            return
        self.set_font("simhei", "", 8)
        self.set_text_color(150, 150, 150)
        self.set_y(10)
        self.cell(0, 6, "2026 AI 先锋未来人才大赛 · 星迈创新（Beatbot）开题报告", align="C")
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-12)
        self.set_font("simhei", "", 8)
        self.set_text_color(150, 150, 150)
        self.cell(0, 6, f"第 {self.page_no()} 页", align="C")
        self.set_text_color(0, 0, 0)

pdf = PDF(format="A4", unit="mm")
pdf.set_margins(L, T, R)
pdf.set_auto_page_break(True, margin=15)
pdf.add_font("simhei", "", FONT)
pdf.add_font("simhei", "B", FONT)  # 同一文件，避免 markdown 粗体报错
pdf.set_title("星迈创新 开题报告与方案框架")

def gap(mm):
    pdf.set_y(pdf.get_y() + mm)

def draw_heading(text, level):
    text = text.strip()
    if level == 1:
        size, color, before, after = 17, (18, 38, 78), 2, 7
    elif level == 2:
        size, color, before, after = 13.5, (28, 58, 110), 6, 3.5
    else:
        size, color, before, after = 11.5, (45, 45, 45), 4, 2.5
    gap(before)
    pdf.set_font("simhei", "B", size)
    pdf.set_text_color(*color)
    pdf.multi_cell(CONTENT_W, size * 0.55 + 2, text, new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    if level <= 2:
        y = pdf.get_y()
        pdf.set_draw_color(*color)
        pdf.set_line_width(0.4)
        pdf.line(L, y, L + 40, y)
        pdf.set_draw_color(0, 0, 0)
    gap(after)

def draw_paragraph(text):
    gap(1.5)
    pdf.set_font("simhei", "", 10.5)
    pdf.set_text_color(25, 25, 25)
    pdf.multi_cell(CONTENT_W, 5.6, text, markdown=True, new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    gap(1.5)

def draw_quote(text):
    gap(2)
    y0 = pdf.get_y()
    pdf.set_draw_color(120, 140, 180)
    pdf.set_line_width(0.8)
    pdf.line(L + 1.5, y0, L + 1.5, y0 + 4)  # 占位，下面按内容高度重画
    pdf.set_font("simhei", "", 9.5)
    pdf.set_text_color(95, 95, 95)
    x = pdf.get_x()
    pdf.set_left_margin(L + 5)
    pdf.multi_cell(CONTENT_W - 5, 5.0, text, markdown=True, new_x="LMARGIN", new_y="NEXT")
    pdf.set_left_margin(L)
    pdf.set_text_color(0, 0, 0)
    y1 = pdf.get_y()
    pdf.set_draw_color(120, 140, 180)
    pdf.line(L + 1.5, y0, L + 1.5, y1)
    pdf.set_draw_color(0, 0, 0)
    gap(2)

def draw_code(text):
    gap(2)
    pdf.set_font("simhei", "", 9)
    pdf.set_fill_color(242, 244, 248)
    pdf.set_text_color(40, 50, 70)
    pdf.multi_cell(CONTENT_W, 4.6, text, fill=True, new_x="LMARGIN", new_y="NEXT")
    pdf.set_text_color(0, 0, 0)
    gap(2)

def draw_list(items, ordered):
    gap(1.5)
    pdf.set_font("simhei", "", 10.5)
    pdf.set_text_color(25, 25, 25)
    for idx, item in enumerate(items):
        marker = f"{idx+1}. " if ordered else "● "
        avail = CONTENT_W - 6
        pdf.set_x(L + 6)
        pdf.cell(5, 5.4, marker, new_x="RIGHT", new_y="TOP")
        pdf.multi_cell(avail, 5.4, item, markdown=True, new_x="LMARGIN", new_y="NEXT")
        gap(0.6)
    pdf.set_text_color(0, 0, 0)
    gap(1.5)

def draw_table(rows):
    gap(2)
    data = []
    for r in rows:
        cells = [c.strip() for c in r.strip().strip("|").split("|")]
        data.append(cells)
    # 去掉分隔行（全为 --- 的行）
    data = [row for row in data if not all(set(c) <= set("-: ") and c for c in row)]
    ncol = max(len(r) for r in data)
    with pdf.table(col_widths=(1,) * ncol, text_align="LEFT",
                   first_row_as_headings=True,
                   line_height=5.2, width=CONTENT_W) as table:
        for row in data:
            r = table.row()
            for c in row:
                r.cell(c)
    gap(2)

def is_special(s):
    return (s.startswith("#") or s.startswith(">") or s.startswith("```")
            or s.startswith("|") or s.startswith("- ")
            or re.match(r"^\d+\.\s", s))

with open(SRC, encoding="utf-8") as f:
    lines = f.read().split("\n")

pdf.add_page()
i = 0
n = len(lines)
while i < n:
    line = lines[i]
    s = line.strip()
    if s == "":
        i += 1; continue
    if s == "---":
        gap(2)
        y = pdf.get_y()
        pdf.set_draw_color(200, 200, 200)
        pdf.line(L, y, L + CONTENT_W, y)
        pdf.set_draw_color(0, 0, 0)
        gap(2); i += 1; continue
    if s.startswith("```"):
        code = []
        i += 1
        while i < n and lines[i].strip() != "```":
            code.append(lines[i]); i += 1
        i += 1
        draw_code("\n".join(code)); continue
    if s.startswith("#"):
        m = re.match(r"^(#+)\s*(.*)$", s)
        draw_heading(m.group(2), len(m.group(1))); i += 1; continue
    if s.startswith(">"):
        quote = []
        while i < n and lines[i].strip().startswith(">"):
            quote.append(lines[i].strip().lstrip(">").strip()); i += 1
        draw_quote("\n".join(quote)); continue
    if s.startswith("|"):
        rows = []
        while i < n and lines[i].strip().startswith("|"):
            rows.append(lines[i].strip()); i += 1
        draw_table(rows); continue
    if s.startswith("- "):
        items = []
        while i < n and lines[i].strip().startswith("- "):
            items.append(lines[i].strip()[2:]); i += 1
        draw_list(items, ordered=False); continue
    if re.match(r"^\d+\.\s", s):
        items = []
        while i < n and re.match(r"^\d+\.\s", lines[i].strip()):
            items.append(re.sub(r"^\d+\.\s", "", lines[i].strip())); i += 1
        draw_list(items, ordered=True); continue
    # paragraph
    para = [s]; i += 1
    while i < n and lines[i].strip() != "" and not is_special(lines[i].strip()):
        para.append(lines[i].strip()); i += 1
    draw_paragraph(" ".join(para))

pdf.output(OUT)
print("PDF 生成成功:", OUT, os.path.getsize(OUT), "bytes")
