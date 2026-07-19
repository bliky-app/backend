from sqlalchemy import String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database.base import Base
from app.shared.mixins import IdMixin, IsActiveMixin, TimestampMixin


class User(Base, IdMixin, IsActiveMixin, TimestampMixin):
    __tablename__ = "users"

    hashed_password: Mapped[str]

    email: Mapped[str] = mapped_column(String(320), unique=True, index=True)
    name: Mapped[str] = mapped_column(String(32))
    avatar_url: Mapped[str | None] = mapped_column(String(2048), nullable=True)

    is_superuser: Mapped[bool] = mapped_column(
        default=False,
        comment="Флаг, наделяющий пользователя наивысшими правами",
    )
