from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker, AsyncSession, async_sessionmaker
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import String, Integer, DateTime, func
from datetime import datetime


ASYNC_DATABASE_URL = "mysql+aiomysql://root:123456@localhost:3306/blog_db?charset=utf8"

# 创建异步引擎
async_engine = create_async_engine(
    ASYNC_DATABASE_URL, 
    echo=False, # 是否打印SQL语句,sqlalchemy终端的日志
    pool_size=10, 
    max_overflow=20
)

# 创建异步会话
AsyncSessionLocal = async_sessionmaker(
    bind=async_engine, 
    class_=AsyncSession,
    expire_on_commit=False
)

# 依赖项
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session # 返回数据库会话给路由函数
            await session.commit() # 提交事务
        except Exception:
            await session.rollback() # 有异常，回滚
            raise
        finally:
            await session.close() # 关闭会话


class Base(DeclarativeBase):
    create_time: Mapped[datetime] = mapped_column(DateTime, insert_default=func.now(),
                                    default=func.now(), comment="创建时间")
    update_time: Mapped[datetime] = mapped_column(DateTime, insert_default=func.now(), 
                                    default=func.now(), onupdate=func.now(), comment="修改时间")
