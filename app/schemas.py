from pydantic import BaseModel, EmailStr, Field
from datetime import datetime
from typing import Optional


class UserCreate(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    password: str = Field(min_length=6, max_length=128)


class UserRead(BaseModel):
    id: int
    username: str
    email: Optional[str] = None
    is_admin: bool
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class Token(BaseModel):
    access_token: str
    token_type: str


class PostBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    summary: str = Field(default="", max_length=300)
    content: str


class PostCreate(PostBase):
    pass


class PostUpdate(PostBase):
    pass


class PostRead(PostBase):
    id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    author_id: int
    author_username: str
    like_count: int = 0
    is_liked_by_me: bool = False

    class Config:
        from_attributes = True


class CommentBase(BaseModel):
    text: str = Field(min_length=1, max_length=1000)
    author_name: Optional[str] = Field(default=None, max_length=60)


class CommentCreate(CommentBase):
    pass


class CommentRead(CommentBase):
    id: int
    created_at: datetime
    author_username: Optional[str] = None
    is_mine: bool = False

    class Config:
        from_attributes = True


class LikeToggle(BaseModel):
    post_id: int
    liked: bool