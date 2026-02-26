import asyncio

from core.base_repository import BaseRepository


class UserRepository(BaseRepository):
    @classmethod
    async def get_users(cls):
        stmt = "select * from users"
        res = await cls.execute(stmt)
        return res.all()

    @classmethod
    async def get_user_by_login(cls, login: str):
        stmt = "select * from users where login=:login"
        res = await cls.execute(stmt, params={"login": login})
        return res.one_or_none()

    @classmethod
    async def get_user_by_id(cls, id: int):
        stmt = "select * from users where id=:id"
        res = await cls.execute(stmt, params={"id": id})
        return res.one_or_none()

    @classmethod
    async def insert(cls, login: str, password_hash: str):
        stmt = (
            "insert into users (login, password_hash) values (:login, :password_hash)"
        )

        await cls.execute(
            stmt,
            params={"login": login, "password_hash": password_hash},
            commit=True,
        )


async def main():
    res = await UserRepository.get_user_by_login("amir")
    print(*res)


if __name__ == "__main__":
    asyncio.run(main())
