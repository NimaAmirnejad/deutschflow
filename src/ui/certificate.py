"""Dependency-free certificate export.

A tiny PDF writer is used instead of reportlab/fpdf so the project stays at a
single dependency (Streamlit) and remains 100% free. The PDF uses the standard
Helvetica Type1 font with WinAnsiEncoding, which is available in every viewer.
"""

from __future__ import annotations

from datetime import date
from typing import Any


def _clean(text: str) -> str:
    return str(text).encode("latin-1", "replace").decode("latin-1")


def _escape(text: str) -> str:
    return _clean(text).replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def _draw(text: str, x: int, y: int, size: int, font: str = "F1", color: tuple[float, float, float] = (0.13, 0.13, 0.13)) -> bytes:
    r, g, b = color
    return (
        f"{r:.2f} {g:.2f} {b:.2f} rg\n"
        f"BT\n/{font} {size} Tf\n1 0 0 1 {x} {y} Tm\n({_escape(text)}) Tj\nET\n"
    ).encode("latin-1")


def build_certificate_pdf(
    name: str,
    cefr: str,
    xp: int,
    completed: int,
    total: int,
    streak: int,
    issued: str | None = None,
) -> bytes:
    """Return a valid one-page A4 PDF as bytes."""
    issued = issued or date.today().isoformat()
    green = (0.18, 0.49, 0.20)
    dark = (0.13, 0.13, 0.13)
    grey = (0.42, 0.42, 0.42)

    stream = b"".join(
        [
            _draw("DEUTSCHFLOW", 70, 760, 13, "F2", green),
            _draw("Certificate of Completion", 70, 712, 25, "F2", dark),
            _draw("_" * 62, 70, 696, 8, "F1", green),
            _draw("This certifies that", 70, 655, 12, "F1", grey),
            _draw(name or "Demo Learner", 70, 615, 26, "F2", dark),
            _draw("has completed the real-world German practice programme", 70, 580, 12, "F1", dark),
            _draw("for everyday situations at CEFR level A1-A2.", 70, 560, 12, "F1", dark),
            _draw("Estimated CEFR level", 70, 505, 10, "F1", grey),
            _draw(cefr, 70, 483, 17, "F2", green),
            _draw("Scenarios completed", 270, 505, 10, "F1", grey),
            _draw(f"{completed} of {total}", 270, 483, 17, "F2", green),
            _draw("Total XP", 430, 505, 10, "F1", grey),
            _draw(str(xp), 430, 483, 17, "F2", green),
            _draw("Practice streak", 70, 430, 10, "F1", grey),
            _draw(f"{streak} days", 70, 408, 17, "F2", green),
            _draw("Issued", 270, 430, 10, "F1", grey),
            _draw(issued, 270, 408, 17, "F2", green),
            _draw("_" * 62, 70, 360, 8, "F1", green),
            _draw("Grounded in Vygotsky (scaffolding), Krashen (comprehensible input)", 70, 330, 10, "F1", grey),
            _draw("and Swain (comprehensible output).", 70, 312, 10, "F1", grey),
            _draw("DeutschFlow - real-world German, one conversation at a time.", 70, 70, 10, "F1", grey),
        ]
    )

    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 595 842] "
        b"/Resources << /Font << /F1 4 0 R /F2 5 0 R >> >> /Contents 6 0 R >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica /Encoding /WinAnsiEncoding >>",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica-Bold /Encoding /WinAnsiEncoding >>",
        f"<< /Length {len(stream)} >>\nstream\n".encode("ascii") + stream + b"endstream",
    ]

    buf = bytearray(b"%PDF-1.4\n%\xe2\xe3\xcf\xd3\n")
    offsets: list[int] = []
    for number, body in enumerate(objects, start=1):
        offsets.append(len(buf))
        buf.extend(f"{number} 0 obj\n".encode("ascii"))
        buf.extend(body)
        buf.extend(b"\nendobj\n")

    xref_pos = len(buf)
    buf.extend(f"xref\n0 {len(objects) + 1}\n".encode("ascii"))
    buf.extend(b"0000000000 65535 f \n")
    for offset in offsets:
        buf.extend(f"{offset:010d} 00000 n \n".encode("ascii"))
    buf.extend(
        f"trailer\n<< /Size {len(objects) + 1} /Root 1 0 R >>\n"
        f"startxref\n{xref_pos}\n%%EOF\n".encode("ascii")
    )
    return bytes(buf)


def build_certificate_html(
    name: str,
    cefr: str,
    xp: int,
    completed: int,
    total: int,
    streak: int,
) -> str:
    """Printable HTML fallback if a browser blocks binary downloads."""
    return f"""<!doctype html>
<html><head><meta charset="utf-8"><title>DeutschFlow Certificate</title>
<style>
body {{ font-family: system-ui, sans-serif; margin: 8% 10%; color: #202020; }}
h1 {{ color: #2E7D32; letter-spacing: .08em; font-size: 16px; }}
h2 {{ font-size: 30px; margin-bottom: 40px; }}
.name {{ font-size: 34px; font-weight: 700; margin: 24px 0; }}
.grid {{ display: flex; gap: 48px; margin-top: 36px; }}
.grid div span {{ display: block; color: #666; font-size: 12px; }}
.grid div strong {{ color: #2E7D32; font-size: 22px; }}
footer {{ margin-top: 60px; color: #666; font-size: 12px; }}
</style></head><body>
<h1>DEUTSCHFLOW</h1><h2>Certificate of Completion</h2>
<p>This certifies that</p><div class="name">{name}</div>
<p>has completed the real-world German practice programme for everyday
situations at CEFR level A1-A2.</p>
<div class="grid">
  <div><span>Estimated CEFR level</span><strong>{cefr}</strong></div>
  <div><span>Scenarios completed</span><strong>{completed} / {total}</strong></div>
  <div><span>Total XP</span><strong>{xp}</strong></div>
  <div><span>Practice streak</span><strong>{streak} days</strong></div>
</div>
<footer>Grounded in Vygotsky, Krashen and Swain. Issued {date.today().isoformat()}.</footer>
</body></html>"""


def certificate_filename(name: str) -> str:
    safe = "".join(ch if ch.isalnum() else "-" for ch in name.strip()).strip("-")
    return f"DeutschFlow-Certificate-{safe or 'Learner'}.pdf"
