from fastapi import Depends
from db.database import AsyncSessionLocal
from sqlalchemy.ext.asyncio import AsyncSession
from db import crud


async def get_db():
    async with AsyncSessionLocal() as session:
        yield session