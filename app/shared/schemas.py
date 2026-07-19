from datetime import datetime
from typing import Generic, TypeVar

from pydantic import BaseModel, ConfigDict, Field

T = TypeVar("T")


class IdMixin(BaseModel):
    id: int


class TimestampMixin(BaseModel):
    created_at: datetime
    updated_at: datetime


class IsActiveMixin(BaseModel):
    is_active: bool


class BaseResponseSchema(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class PaginationParams(BaseModel):
    offset: int = Field(0, ge=0, description="Смещение (для пагинации)")
    limit: int = Field(100, ge=1, le=1000, description="Количество элементов на странице")


class PaginatedResponse(BaseModel, Generic[T]):
    items: list[T]
    total: int
    offset: int
    limit: int
