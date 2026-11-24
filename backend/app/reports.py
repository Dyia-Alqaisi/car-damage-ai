from io import BytesIO
from textwrap import wrap

from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def report_pdf(payload: dict) -> bytes:
    stream = BytesIO()
    pdf = canvas.Canvas(stream, pagesize=A4)
    pdf.setTitle(f"Claim {payload['id']}")
    y = 800

    def line(value):
        nonlocal y
        for fragment in wrap(str(value), width=95) or [""]:
            if y < 50:
                pdf.showPage()
                y = 800
            pdf.drawString(40, y, fragment)
            y -= 16

    line("Motor damage assessment - indicative estimate")
    for key in ("id", "status", "created_at", "model_version", "pricing_version"):
        line(f"{key}: {payload[key]}")
    car = payload["car"]
    line(f"Car: {car['make']} {car['model']} {car['year']} ({car['car_class']})")
    estimate = payload["estimate"]
    if estimate["prices_are_demo"]:
        line("DEMO PRICES - synthetic examples, NOT real Jordanian garage prices")
    for item in estimate["lines"]:
        line(f"{item['part']} / {', '.join(item['damages'])} / {item['severity']} / {item['decision']}: {item['cost_low']} - {item['cost_high']} JOD")
    line(f"Priced subtotal: {estimate['total_low']} - {estimate['total_high']} JOD")
    for warning in estimate["warnings"]:
        line(warning)
    for signal in payload["review_signals"]:
        line(f"Review signal ({signal['code']}): {signal['message']}")
    line("A human reviewer makes the final decision. Signals are not findings of wrongdoing.")
    pdf.save()
    return stream.getvalue()
