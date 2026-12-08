# -*- coding: utf-8 -*-
"""Собирает итоговый DOCX с ответами на 57 вопросов по основам программирования (C#)."""

import glob
import importlib
import os
import sys

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

HERE = os.path.dirname(os.path.abspath(__file__))
CONTENT_DIR = os.path.join(HERE, "content")
sys.path.insert(0, CONTENT_DIR)
sys.path.insert(0, HERE)

from glossary import GLOSSARY  # noqa: E402

BODY = "Times New Roman"
MONO = "Consolas"
ACCENT = RGBColor(0x14, 0x2A, 0x4A)


def load_content():
    questions = []
    for path in sorted(glob.glob(os.path.join(CONTENT_DIR, "cs_q*.py"))):
        name = os.path.splitext(os.path.basename(path))[0]
        module = importlib.import_module(name)
        questions.extend(module.CONTENT)
    questions.sort(key=lambda q: q["n"])
    return questions


QUESTIONS = load_content()


def load_extra():
    path = os.path.join(CONTENT_DIR, "cs_extra.py")
    if not os.path.exists(path):
        return []
    module = importlib.import_module("cs_extra")
    return sorted(module.CONTENT, key=lambda q: q["n"])


EXTRA = load_extra()


def shade(paragraph, fill="F3F5F8"):
    ppr = paragraph._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    ppr.append(shd)


def page_number(paragraph):
    paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = paragraph.add_run()
    run.font.name = BODY
    run.font.size = Pt(10)
    begin = OxmlElement("w:fldChar")
    begin.set(qn("w:fldCharType"), "begin")
    instr = OxmlElement("w:instrText")
    instr.set(qn("xml:space"), "preserve")
    instr.text = "PAGE"
    end = OxmlElement("w:fldChar")
    end.set(qn("w:fldCharType"), "end")
    run._r.append(begin)
    run._r.append(instr)
    run._r.append(end)


def setup(doc):
    st = doc.styles["Normal"]
    st.font.name = BODY
    st.font.size = Pt(11.5)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), BODY)
    pf = st.paragraph_format
    pf.line_spacing = 1.12
    pf.space_after = Pt(5)
    pf.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY

    h = doc.styles["Heading 1"]
    h.font.name = BODY
    h.font.size = Pt(13.5)
    h.font.bold = True
    h.font.color.rgb = ACCENT
    h.paragraph_format.space_before = Pt(0)
    h.paragraph_format.space_after = Pt(8)
    h.paragraph_format.keep_with_next = True
    h.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT

    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21), Cm(29.7)
    sec.left_margin, sec.right_margin = Cm(2.2), Cm(1.7)
    sec.top_margin, sec.bottom_margin = Cm(1.9), Cm(1.9)
    page_number(sec.footer.paragraphs[0])


def title_page(doc):
    for _ in range(4):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("ОСНОВЫ ПРОГРАММИРОВАНИЯ")
    r.font.size = Pt(28)
    r.bold = True
    r.font.color.rgb = ACCENT

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Язык C#")
    r.font.size = Pt(20)
    r.bold = True

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Ответы на экзаменационные вопросы")
    r.font.size = Pt(17)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("57 вопросов · объяснения простыми словами · примеры кода · "
                  "словарь терминов")
    r.font.size = Pt(11.5)
    r.italic = True

    for _ in range(6):
        doc.add_paragraph()

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Учебный год 2026/2027")
    r.font.size = Pt(12)

    doc.add_page_break()


def intro(doc):
    doc.add_heading("Как читать этот документ", level=1)

    items = [
        ("Простыми словами.",
         " Каждый ответ начинается с короткого объяснения по существу — оно задаёт "
         "общую картину, даже если отдельные детали пока непонятны."),
        ("Термины по ходу.",
         " Новые понятия выделены отдельными абзацами с жирным термином и "
         "определением. Полный список — в словаре в конце документа."),
        ("Примеры кода.",
         " Код на C# снабжён русскими комментариями. Законченные примеры (класс "
         "Program с методом Main) запускаются в консольном приложении Visual Studio, "
         "WinForms-примеры — в проекте Windows Forms; короткие фрагменты вставляются "
         "внутрь метода Main."),
        ("Коротко для ответа.",
         " В конце каждого вопроса — 4–6 тезисов: это каркас ответа на экзамене, "
         "к которому затем добавляются детали из основного текста."),
        ("Дополнительные вопросы.",
         " Отдельный раздел в конце: вопросы, которые могут спросить сверх "
         "основного списка. Сейчас в нём один вопрос — про статический конструктор."),
    ]
    for head, tail in items:
        p = doc.add_paragraph()
        r = p.add_run(head)
        r.bold = True
        p.add_run(tail)

    doc.add_page_break()


