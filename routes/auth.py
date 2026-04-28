from fastapi import APIRouter, Form, HTTPException

from database import verify_user

auth_router = APIRouter(tags=["auth"])


@auth_router.get("/login")
def login_get():
    return {"message": "Отправьте POST с username и password"}


@auth_router.post("/login")
def login_post(username: str = Form(...), password: str = Form(...)):
    if verify_user(username, password):
        return {"message": f"Привет, {username}! Логин успешен"}

    raise HTTPException(status_code=401, detail="Неверные учетные данные")

