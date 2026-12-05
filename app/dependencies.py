from fastapi import Depends, HTTPException, Request
from sqlalchemy.orm import Session
from .database import get_db
from .auth import get_current_user, require_user, require_admin
from . import models


def get_current_user_dep(request: Request, db: Session = Depends(get_db)):
    return get_current_user(request, db)


def get_optional_user(request: Request, db: Session = Depends(get_db)):
    return get_current_user(request, db)


def get_required_user(request: Request, db: Session = Depends(get_db)) -> models.User:
    user = get_current_user(request, db)
    if not user:
        raise HTTPException(status_code=401, detail="Требуется вход")
    return user


def get_required_admin(request: Request, db: Session = Depends(get_db)) -> models.User:
    user = get_required_user(request, db)
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="Требуются права администратора")
    return user