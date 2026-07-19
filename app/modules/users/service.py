from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.users.exceptions import UserAlreadyExistsError
from app.modules.users.models import User
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import UserCreate


class UserService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.repository = UserRepository(session)

    async def get_user_by_id(self, id: int) -> User | None:
        return await self.repository.get_by_id(id)

    async def get_user_by_email(self, email: str) -> User | None:
        return await self.repository.get_by_email(email)

    async def create_user(self, user_in: UserCreate, hashed_password: str) -> User:
        user_data = user_in.model_dump(exclude={"password"})
        if user_data.get("avatar_url"):
            user_data["avatar_url"] = str(user_data["avatar_url"])
        user_data["hashed_password"] = hashed_password

        try:
            new_user = await self.repository.create(user_data)
            return new_user
        except IntegrityError:
            raise UserAlreadyExistsError() from None
