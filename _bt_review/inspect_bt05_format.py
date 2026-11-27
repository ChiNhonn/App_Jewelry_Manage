from docx import Document
from docx.oxml.ns import qn
from pathlib import Path

path = Path(r"C:\Users\ADMIN\Downloads\BT05_05.docx")
doc = Document(path)

print("=== SECTIONS ===")
for i, s in enumerate(doc.sections):
    print(f"section {i}: page={s.page_width.cm:.2f}x{s.page_height.cm:.2f} cm")
    print(f"  margins LRTB={s.left_margin.cm:.2f},{s.right_margin.cm:.2f},{s.top_margin.cm:.2f},{s.bottom_margin.cm:.2f}")

print("\n=== STYLES USED ===")
styles = {}
for p in doc.paragraphs:
    name = p.style.name if p.style else "?"
    styles[name] = styles.get(name, 0) + 1
print(styles)

print("\n=== FIRST 25 PARAS DETAIL ===")
for i, p in enumerate(doc.paragraphs[:25]):
    t = p.text.strip()
    if not t:
        continue
    runs_info = []
    for r in p.runs:
        font = r.font
        name = font.name
        rPr = r._element.rPr
        east = None
        if rPr is not None and rPr.rFonts is not None:
            east = rPr.rFonts.get(qn("w:eastAsia"))
        runs_info.append({
            "text": r.text[:40],
            "bold": r.bold,
            "italic": r.italic,
            "size": font.size.pt if font.size else None,
            "font": name,
            "eastAsia": east,
            "color": str(font.color.rgb) if font.color and font.color.rgb else None,
        })
    print(f"P{i} style={p.style.name} align={p.alignment} before={p.paragraph_format.space_before} after={p.paragraph_format.space_after}")
    print(f"  text={t[:90]}")
    print(f"  runs={runs_info}")

print("\n=== TABLES ===")
for ti, table in enumerate(doc.tables):
    print(f"Table {ti+1}: {len(table.rows)}x{len(table.columns)} style={table.style.name if table.style else None}")
    # sample first row fonts
    if table.rows:
        cell = table.rows[0].cells[0]
        for r in cell.paragraphs[0].runs:
            print(f"  header run font={r.font.name} size={r.font.size.pt if r.font.size else None} bold={r.bold}")
            break
        # shading?
        tcPr = cell._tc.tcPr
        if tcPr is not None:
            shd = tcPr.find(qn("w:shd"))
            print(f"  header shd={shd.attrib if shd is not None else None}")

print("\n=== DEFAULT STYLE ===")
normal = doc.styles["Normal"]
print("Normal font", normal.font.name, normal.font.size.pt if normal.font.size else None)
