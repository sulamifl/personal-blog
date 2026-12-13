from fastapi import APIRouter, Request, Form, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from ..database import get_db
from .. import models, crud
from ..auth import get_current_user, require_admin
from ..schemas import PostCreate, PostUpdate, CommentCreate
from ..templating import templates

router = APIRouter(tags=["pages"])

PROFILE = {"name": "Sulamifl", "wechat": "sul_da1"}

PROJECTS = [
    {"title": "Анализ данных о продажах", "text": "Исследовательский проект с Pandas и NumPy.", "tags": ["Python", "Pandas", "NumPy"], "link": "#"},
    {"title": "Интернет-магазин на Nuxt.js", "text": "Фронтенд для e-commerce с акцентом на производительность.", "tags": ["Nuxt.js", "Tailwind", "JavaScript"], "link": "#"},
    {"title": "Блог на FastAPI", "text": "Полноценный блог с аутентификацией, комментариями и лайками.", "tags": ["Python", "FastAPI", "SQLite"], "link": "#"},
    {"title": "Учебный проект на Java", "text": "Решение алгоритмической задачи на Java.", "tags": ["Java"], "link": "#"},
]

TECHNOLOGIES = [
    {"name": "HTML5", "icon": "html5.svg", "kind": "Разметка", "color": "#E34F26",
     "desc": "Семантическая структура и доступность страниц."},
    {"name": "CSS3", "icon": "css3.svg", "kind": "Стили", "color": "#1572B6",
     "desc": "Адаптивная вёрстка, анимации и визуальный дизайн."},
    {"name": "JavaScript", "icon": "javascript.svg", "kind": "Язык", "color": "#D9B800",
     "desc": "Интерактивность и логика в браузере."},
    {"name": "TypeScript", "icon": "typescript.svg", "kind": "Язык", "color": "#3178C6",
     "desc": "Типизированный JavaScript для надёжного кода."},
    {"name": "Python", "icon": "python.svg", "kind": "Язык", "color": "#3776AB",
     "desc": "Бэкенд, автоматизация и анализ данных."},
    {"name": "Java", "icon": "java.svg", "kind": "Язык", "color": "#E76F00",
     "desc": "ООП, алгоритмы и учебные проекты."},
    {"name": "NumPy", "icon": "numpy.svg", "kind": "Библиотека", "color": "#4D77CF",
     "desc": "Быстрые вычисления и работа с массивами."},
    {"name": "Pandas", "icon": "pandas.svg", "kind": "Библиотека", "color": "#150458",
     "desc": "Анализ и обработка табличных данных."},
    {"name": "FastAPI", "icon": "fastapi.svg", "kind": "Фреймворк", "color": "#009688",
     "desc": "Асинхронный Python-бэкенд и REST API."},
    {"name": "Tailwind CSS", "icon": "tailwindcss.svg", "kind": "Фреймворк", "color": "#06B6D4",
     "desc": "Утилитарные стили и быстрая вёрстка интерфейсов."},
    {"name": "Nuxt.js", "icon": "nuxtjs.svg", "kind": "Фреймворк", "color": "#00A86B",
     "desc": "Vue-приложения с SSR, роутингом и SEO."},
    {"name": "SQLite", "icon": "sqlite.svg", "kind": "База данных", "color": "#003B57",
     "desc": "Лёгкая встроенная база данных для проектов."},
]


