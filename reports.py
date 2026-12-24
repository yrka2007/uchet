from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas


def export_orders_pdf(rows, path="orders_report.pdf"):
    c = canvas.Canvas(path, pagesize=A4)
    c.setFont("Helvetica", 12)
    c.drawString(50, 800, "Отчёт по перевозкам")
    y = 770
    c.setFont("Helvetica", 9)
    for r in rows:
        line = f"{r['order_id']} | {r['station_from']} -> {r['station_to']} | {r['cargo_name']} | {r['status']}"
        c.drawString(50, y, line)
        y -= 16
        if y < 50:
            c.showPage()
            y = 800
    c.save()
    return path