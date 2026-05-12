from reportlab.pdfgen import canvas

def generate_pdf_report(data, filename="report.pdf"):
    c = canvas.Canvas(filename)
    c.drawString(100, 800, "SpecterTrace Intelligence Report")
    y = 760
    for k, v in data.items():
        c.drawString(80, y, f"{k}: {v}")
        y -= 20
    c.save()