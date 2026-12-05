from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .database import engine
from . import models
from .routers import auth, posts

models.Base.metadata.create_all(bind=engine)

app = FastAPI(title="Sulamith's Portfolio & Blog")

app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

# --- Временные тестовые данные для страницы портфолио ---
TEST_PROJECTS = [
    {"title": "Анализ данных о продажах", "description": "Исследовательский проект с использованием Pandas и NumPy для выявления скрытых закономерностей.", "image": "project1.jpg", "link": "#"},
    {"title": "Интернет-магазин на Nuxt.js", "description": "Фронтенд для e-commerce платформы с акцентом на производительность и SEO.", "image": "project2.jpg", "link": "#"},
    {"title": "Блог на FastAPI", "description": "Этот сайт. Полноценный блог с аутентификацией, комментариями и лайками.", "image": "project3.jpg", "link": "#"},
]
TECHNOLOGIES = ["HTML", "CSS", "JavaScript", "Java", "TypeScript", "Python", "NumPy", "Pandas", "Tailwind CSS", "Nuxt.js"]

@app.get("/")
def read_root(request: Request):
    return templates.TemplateResponse("index.html", {
        "request": request,
        "projects": TEST_PROJECTS,
        "technologies": TECHNOLOGIES
    })

app.include_router(auth.router)
app.include_router(posts.router)