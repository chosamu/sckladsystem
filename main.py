from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from starlette.middleware.sessions import SessionMiddleware

from database import init_db
from routes.auth import auth_router
from routes.forecast import forecast_router
from routes.orders import orders_router
from routes.products import products_router
from routes.reports import reports_router
from routes.stock import stock_router

app = FastAPI()

# Шаблоны
templates = Jinja2Templates(directory="templates")

# Главная страница
@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})

# Сессии
app.add_middleware(SessionMiddleware, secret_key="CHANGE_ME_SECRET")

# Статика
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Подключаем роутеры
app.include_router(auth_router, prefix="/auth", tags=["auth"])
app.include_router(products_router, prefix="/products", tags=["products"])
app.include_router(stock_router, prefix="/stock", tags=["stock"])
app.include_router(orders_router, prefix="/orders", tags=["orders"])
app.include_router(reports_router, prefix="/reports", tags=["reports"])
app.include_router(forecast_router, prefix="/forecast", tags=["forecast"])

print("Все роутеры подключены")

# Запуск БД
@app.on_event("startup")
def on_startup():
    init_db()
