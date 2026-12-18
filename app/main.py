import os
from pathlib import Path

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

BASE_DIR = Path(__file__).resolve().parent.parent

load_dotenv(BASE_DIR / ".env")

from .database import SessionLocal, engine  # noqa: E402
from . import models  # noqa: E402
from .seed import seed_demo_data  # noqa: E402
from .routers import auth, pages  # noqa: E402

models.Base.metadata.create_all(bind=engine)

with SessionLocal() as db:
    seed_demo_data(db)

app = FastAPI(title="Sulamith's Portfolio & Blog")

app.add_middleware(
    SessionMiddleware,
    secret_key=os.getenv("SECRET_KEY", "change-this-secret-in-production"),
)

app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

app.include_router(auth.router)
app.include_router(pages.router)
