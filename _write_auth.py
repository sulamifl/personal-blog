from pathlib import Path
content = '''from fastapi import APIRouter, Request, Form, Depends
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from ..database import get_db
from .. import crud, schemas
from ..auth import authenticate_user, create_access_token
from ..templating import templates

router = APIRouter(prefix="/auth", tags=["auth"])


@router.get("/login")
def login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request, "error": False})


@router.post("/login")
def login(request: Request, username: str = Form(...), password: str = Form(...), db: Session = Depends(get_db)):
    user = authenticate_user(db, username, password)
    if not user:
        return templates.TemplateResponse("login.html", {"request": request, "error": True}, status_code=401)
    request.session["user_id"] = user.id
    request.session["access_token"] = create_access_token({"sub": user.username})
    return RedirectResponse(url="/", status_code=303)


@router.get("/register")
def register_page(request: Request):
    return templates.TemplateResponse("register.html", {"request": request, "error": None})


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
    if password != confirm_password:
        error = "Пароли не совпадают"
    elif len(password) < 6:
        error = "Пароль должен быть не короче 6 символов"
    elif crud.get_user_by_username(db, username):
        error = "Пользователь с таким именем уже существует"
    elif email and crud.get_user_by_email(db, email):
        error = "Пользователь с таким email уже существует"

    if error:
        return templates.TemplateResponse("register.html", {"request": request, "error": error})

    is_admin = crud.get_user_by_username(db, "__none__") is None
    user_in = schemas.UserCreate(username=username, email=email or None, password=password)
    crud.create_user(db, user_in, is_admin=is_admin)
    return RedirectResponse(url="/auth/login", status_code=303)


@router.get("/logout")
def logout(request: Request):
    request.session.clear()
    return RedirectResponse(url="/", status_code=303)
'''
Path("app/routers/auth.py").write_text(content, encoding="utf-8")
print("auth.py written")