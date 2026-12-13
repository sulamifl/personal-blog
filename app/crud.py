from typing import Optional
from sqlalchemy.orm import Session
from . import models
from .schemas import UserCreate, PostCreate, PostUpdate, CommentCreate
from .auth import get_password_hash


def get_user_by_username(db: Session, username: str):
    return db.query(models.User).filter(models.User.username == username).first()


def get_user_by_email(db: Session, email: str):
    return db.query(models.User).filter(models.User.email == email).first()


def create_user(db: Session, user_in: UserCreate, is_admin: bool = False) -> models.User:
    db_user = models.User(
        username=user_in.username,
        email=user_in.email,
        hashed_password=get_password_hash(user_in.password),
        is_admin=is_admin,
    )
    db.add(db_user)
    db.commit()
    db.refresh(db_user)
    return db_user


def get_post(db: Session, post_id: int):
    return db.query(models.Post).filter(models.Post.id == post_id).first()


def get_posts(db: Session, skip: int = 0, limit: int = 20, search: Optional[str] = None):
    posts = db.query(models.Post).order_by(models.Post.created_at.desc()).all()
    if search:
        # Python-side filtering makes search case-insensitive for Cyrillic too
        # (SQLite's lower()/LIKE only handle ASCII case-insensitivity).
        needle = search.casefold()
        posts = [
            post for post in posts
            if needle in (post.title or "").casefold()
            or needle in (post.content or "").casefold()
        ]
    return posts[skip:skip + limit]


def create_post(db: Session, post_in: PostCreate, author_id: int) -> models.Post:
    db_post = models.Post(
        title=post_in.title,
        summary=post_in.summary,
        content=post_in.content,
        author_id=author_id,
    )
    db.add(db_post)
    db.commit()
    db.refresh(db_post)
    return db_post


def update_post(db: Session, post: models.Post, post_in: PostUpdate) -> models.Post:
    post.title = post_in.title
    post.summary = post_in.summary
    post.content = post_in.content
    db.commit()
    db.refresh(post)
    return post


def delete_post(db: Session, post: models.Post):
    db.delete(post)
    db.commit()


def get_comments_for_post(db: Session, post_id: int):
    return (
        db.query(models.Comment)
        .filter(models.Comment.post_id == post_id)
        .order_by(models.Comment.created_at.asc())
        .all()
    )


def create_comment(
    db: Session,
    post_id: int,
    comment_in: CommentCreate,
    author_id: Optional[int] = None,
    visitor_id: Optional[str] = None,
) -> models.Comment:
    db_comment = models.Comment(
        post_id=post_id,
        author_id=author_id,
        author_name=comment_in.author_name or "Гость",
        text=comment_in.text,
    )
    db.add(db_comment)
    db.commit()
    db.refresh(db_comment)
    return db_comment


def delete_comment(db: Session, comment_id: int):
    comment = db.query(models.Comment).filter(models.Comment.id == comment_id).first()
    if comment:
        db.delete(comment)
        db.commit()


def toggle_like(
    db: Session,
    post_id: int,
    user_id: Optional[int] = None,
    visitor_id: Optional[str] = None,
) -> bool:
    if user_id:
        existing = (
            db.query(models.Like)
            .filter(models.Like.post_id == post_id, models.Like.user_id == user_id)
            .first()
        )
    elif visitor_id:
        existing = (
            db.query(models.Like)
            .filter(models.Like.post_id == post_id, models.Like.visitor_id == visitor_id)
            .first()
        )
    else:
        return False

    if existing:
        db.delete(existing)
        db.commit()
        return False
    else:
        db.add(models.Like(post_id=post_id, user_id=user_id, visitor_id=visitor_id))
        db.commit()
        return True


def get_like_count(db: Session, post_id: int) -> int:
    return db.query(models.Like).filter(models.Like.post_id == post_id).count()


def user_has_liked(
    db: Session,
    post_id: int,
    user_id: Optional[int] = None,
    visitor_id: Optional[str] = None,
) -> bool:
    if user_id:
        return (
            db.query(models.Like)
            .filter(models.Like.post_id == post_id, models.Like.user_id == user_id)
            .first()
        ) is not None
    if visitor_id:
        return (
            db.query(models.Like)
            .filter(models.Like.post_id == post_id, models.Like.visitor_id == visitor_id)
            .first()
        ) is not None
    return False