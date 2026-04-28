from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from fastapi.responses import StreamingResponse
from database import get_db_connection
from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
import io

pdfmetrics.registerFont(TTFont('Arial', 'C:\\Windows\\Fonts\\arial.ttf'))

reports_router = APIRouter()
templates = Jinja2Templates(directory="templates")

@reports_router.get("/")
async def get_reports(request: Request):
    conn = get_db_connection()
    # Сумма заказов в рублях (количество * цена)
    total_orders = conn.execute('''
        SELECT SUM(o.quantity * p.price) 
        FROM orders o 
        JOIN products p ON o.product_id = p.id
    ''').fetchone()[0] or 0
    top_product_row = conn.execute('''
        SELECT p.name, SUM(o.quantity) as total
        FROM orders o
        JOIN products p ON o.product_id = p.id
        GROUP BY p.name
        ORDER BY total DESC
        LIMIT 1
    ''').fetchone()
    top_product = top_product_row["name"] if top_product_row else "Нет данных"
    conn.close()
    return templates.TemplateResponse("reports.html", {
        "request": request,
        "total_orders": total_orders,
        "top_product": top_product
    })

@reports_router.get("/pdf")
async def download_report_pdf():
    conn = get_db_connection()
    total_orders = conn.execute('''
        SELECT SUM(o.quantity * p.price) 
        FROM orders o 
        JOIN products p ON o.product_id = p.id
    ''').fetchone()[0] or 0
    top_product_row = conn.execute('''
        SELECT p.name, SUM(o.quantity) as total
        FROM orders o
        JOIN products p ON o.product_id = p.id
        GROUP BY p.name
        ORDER BY total DESC
        LIMIT 1
    ''').fetchone()
    top_product = top_product_row["name"] if top_product_row else "Нет данных"
    conn.close()

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    styles.add(ParagraphStyle(name='Russian', fontName='Arial', fontSize=12, leading=14))

    elements = []
    elements.append(Paragraph("Отчет по складу", styles['Title']))
    elements.append(Spacer(1, 20))
    elements.append(Paragraph(f"Общая сумма заказов: {total_orders} руб.", styles['Russian']))
    elements.append(Spacer(1, 10))
    elements.append(Paragraph(f"Самый популярный товар: {top_product}", styles['Russian']))

    doc.build(elements)
    buffer.seek(0)
    return StreamingResponse(buffer, media_type="application/pdf", headers={"Content-Disposition": "attachment; filename=report.pdf"})