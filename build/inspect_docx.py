from docx import Document

path = "Ответы_на_экзамен_по_Основам_программирования_2026_2027.docx"
doc = Document(path)

paras = doc.paragraphs
headings = [(i, p.text) for i, p in enumerate(paras) if p.style.name == "Heading 1"]
print("paragraphs:", len(paras), "| headings:", len(headings))

text = "\n".join(p.text for p in paras)
print("chars:", len(text), "| words:", len(text.split()))

for idx, h in headings[:3]:
    print("head:", idx, h)
print("head #3 (ожидается вопрос 1):", headings[2][1] if len(headings) > 2 else "-")
print("head #58 (ожидается вопрос 56):", headings[57][1] if len(headings) > 57 else "-")
print("head #59:", headings[58][1] if len(headings) > 58 else "-")
print("head #60:", headings[59][1] if len(headings) > 59 else "-")
print("head #61:", headings[60][1] if len(headings) > 60 else "-")

# проверка, что после «Дополнительные вопросы» идёт пустой блок, затем словарь
for i, p in enumerate(paras):
    if p.text.strip() == "Дополнительные вопросы":
        print("--- extra section context ---")
        for j in range(i, min(i + 3, len(paras))):
            print(repr(paras[j].text[:120]))
    if p.text.strip() == "Словарь терминов":
        print("--- glossary start ---")
        for j in range(i, min(i + 4, len(paras))):
            print(repr(paras[j].text[:120]))

codes = [p for p in paras if p.runs and p.runs[0].font.name == "Consolas"]
print("code blocks:", len(codes))
longest = max((r.text for p in codes for r in p.runs), key=len, default="")
print("longest code line chars:", len(longest))
print("bullets:", sum(1 for p in paras if p.style.name == "List Paragraph"))
