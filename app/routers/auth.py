from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from pydantic import ValidationError
from sqlalchemy.orm import Session

from ..database import get_db
from .. import models, crud, schemas
from ..auth import authenticate_user, create_access_token
from ..templating import templates

router = APIRouter(prefix="/auth", tags=["auth"])

PROFILE = {"name": "Sulamifl", "wechat": "sul_da1"}


@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse(request, "login.html", {
        "error": False,
        "profile": PROFILE,
    })


@router.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = authenticate_user(db, username, password)
    if not user:
        return templates.TemplateResponse(request, "login.html", {
            "error": True,
            "profile": PROFILE,
        }, status_code=401)
    request.session["user_id"] = user.id
    request.session["access_token"] = create_access_token({"sub": user.username})
    return RedirectResponse(url="/", status_code=303)


@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse(request, "register.html", {
        "error": None,
        "profile": PROFILE,
    })


@router.post("/register")
def register(
    request: Request,
    username: str = Form(...),
    email: str = Form(""),
    password: str = Form(...),
    confirm_password: str = Form(...),
    db: Session = Depends(get_db),
):
    error = None
    user_in = None
    if password != confirm_password:
        error = "Пароли не совпадают"
    elif len(password) < 6:
        error = "Пароль должен быть не короче 6 символов"
    elif len(username) < 3:
        error = "Имя пользователя должно быть не короче 3 символов"
    elif crud.get_user_by_username(db, username):
        error = "Пользователь с таким именем уже существует"
    elif email and crud.get_user_by_email(db, email):
        error = "Пользователь с таким email уже существует"
    else:
        try:
            user_in = schemas.UserCreate(username=username, email=email or None, password=password)
        except ValidationError:
            error = "Проверьте введённые данные: имя 3–50 символов, корректный email, пароль 6–128 символов"

    if error:
        return templates.TemplateResponse(request, "register.html", {
            "error": error,
            "profile": PROFILE,
        })

    is_admin = db.query(models.User).count() == 0
    crud.create_user(db, user_in, is_admin=is_admin)
    return RedirectResponse(url="/auth/login", status_code=303)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)
