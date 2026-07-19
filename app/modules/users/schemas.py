from pydantic import AnyHttpUrl, BaseModel, EmailStr, Field, SecretStr

from app.shared.schemas import BaseResponseSchema, IdMixin, IsActiveMixin, TimestampMixin


class UserBase(BaseModel):
    email: EmailStr
    name: str = Field(..., max_length=32)
    avatar_url: AnyHttpUrl | None = Field(None)


class UserCreate(UserBase):
    password: SecretStr = Field(..., min_length=8, max_length=64)


class UserUpdate(BaseModel):
    name: str | None = Field(None, max_length=32)
    avatar_url: AnyHttpUrl | None = Field(None)


class UserResponse(BaseResponseSchema, UserBase, IdMixin, IsActiveMixin, TimestampMixin):
    is_superuser: bool
