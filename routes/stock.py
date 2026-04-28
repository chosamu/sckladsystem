from fastapi import APIRouter, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from database import get_db_connection

stock_router = APIRouter()
templates = Jinja2Templates(directory="templates")

@stock_router.get("/")
async def get_stock(request: Request):
    conn = get_db_connection()
    stock_items = conn.execute('''
        SELECT p.id as product_id, p.name, s.quantity 
        FROM stock s 
        JOIN products p ON s.product_id = p.id
    ''').fetchall()
    conn.close()
    return templates.TemplateResponse("stock.html", {"request": request, "stock": stock_items})

# Страница изменения количества
@stock_router.get("/edit/{product_id}")
async def edit_stock_form(request: Request, product_id: int):
    conn = get_db_connection()
    stock = conn.execute('''
        SELECT p.id as product_id, p.name, s.quantity 
        FROM stock s 
        JOIN products p ON s.product_id = p.id 
        WHERE p.id = ?
    ''', (product_id,)).fetchone()
    conn.close()
    return templates.TemplateResponse("edit_stock.html", {"request": request, "stock": stock})

# Сохранить новое количество
@stock_router.post("/edit/{product_id}")
async def edit_stock(product_id: int, quantity: int = Form(...)):
    conn = get_db_connection()
    conn.execute("UPDATE stock SET quantity = ? WHERE product_id = ?", (quantity, product_id))
    conn.commit()
    conn.close()
    return RedirectResponse(url="/stock", status_code=303)