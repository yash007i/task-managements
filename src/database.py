from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase
from dotenv import load_dotenv
import os

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

engine = create_async_engine(DATABASE_URL, echo=True)

# Session factory — we'll use this to talk to the DB in our routes
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Base class — all our models will inherit from this
class Base(DeclarativeBase):
    pass

# Dependency — gives us a DB session per request, then closes it
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session