from typing import Any, Generic, TypeVar

from pydantic import BaseModel
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database.base import Base
from app.shared.mixins import IsActiveMixin

ModelType = TypeVar("ModelType", bound=Base)
CreateSchemaType = TypeVar("CreateSchemaType", bound=BaseModel)
UpdateSchemaType = TypeVar("UpdateSchemaType", bound=BaseModel)
PKType = TypeVar("PKType", int, str)


class BaseRepository(Generic[ModelType, CreateSchemaType, UpdateSchemaType]):
    def __init__(self, model: type[ModelType], session: AsyncSession):
        self.model = model
        self.session = session

    async def get_by_id(self, record_id: PKType) -> ModelType | None:
        return await self.session.get(self.model, record_id)

    async def get_all(self, offset: int = 0, limit: int = 100) -> tuple[list[ModelType], int]:
        stmt = select(self.model).offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        items = list(result.scalars().all())

        count_stmt = select(func.count()).select_from(self.model)
        count_result = await self.session.execute(count_stmt)
        total = count_result.scalar() or 0

        return items, total

    async def get_all_active(
        self, offset: int = 0, limit: int = 100
    ) -> tuple[list[ModelType], int]:
        stmt = select(self.model)
        count_stmt = select(func.count()).select_from(self.model)

        if issubclass(self.model, IsActiveMixin):
            stmt = stmt.where(self.model.is_active.is_(True))
            count_stmt = count_stmt.where(self.model.is_active.is_(True))

        stmt = stmt.offset(offset).limit(limit)
        result = await self.session.execute(stmt)
        items = list(result.scalars().all())

        count_result = await self.session.execute(count_stmt)
        total = count_result.scalar() or 0

        return items, total

    async def create(self, schema_or_dict: CreateSchemaType | dict[str, Any]) -> ModelType:
        if isinstance(schema_or_dict, dict):
            create_data = schema_or_dict
        else:
            create_data = schema_or_dict.model_dump(exclude_unset=True)

        model_instance = self.model(**create_data)
        self.session.add(model_instance)

        await self.session.commit()
        await self.session.refresh(model_instance)
        return model_instance

    async def update(
        self,
        model_instance: ModelType,
        schema_or_dict: UpdateSchemaType | dict[str, Any],
    ) -> ModelType:
        if isinstance(schema_or_dict, dict):
            update_data = schema_or_dict
        else:
            update_data = schema_or_dict.model_dump(exclude_unset=True)

        for field, value in update_data.items():
            setattr(model_instance, field, value)

        self.session.add(model_instance)
        await self.session.commit()
        await self.session.refresh(model_instance)
        return model_instance

    async def hard_delete(self, record_id: PKType) -> ModelType | None:
        model_instance = await self.get_by_id(record_id)

        if model_instance:
            await self.session.delete(model_instance)
            await self.session.commit()

        return model_instance

    async def soft_delete(self, record_id: PKType) -> ModelType | None:
        model_instance = await self.get_by_id(record_id)

        if isinstance(model_instance, IsActiveMixin):
            model_instance.is_active = False
            await self.session.commit()
            await self.session.refresh(model_instance)
        else:
            raise NotImplementedError(f"Model {self.model.__name__} does not support soft delete")

        return model_instance
