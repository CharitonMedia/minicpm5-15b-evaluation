"""Build blank-slate synthetic originals and extract the labeler's test input."""
import json
from pathlib import Path
import subprocess
from tempfile import TemporaryDirectory

from docx import Document
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen.canvas import Canvas

from doctender_cases import CASES, VOCAB


def text_pdf(path, body):
    pdf = Canvas(str(path), invariant=1)
    text = pdf.beginText(42, 795)
    text.setFont("Helvetica", 10)
    text.setLeading(16)
    for line in body.splitlines():
        text.textLine(line)
    pdf.drawText(text)
    pdf.save()


def extracted_text(case, path):
    kind = case["kind"]
    if kind == "docx":
        doc = Document()
        for line in case["body"].splitlines():
            doc.add_paragraph(line)
        doc.save(path)
        return "\n\n".join(p.text for p in Document(path).paragraphs)
    if kind == "txt":
        path.write_text(case["body"]+"\n")
        return path.read_text()
    if kind == "pdf":
        text_pdf(path, case["body"])
        return subprocess.check_output(["pdftotext","-layout",str(path),"-"],text=True).strip()
    with TemporaryDirectory() as temp:
        root = Path(temp)
        page = Image.new("RGB", (1700, 2200), "white")
        font = ImageFont.truetype("DejaVuSans.ttf",30)
        ImageDraw.Draw(page).multiline_text((115,140),case["body"],font=font,fill="black",spacing=26)
        pdf = Canvas(str(path), pagesize=(612,792), invariant=1)
        pdf.drawImage(ImageReader(page),0,0,612,792)
        pdf.save()
        subprocess.run(["pdftoppm","-r","200","-singlefile","-png",str(path),str(root/"page")],check=True)
        assert not subprocess.check_output(["pdftotext",str(path),"-"],text=True).strip()
        return subprocess.check_output(["tesseract",str(root/"page.png"),"stdout"],text=True).strip()


def main():
    root = Path("fixtures")
    root.mkdir(exist_ok=False)
    cases = []
    for case in CASES:
        folder = root/case["id"]
        folder.mkdir()
        path = folder/case["filename"]
        text = extracted_text(case,path)
        assert case["client"].lower() in text.lower(), case["id"]
        assert len(text.split()) >= 25, case["id"]
        (folder/"extracted.md").write_text(text+"\n")
        cases.append({k:v for k,v in case.items() if k!="body"})
    (root/"answer-key.json").write_text(json.dumps(cases,indent=2)+"\n")
    (root/"vocabulary.json").write_text(json.dumps(VOCAB,indent=2)+"\n")


if __name__ == "__main__":
    main()
