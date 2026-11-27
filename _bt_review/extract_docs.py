from docx import Document
import os, zipfile, shutil

files = [
  r"C:\Users\ADMIN\Downloads\BT05_05.docx",
  r"C:\Users\ADMIN\Downloads\BT06_Nhom05.docx",
  r"C:\Users\ADMIN\Downloads\BT06_So_do_tuan_tu_he_thong.docx",
]
out = r"C:\Users\ADMIN\AndroidStudioProjects\DoAn_LTAndroi\_bt_review"
os.makedirs(out, exist_ok=True)

def dump_doc(path):
    name = os.path.splitext(os.path.basename(path))[0]
    doc = Document(path)
    lines = []
    for p in doc.paragraphs:
        t = p.text.strip()
        if t:
            style = p.style.name if p.style else ''
            lines.append(f"[{style}] {t}")
    for ti, table in enumerate(doc.tables):
        lines.append(f"\n=== TABLE {ti+1} ({len(table.rows)}x{len(table.columns)}) ===")
        for ri, row in enumerate(table.rows):
            cells = [c.text.strip().replace('\n', ' | ') for c in row.cells]
            lines.append(f"R{ri}: " + " || ".join(cells))
    txt_path = os.path.join(out, f"{name}_full.txt")
    with open(txt_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines))
    print(f"TEXT {name}: {len(lines)} lines -> {txt_path}")

    media_dir = os.path.join(out, f"{name}_media")
    if os.path.exists(media_dir):
        shutil.rmtree(media_dir)
    os.makedirs(media_dir, exist_ok=True)
    with zipfile.ZipFile(path) as z:
        medias = [n for n in z.namelist() if n.startswith('word/media/')]
        for m in medias:
            dest = os.path.join(media_dir, os.path.basename(m))
            with z.open(m) as src, open(dest, 'wb') as dst:
                dst.write(src.read())
            print(f"  IMAGE {os.path.basename(m)} size={os.path.getsize(dest)}")
        others = [n for n in z.namelist() if any(x in n.lower() for x in ('diagram', 'chart', 'drawing', 'embeddings'))]
        print(f"  other: {others}")
    print(f"  inline_shapes={len(doc.inline_shapes)}")

for f in files:
    dump_doc(f)
