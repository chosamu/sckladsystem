from fastapi import APIRouter, Request
from fastapi.templating import Jinja2Templates
from database import get_db_connection

forecast_router = APIRouter()
templates = Jinja2Templates(directory="templates")

@forecast_router.get("/")
async def get_forecast(request: Request):
    conn = get_db_connection()
    low_stock = conn.execute('''
        SELECT p.name, s.quantity
        FROM stock s
        JOIN products p ON s.product_id = p.id
        WHERE s.quantity < 10
    ''').fetchall()
    conn.close()
    if low_stock:
        items = ", ".join([f"{item['name']} ({item['quantity']} шт.)" for item in low_stock])
        forecast_message = f"Скоро могут закончиться: {items}. Рекомендуется пополнить склад."
    else:
        forecast_message = "Все товары в достаточном количестве."
    return templates.TemplateResponse("forecast.html", {"request": request, "forecast_message": forecast_message})