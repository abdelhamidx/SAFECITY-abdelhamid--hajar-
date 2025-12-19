from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

def build_pdf(title: str, lines: list[str]) -> bytes:
    """
    Génère un PDF simple et propre.
    """
    buffer = BytesIO()
    c = canvas.Canvas(buffer, pagesize=A4)
    width, height = A4

    y = height - 60
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, y, title)
    y -= 30

    c.setFont("Helvetica", 11)
    for line in lines:
        # wrap simple
        for chunk in _wrap(line, 95):
            if y < 60:
                c.showPage()
                c.setFont("Helvetica", 11)
                y = height - 60
            c.drawString(50, y, chunk)
            y -= 16

    c.showPage()
    c.save()
    buffer.seek(0)
    return buffer.read()

def _wrap(text: str, max_len: int) -> list[str]:
    words = text.split()
    out, cur = [], []
    n = 0
    for w in words:
        if n + len(w) + (1 if cur else 0) > max_len:
            out.append(" ".join(cur))
            cur = [w]
            n = len(w)
        else:
            cur.append(w)
            n += len(w) + (1 if cur else 0)
    if cur:
        out.append(" ".join(cur))
    return out
