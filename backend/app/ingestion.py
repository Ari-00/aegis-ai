from pathlib import Path
import fitz, io, os, zipfile, hashlib, re, uuid
from docx import Document
from .retrieval import index
from . import cloud


def ocr_data():
    """Use PyMuPDF's embedded Tesseract engine with local English language data."""
    candidates = [
        str(Path(__file__).resolve().parents[1] / "tessdata"),
        os.getenv("TESSDATA_PREFIX"), os.getenv("AEGIS_TESSDATA"),
        "/usr/share/tesseract-ocr/5/tessdata", "/usr/share/tessdata",
        str(Path(os.getenv("ProgramFiles", "C:/Program Files")) / "Tesseract-OCR/tessdata"),
        str(Path(os.getenv("LOCALAPPDATA", ".")) / "Programs/Tesseract-OCR/tessdata"),
        str(Path(__file__).resolve().parents[2] / "models/tessdata"),
    ]
    if os.getenv("OCR") != "0":
        for path in candidates:
            if path and (Path(path) / "eng.traineddata").is_file():
                return path
    return None


def read_scan(page):
    path = ocr_data()
    if not path:
        raise ValueError("English OCR language data is missing.")
    rect = page.rect
    if min(rect.width,rect.height)<=0 or max(rect.width,rect.height)>4200:
        raise ValueError("Page dimensions outside OCR limits.")
    dpi=min(220,int(72*(10_000_000/(rect.width*rect.height))**0.5))
    text_page=page.get_textpage_ocr(language="eng", full=True, dpi=dpi, tessdata=path)
    return page.get_text(textpage=text_page)


def chunks(data, name, title, doc):
    ext = name.rsplit(".", 1)[-1].lower()
    if not data or len(data) > 8 * 1024**2:
        raise ValueError()
    pages = []
    scanned = set()
    if ext == "pdf" and data.startswith(b"%PDF"):
        with fitz.open(stream=data, filetype="pdf") as pdf:
            if cloud.enabled() and len(pdf) > 25:
                raise ValueError("Cloud PDF page limit")
            if len(pdf) > 150:
                raise ValueError()
            for page in pdf:
                s = page.get_text()
                if not s.strip():
                    s = read_scan(page)
                    scanned.add(page.number + 1)
                if not s.strip():
                    raise ValueError()
                pages.append((page.number + 1, s))
    elif ext == "docx":
        with zipfile.ZipFile(io.BytesIO(data)) as z:
            if sum(a.file_size for a in z.infolist()) > 32 * 1024**2:
                raise ValueError()
        d = Document(io.BytesIO(data))
        pages = [
            (
                None,
                "\n".join(
                    [p.text for p in d.paragraphs]
                    + [
                        " | ".join(c.text for c in r.cells)
                        for t in d.tables
                        for r in t.rows
                    ]
                ),
            )
        ]
    elif ext in ("txt", "md") and b"\0" not in data:
        pages = [(None, data.decode("utf-8-sig"))]
    else:
        raise ValueError()
    rows = []
    for p, s in pages:
        for line in s.splitlines():
            line = line.strip()
            for j in range(0, len(line), 750):
                if len(rows) >= (160 if cloud.enabled() else 500):
                    raise ValueError()
                rows.append(
                    dict(
                        id=doc + "-" + str(len(rows) + 1),
                        doc=doc,
                        title=title,
                        page=p,
                        **({"ocr": True} if p in scanned else {}),
                        section=len(rows) + 1,
                        text=line[j : j + 750],
                    )
                )
    if not rows:
        raise ValueError()
    return rows
