from fastapi import APIRouter, Request, Form
from fastapi.templating import Jinja2Templates
from fastapi.responses import RedirectResponse
from database import get_db_connection

products_router = APIRouter()
templates = Jinja2Templates(directory="templates")

@products_router.get("/")
async def get_products(request: Request):
    conn = get_db_connection()
    products = conn.execute("SELECT id, name, price FROM products").fetchall()
    conn.close()
    return templates.TemplateResponse("products.html", {"request": request, "products": products})

@products_router.post("/add")
async def add_product(name: str = Form(...), price: float = Form(...), quantity: int = Form(...)):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("INSERT INTO products (name, price) VALUES (?, ?)", (name, price))
    product_id = cursor.lastrowid
    cursor.execute("INSERT INTO stock (product_id, quantity) VALUES (?, ?)", (product_id, quantity))
    conn.commit()
    conn.close()
    return RedirectResponse(url="/products", status_code=303)

@products_router.get("/edit/{product_id}")
async def edit_product_form(request: Request, product_id: int):
    conn = get_db_connection()
    product = conn.execute("SELECT id, name, price FROM products WHERE id = ?", (product_id,)).fetchone()
    conn.close()
    return templates.TemplateResponse("edit_product.html", {"request": request, "product": product})

@products_router.post("/edit/{product_id}")
async def edit_product(product_id: int, name: str = Form(...), price: float = Form(...)):
    conn = get_db_connection()
    conn.execute("UPDATE products SET name = ?, price = ? WHERE id = ?", (name, price, product_id))
    conn.commit()
    conn.close()
    return RedirectResponse(url="/products", status_code=303)

@products_router.get("/delete/{product_id}")
async def delete_product(product_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM stock WHERE product_id = ?", (product_id,))
    cursor.execute("DELETE FROM orders WHERE product_id = ?", (product_id,))
    cursor.execute("DELETE FROM products WHERE id = ?", (product_id,))
    conn.commit()
    conn.close()
    return RedirectResponse(url="/products", status_code=303)