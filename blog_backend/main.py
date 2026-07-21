from fastapi import FastAPI
from routers import article, user
import uvicorn

from config.db_conf import async_engine, Base
from contextlib import asynccontextmanager
from utils.exception_handlers import register_exception_handlers
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pathlib import Path

# import logging
# logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
# logging.getLogger("sqlalchemy.pool").setLevel(logging.WARNING)


# 3、创建数据表：定义函数建表，FastAPI启动的时候调用建表的函数
async def create_tables():
    # 获取异步引擎，创建事务，建表
    async with async_engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
@asynccontextmanager
async def lifespan(app):
    await create_tables()
    yield


app = FastAPI(lifespan=lifespan)

# 配置静态文件服务
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=static_dir), name="static")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],    # 允许的源, 开发阶段允许所有的源
    allow_credentials=True, # 允许携带cookie
    allow_methods=["*"],    # 允许的请求方法
    allow_headers=["*"],    # 允许的请求头
)

# 注册异常处理器
register_exception_handlers(app)

app.include_router(article.router)
app.include_router(user.router)


if __name__ == "__main__":
    uvicorn.run("main:app", port=8000, reload=True)