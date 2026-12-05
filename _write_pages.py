from pathlib import Path
content = '''from fastapi import APIRouter, Request, Form, Depends, HTTPException
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, crud
from ..auth import get_current_user, require_admin
from ..schemas import PostCreate, PostUpdate, CommentCreate
from ..templating import templates

router = APIRouter(tags=["pages"])


@router.get("/")
def home(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    posts = crud.get_posts(db, limit=3)
    return templates.TemplateResponse("index.html", {"request": request, "user": user, "posts": posts})


@router.get("/portfolio")
def portfolio(request: Request, db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    projects = [
        {"title": "Анализ данных о продажах", "text": "Исследовательский проект с Pandas и NumPy.", "tags": ["Python", "Pandas", "NumPy"], "link": "#"},
        {"title": "Интернет-магазин на Nuxt.js", "text": "Фронтенд для e-commerce с акцентом на производительность.", "tags": ["Nuxt.js", "Tailwind", "JavaScript"], "link": "#"},
        {"title": "Блог на FastAPI", "text": "Полноценный блог с аутентификацией, комментариями и лайками.", "tags": ["Python", "FastAPI", "SQLite"], "link": "#"},
        {"title": "Учебный проект на Java", "text": "Решение алгоритмической задачи на Java.", "tags": ["Java"], "link": "#"},
    ]
    skills = {
        "Языки": ["HTML", "CSS", "JavaScript", "Java", "TypeScript", "Python"],
        "Библиотеки и фреймворки": ["NumPy", "Pandas", "Tailwind CSS", "Nuxt.js"],
    }
    return templates.TemplateResponse("portfolio.html", {"request": request, "user": user, "projects": projects, "skills": skills})


@router.get("/blog")
def blog_list(request: Request, q: str = "", db: Session = Depends(get_db)):
    user = get_current_user(request, db)
    posts = crud.get_posts(db, search=q or None)
    return templates.TemplateResponse("blog.html", {"request": request, "user": user, "posts": posts, "q": q})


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

    return templates.TemplateResponse("post.html", {
        "request": request,
        "user": user,
        "post": post,
        "liked": liked,
        "like_count": like_count,
        "comments": comments,
        "visitor_id": visitor_id,
    })


@router.get("/admin")
def admin_dashboard(request: Request, db: Session = Depends(get_db), admin=Depends(require_admin)):
    posts = crud.get_posts(db, limit=100)
    return templates.TemplateResponse("admin.html", {"request": request, "user": admin, "posts": posts})


@router.get("/admin/posts/new")
def admin_new_post(request: Request, admin=Depends(require_admin)):
    return templates.TemplateResponse("edit.html", {"request": request, "user": admin, "post": None})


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
    return templates.TemplateResponse("edit.html", {"request": request, "user": admin, "post": post})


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


@router.post("/admin/posts/{post_id}/delete")
def admin_delete_post(post_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(require_admin)):
    post = crud.get_post(db, post_id)
    if not post:
        raise HTTPException(status_code=404, detail="Статья не найдена")
    crud.delete_post(db, post)
    return RedirectResponse(url="/admin", status_code=303)


@router.post("/admin/comments/{comment_id}/delete")
def admin_delete_comment(comment_id: int, request: Request, db: Session = Depends(get_db), admin=Depends(require_admin)):
    comment = db.query(models.Comment).filter(models.Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="Комментарий не найден")
    post_id = comment.post_id
    crud.delete_comment(db, comment_id)
    return RedirectResponse(url=f"/blog/{post_id}#comments", status_code=303)
'''
Path("app/routers/pages.py").write_text(content, encoding="utf-8")
print("pages.py written")