def contents(doc):
    doc.add_heading("Содержание", level=1)
    for q in QUESTIONS:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.left_indent = Cm(0.9)
        p.paragraph_format.first_line_indent = Cm(-0.9)
        r = p.add_run(f"{q['n']}. {q['title']}")
        r.font.size = Pt(10.5)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.left_indent = Cm(0.9)
    p.paragraph_format.first_line_indent = Cm(-0.9)
    r = p.add_run("Дополнительные вопросы")
    r.font.size = Pt(10.5)
    r.bold = True

    for q in EXTRA:
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.left_indent = Cm(1.6)
        p.paragraph_format.first_line_indent = Cm(-0.7)
        r = p.add_run(f"Д{q['n']}. {q['title']}")
        r.font.size = Pt(10.5)

    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.left_indent = Cm(0.9)
    p.paragraph_format.first_line_indent = Cm(-0.9)
    r = p.add_run("Словарь терминов")
    r.font.size = Pt(10.5)
    r.bold = True

    doc.add_page_break()


def add_code(doc, code):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.6)
    pf.right_indent = Cm(0.2)
    pf.space_before = Pt(4)
    pf.space_after = Pt(8)
    pf.line_spacing = 1.0
    pf.keep_together = True
    pf.alignment = WD_ALIGN_PARAGRAPH.LEFT
    shade(p)
    lines = code.split("\n")
    for i, line in enumerate(lines):
        r = p.add_run(line)
        r.font.name = MONO
        r.font.size = Pt(8.5)
        r._element.rPr.rFonts.set(qn("w:eastAsia"), MONO)
        if i < len(lines) - 1:
            r.add_break()


def heading(doc, text, page_break=True):
    h = doc.add_heading(text, level=1)
    h.paragraph_format.page_break_before = page_break
    h.paragraph_format.space_before = Pt(0)
    ppr = h._p.get_or_add_pPr()
    borders = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "6")
    bottom.set(qn("w:space"), "4")
    bottom.set(qn("w:color"), "B8C4D4")
    borders.append(bottom)
    ppr.append(borders)
    return h


def add_question(doc, q, page_break=True, prefix=""):
    heading(doc, f"{prefix}{q['n']}. {q['title']}", page_break=page_break)

    for kind, payload in q["blocks"]:
        if kind == "lead":
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(0)
            r = p.add_run("Простыми словами. ")
            r.bold = True
            r.italic = True
            r2 = p.add_run(payload)
            r2.italic = True
        elif kind == "p":
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(0.8)
            p.add_run(payload)
        elif kind == "def":
            term, text = payload
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.left_indent = Cm(0.8)
            p.paragraph_format.space_after = Pt(6)
            r = p.add_run(term + " — ")
            r.bold = True
            p.add_run(text)
        elif kind == "b":
            p = doc.add_paragraph()
            p.paragraph_format.first_line_indent = Cm(0)
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            r = p.add_run("Коротко для ответа:")
            r.bold = True
            for item in payload:
                bp = doc.add_paragraph(f"— {item}", style="List Paragraph")
                bp.paragraph_format.left_indent = Cm(0.9)
                bp.paragraph_format.first_line_indent = Cm(0)
                bp.paragraph_format.space_after = Pt(2)
                bp.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.LEFT
        elif kind == "code":
            add_code(doc, payload)
        else:
            raise ValueError(f"неизвестный блок {kind!r} в вопросе {q['n']}")


def add_extra_section(doc):
    heading(doc, "Дополнительные вопросы")
    if not EXTRA:
        p = doc.add_paragraph()
        r = p.add_run("Раздел пока пуст — сюда будут добавляться дополнительные вопросы "
                      "по мере их появления.")
        r.italic = True
        r.font.size = Pt(11)
        return
    for i, q in enumerate(EXTRA):
        add_question(doc, q, page_break=(i > 0), prefix="Д")


def add_glossary(doc):
    heading(doc, "Словарь терминов")
    for term, text in sorted(GLOSSARY, key=lambda item: item[0].lower()):
        p = doc.add_paragraph()
        p.paragraph_format.first_line_indent = Cm(0)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
        r = p.add_run(term + " — ")
        r.bold = True
        p.add_run(text)


def main():
    numbers = [q["n"] for q in QUESTIONS]
    expected = list(range(1, 58))
    if numbers != expected:
        missing = sorted(set(expected) - set(numbers))
        extra = sorted(set(numbers) - set(expected))
        raise SystemExit(f"состав вопросов неверный: нет {missing}, лишние {extra}")

    doc = Document()
    setup(doc)
    title_page(doc)
    intro(doc)
    contents(doc)
    for q in QUESTIONS:
        add_question(doc, q)
    add_extra_section(doc)
    add_glossary(doc)

    doc.core_properties.title = "Основы программирования (C#): ответы на экзаменационные вопросы"
    doc.core_properties.author = "Учебные материалы"
    out = os.path.join(os.path.dirname(HERE),
                       "Ответы_на_экзамен_по_Основам_программирования_2026_2027.docx")
    doc.save(out)
    print("saved:", out)
    print("вопросов:", len(QUESTIONS), "терминов:", len(GLOSSARY))


if __name__ == "__main__":
    main()
