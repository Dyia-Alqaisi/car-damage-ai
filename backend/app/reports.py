from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.utils import ImageReader
from reportlab.platypus import Flowable, KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


class AnnotatedPhoto(Flowable):
    """Draw stored redacted pixels and vector overlays in photo coordinates."""

    def __init__(self, path: Path | str, damages: list[dict]):
        super().__init__()
        self.image = ImageReader(str(path))
        width, height = self.image.getSize()
        self.scale = min(260 / width, 170 / height)
        self.width, self.height = width * self.scale, height * self.scale
        self.damages = damages

    def draw(self):
        self.canv.drawImage(self.image, 0, 0, self.width, self.height)
        self.canv.saveState()
        self.canv.setStrokeColor(colors.red)
        self.canv.setLineWidth(1.2)
        for damage in self.damages:
            points = damage.get("polygon", [])
            if len(points) < 3:
                continue
            path = self.canv.beginPath()
            x, y = points[0]
            path.moveTo(x * self.scale, self.height - y * self.scale)
            for x, y in points[1:]:
                path.lineTo(x * self.scale, self.height - y * self.scale)
            path.close()
            self.canv.drawPath(path)
        self.canv.restoreState()


def report_pdf(payload: dict, photo_paths: dict[str, Path | str] | None = None) -> bytes:
    """Photo paths come only from authorized database records, never payload URLs."""
    stream = BytesIO()
    styles = getSampleStyleSheet()
    story = []

    def paragraph(value: object, style: str = "BodyText") -> Paragraph:
        return Paragraph(escape(str(value)), styles[style])

    def line(value: object, style: str = "BodyText") -> None:
        story.append(paragraph(value, style))

    estimate = payload["estimate"]
    disclaimer = ("DEMO PRICES - synthetic examples, NOT real Jordanian garage prices"
                  if estimate["prices_are_demo"] else "Indicative estimate - human review required")

    def page_header(pdf, doc):
        pdf.saveState()
        pdf.setFillColor(colors.darkred)
        pdf.setFont("Helvetica-Bold", 10)
        pdf.drawString(40, A4[1] - 32, disclaimer)
        pdf.setFillColor(colors.black)
        pdf.setFont("Helvetica", 8)
        pdf.drawRightString(A4[0] - 40, 24, f"Page {doc.page}")
        pdf.restoreState()

    line("Motor damage assessment - indicative estimate", "Heading1")
    for key in ("id", "status", "created_at", "model_version", "pricing_version"):
        line(f"{key}: {payload[key]}")
    car = payload["car"]
    line(f"Car: {car['make']} {car['model']} {car['year']} ({car['car_class']})")
    line("Estimate lines", "Heading2")
    rows = [[paragraph(v) for v in ("Part / damage", "Severity", "Decision", "Range (JOD)")]]
    for item in estimate["lines"]:
        cost = ("Unpriced" if item["cost_low"] is None else
                f"{item['cost_low']:.2f} - {item['cost_high']:.2f}")
        if item.get("needs_expert_confirmation") and item["cost_low"] is not None:
            cost += " (priced - needs expert confirmation)"
        rows.append([paragraph(f"{item['part']} / {', '.join(item['damages'])}"),
                     paragraph(item["severity"]), paragraph(item["decision"]), paragraph(cost)])
    table = Table(rows, colWidths=[195, 65, 100, 143], repeatRows=1, hAlign="LEFT")
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), .4, colors.grey),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    story.append(table)
    line(f"Priced subtotal: {estimate['total_low']} - {estimate['total_high']} JOD")
    for warning in estimate["warnings"]:
        line(warning)
    line("Stored blurred photos - damage polygons in red", "Heading2")
    for photo in payload.get("photos", []):
        group = [paragraph(f"Photo: {photo['photo_id']}")]
        path = (photo_paths or {}).get(photo["photo_id"])
        if path is not None and Path(path).is_file():
            group.append(AnnotatedPhoto(path, photo["damages"]))
        else:
            group.append(paragraph("Stored photo unavailable."))
        group.append(Spacer(1, 10))
        story.append(KeepTogether(group))
    for signal in payload["review_signals"]:
        line(f"Review signal ({signal['code']}): {signal['message']}")
    line("A human reviewer makes the final decision. Signals are not findings of wrongdoing.")
    doc = SimpleDocTemplate(stream, pagesize=A4, leftMargin=40, rightMargin=40,
                            topMargin=55, bottomMargin=40, title=f"Claim {payload['id']}")
    doc.build(story, onFirstPage=page_header, onLaterPages=page_header)
    return stream.getvalue()