@router.get("/")
def home(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    posts = crud.get_posts(db, limit=3)
    return templates.TemplateResponse(request, "index.html", {
        "user": user,
        "posts": posts,
        "projects": PROJECTS,
        "technologies": TECHNOLOGIES,
        "profile": PROFILE,
    })


@router.get("/portfolio")
def portfolio(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    return templates.TemplateResponse(request, "portfolio.html", {
        "user": user,
        "projects": PROJECTS,
        "technologies": TECHNOLOGIES,
        "profile": PROFILE,
    })


@router.get("/blog")
def blog_list(request: Request, q: str = "", db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    posts = crud.get_posts(db, search=q or None)
    return templates.TemplateResponse(request, "blog.html", {
        "user": user,
        "posts": posts,
        "q": q,
        "profile": PROFILE,
    })


@router.get("/blog/{post_id}")
def post_detail(post_id: int, request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    post = crud.get_post(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Статья не найдена")

    visitor_id = request.session.get("vid")
    if not visitor_id:
        import uuid
        visitor_id = str(uuid.uuid4().hex)
        request.session["vid"] = visitor_id

    liked = crud.user_has_liked(db, post_id, user_id=user.id if user else None, visitor_id=visitor_id)
    like_count = crud.get_like_count(db, post_id)
    comments = crud.get_comments_for_post(db, post_id)

    return templates.TemplateResponse(request, "post.html", {
        "user": user,
        "post": post,
        "liked": liked,
        "like_count": like_count,
        "comments": comments,
        "visitor_id": visitor_id,
        "is_admin": user.is_admin if user else False,
        "profile": PROFILE,
    })


@router.post("/blog/{post_id}/like")
def toggle_like_post(
    post_id: int,
    request: Request,
    db: Session = Depends(get_db),
):
    user = get_current_user(request, db)
    visitor_id = request.session.get("vid")
    if not visitor_id:
        import uuid
        visitor_id = str(uuid.uuid4().hex)
        request.session["vid"] = visitor_id

    crud.toggle_like(
        db,
        post_id=post_id,
        user_id=user.id if user else None,
        visitor_id=visitor_id if not user else None,
    )
    return RedirectResponse(url=f"/blog/{post_id}", status_code=303)


@router.post("/blog/{post_id}/comment")
def add_comment(
    post_id: int,
    request: Request,
    author: str = Form(...),
    text: str = Form(...),
    db: Session = Depends(get_db),
):
    user = get_current_user(request, db)
    visitor_id = request.session.get("vid")
    if not visitor_id:
        import uuid
        visitor_id = str(uuid.uuid4().hex)
        request.session["vid"] = visitor_id

    crud.create_comment(
        db,
        post_id=post_id,
        comment_in=CommentCreate(text=text, author_name=author),
        author_id=user.id if user else None,
        visitor_id=visitor_id if not user else None,
    )
    return RedirectResponse(url=f"/blog/{post_id}#comments", status_code=303)


@router.get("/admin")
def admin_dashboard(request: Request, db: Session = Depends(get_db), admin=Depends(require_admin)):
    posts = crud.get_posts(db, limit=100)
    return templates.TemplateResponse(request, "admin.html", {
        "user": admin,
        "posts": posts,
        "profile": PROFILE,
    })


@router.get("/admin/posts/new")
def admin_new_post(request: Request, admin=Depends(require_admin)):
    return templates.TemplateResponse(request, "edit.html", {
        "user": admin,
        "post": None,
        "profile": PROFILE,
    })


@router.post("/admin/posts/new")
def admin_create_post(
    request: Request,
    title: str = Form(...),
    summary: str = Form(""),
    content: str = Form(...),
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
):
    post_in = PostCreate(title=title, summary=summary, content=content)
    crud.create_post(db, post_in, author_id=admin.id)
    return RedirectResponse(url="/admin", status_code=303)


@router.get("/admin/posts/{post_id}/edit")
def admin_edit_post(post_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(require_admin)):
    post = crud.get_post(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Статья не найдена")
    return templates.TemplateResponse(request, "edit.html", {
        "user": admin,
        "post": post,
        "profile": PROFILE,
    })


@router.post("/admin/posts/{post_id}/edit")
def admin_update_post(
    post_id: int,
    request: Request,
    title: str = Form(...),
    summary: str = Form(""),
    content: str = Form(...),
    db: Session = Depends(get_db),
    admin=Depends(require_admin),
):
    post = crud.get_post(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Статья не найдена")
    post_in = PostUpdate(title=title, summary=summary, content=content)
    crud.update_post(db, post, post_in)
    return RedirectResponse(url=f"/blog/{post_id}", status_code=303)


@router.post("/admin/delete/{post_id}")
def admin_delete_post(post_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(require_admin)):
    post = crud.get_post(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Статья не найдена")
    crud.delete_post(db, post)
    return RedirectResponse(url="/admin", status_code=303)


@router.post("/admin/comment/{comment_id}/delete")
def admin_delete_comment(comment_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(require_admin)):
    comment = db.query(models.Comment).filter(models.Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Комментарий не найден")
    post_id = comment.post_id
    crud.delete_comment(db, comment_id)
    return RedirectResponse(url=f"/blog/{post_id}#comments", status_code=303)
