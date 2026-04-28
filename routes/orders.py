from fastapi import APIRouter, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from database import get_db_connection
from datetime import datetime

orders_router = APIRouter()
templates = Jinja2Templates(directory="templates")

@orders_router.get("/")
async def get_orders(request: Request):
    conn = get_db_connection()
    orders = conn.execute('''
        SELECT o.id, p.name as product_name, o.quantity, o.status, o.created_at
        FROM orders o
        JOIN products p ON o.product_id = p.id
        ORDER BY o.id DESC
    ''').fetchall()
    
    products = conn.execute("SELECT id, name FROM products ORDER BY name").fetchall()
    conn.close()
    
    return templates.TemplateResponse("orders.html", {
        "request": request,
        "orders": orders,
        "products": products
    })

@orders_router.post("/add")
async def add_order(product_id: int = Form(...), quantity: int = Form(...)):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    stock = cursor.execute("SELECT quantity FROM stock WHERE product_id = ?", (product_id,)).fetchone()
    
    if not stock or stock[0] < quantity:
        conn.close()
        return RedirectResponse(url="/orders?error=not_enough_stock", status_code=303)
    
    cursor.execute("UPDATE stock SET quantity = quantity - ? WHERE product_id = ?", (quantity, product_id))
    
    current_time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute(
        "INSERT INTO orders (product_id, quantity, status, created_at) VALUES (?, ?, ?, ?)",
        (product_id, quantity, "Оформлен", current_time)
    )
    conn.commit()
    conn.close()
    return RedirectResponse(url="/orders", status_code=303)

@orders_router.get("/delete/{order_id}")
async def delete_order(order_id: int):
    conn = get_db_connection()
    conn.execute("DELETE FROM orders WHERE id = ?", (order_id,))
    conn.commit()
    conn.close()
    return RedirectResponse(url="/orders", status_code=303)

@orders_router.get("/edit/{order_id}")
async def edit_order_form(request: Request, order_id: int):
    conn = get_db_connection()
    order = conn.execute('''
        SELECT o.id, o.product_id, o.quantity, o.status
        FROM orders o
        WHERE o.id = ?
    ''', (order_id,)).fetchone()
    
    products = conn.execute("SELECT id, name FROM products").fetchall()
    conn.close()
    
    return templates.TemplateResponse("edit_order.html", {
        "request": request,
        "order": order,
        "products": products
    })

@orders_router.post("/edit/{order_id}")
async def edit_order(
    order_id: int,
    product_id: int = Form(...),
    quantity: int = Form(...),
    status: str = Form(...)
):
    conn = get_db_connection()
    cursor = conn.cursor()
    
    old_order = cursor.execute("SELECT product_id, quantity FROM orders WHERE id = ?", (order_id,)).fetchone()
    
    if old_order:
        cursor.execute("UPDATE stock SET quantity = quantity + ? WHERE product_id = ?", (old_order[1], old_order[0]))
        cursor.execute("UPDATE stock SET quantity = quantity - ? WHERE product_id = ?", (quantity, product_id))
    
    cursor.execute(
        "UPDATE orders SET product_id = ?, quantity = ?, status = ? WHERE id = ?",
        (product_id, quantity, status, order_id)
    )
    conn.commit()
    conn.close()
    return RedirectResponse(url="/orders", status_code=303)