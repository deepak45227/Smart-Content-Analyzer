from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
from core.config import Config

engine = create_async_engine(Config.DATABASE_URL, echo=True)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    expire_on_commit=False
)