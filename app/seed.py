"""Demo content for the deployed showcase.

The app stores data in SQLite, and Render's free tier resets the filesystem on
every restart. Seeding on startup keeps the site looking populated for visitors
without shipping a binary database in the repository.
"""

from sqlalchemy.orm import Session

from . import crud, models
from .schemas import PostCreate, UserCreate

DEMO_USER = {
    "username": "demo",
    "email": "demo@example.com",
    "password": "demo12345",
}

DEMO_POSTS = [
    {
        "title": "Как я собрала этот блог на FastAPI",
        "summary": "Стек, архитектура и решения, которые сделали проект похожим на настоящий продукт.",
        "content": (
            "## Зачем ещё один блог\n\n"
            "Мне хотелось не просто выложить резюме, а показать полный цикл разработки: "
            "от схемы базы данных до адаптивного интерфейса и деплоя.\n\n"
            "## Стек\n\n"
            "- **FastAPI** — маршруты, зависимости, валидация\n"
            "- **SQLAlchemy 2.0** — модели и запросы\n"
            "- **Jinja2** — серверный рендеринг\n"
            "- **SQLite** — база по умолчанию, PostgreSQL подключается через `DATABASE_URL`\n\n"
            "## Что оказалось сложнее всего\n\n"
            "Поиск по статьям. Встроенный в SQLite `LIKE` не умеет регистронезависимый поиск "
            "для кириллицы, поэтому сравнение выполняется в Python через `casefold()`.\n\n"
            "```python\n"
            "needle = search.casefold()\n"
            "posts = [p for p in posts if needle in p.title.casefold()]\n"
            "```\n\n"
            "Дальше — лайки для гостей через `visitor_id` в сессии и каскадное удаление "
            "комментариев вместе со статьёй."
        ),
    },
    {
        "title": "Почему серверный рендеринг всё ещё удобен",
        "summary": "Jinja2 вместо SPA: меньше кода, быстрее первый рендер и проще деплой.",
        "content": (
            "SPA — не всегда правильный ответ. Для контентного сайта серверный рендеринг даёт "
            "готовый HTML, который сразу индексируется поисковиками и работает без JavaScript.\n\n"
            "## Что это дало проекту\n\n"
            "1. Один процесс вместо двух\n"
            "2. Нет сборки фронтенда\n"
            "3. Формы работают нативно, без клиентской валидации\n\n"
            "JavaScript остался только для декоративных эффектов: анимация печатной машинки "
            "и плавная прокрутка. Всё остальное — обычные ссылки и `POST`-формы."
        ),
    },
    {
        "title": "Лайки и комментарии для гостей без регистрации",
        "summary": "Как разрешить анонимные действия и при этом не дать накручивать счётчики.",
        "content": (
            "Требовать регистрацию ради лайка — верный способ отпугнуть читателя. "
            "Но анонимность открывает дорогу накрутке.\n\n"
            "## Решение\n\n"
            "При первом действии в сессии создаётся UUID `visitor_id`. Для лайков заданы "
            "составные уникальные ограничения `(post_id, user_id)` и `(post_id, visitor_id)`:\n\n"
            "- один пользователь — один лайк на статью\n"
            "- один гость — тоже один\n\n"
            "Повторный клик снимает отметку, а база сама не даст создать дубликат. "
            "Комментарии гостей подписываются именем, которое они вводят в форме."
        ),
    },
]


def seed_demo_data(db: Session) -> None:
    """Populate an empty database with a demo account and sample posts."""
    if db.query(models.User).count() > 0:
        return

    admin = crud.create_user(db, UserCreate(**DEMO_USER), is_admin=True)
    for post in DEMO_POSTS:
        crud.create_post(db, PostCreate(**post), author_id=admin.id)
