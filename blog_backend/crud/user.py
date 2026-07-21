from ast import AsyncWith
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import HTTPException
from models.user_token import UserToken
from models.users import User
from schemas.user import UserCreate
from utils import security
from datetime import datetime, timedelta

from starlette import status
import uuid

# 根据用户名查询用户
async def get_user_by_name(db: AsyncSession, username: str):
    query = select(User).where(User.username == username)
    result = await db.execute(query)
    return result.scalar_one_or_none()

# 创建用户
async def create_user(db: AsyncSession, user_data: UserCreate):
    existing_user = await get_user_by_name(db, user_data.username)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="用户已存在")
    # 密码加密处理
    hashed_password = security.get_hash_password(user_data.password)
    user = User(username=user_data.username, password=hashed_password)
    db.add(user)
    await db.commit()
    await db.refresh(user)
    return user

# 生成token 
async def create_token(db: AsyncSession, user_id: int):
    # 生成token,设置过期时间->查询数据库当前用户是否有token->有：更新；没有：添加
    token = str(uuid.uuid4())
    # timedelta(days=7, hours=1, minutes=1, seconds=1) 7天1小时1分1秒
    expires_at = datetime.now() + timedelta(days=7) # 7天后过期
    query = select(UserToken).where(UserToken.user_id == user_id)
    result = await db.execute(query)
    user_token = result.scalar_one_or_none()

    if user_token: # 存在
        user_token.token = token
        user_token.expires_at = expires_at
    else: # 不存在
        user_token = UserToken(user_id=user_id, token=token, expires_at=expires_at)
        db.add(user_token)
        await db.commit()

    return token


# 验证
async def authenticate_user(db: AsyncSession, username: str, password: str):
    user = await get_user_by_name(db, username)
    if not user: # 用户不存在
        return None
    if not security.verify_password(password, user.password): # 密码错误
        return None
    return user

async def get_user_by_token(db: AsyncSession, token: str):
    """
    根据前端传的token,查对应的用户
    同时校验:token是否过期
    """
    # 1. 先查token表，找到对应的记录
    query = select(UserToken).where(UserToken.token == token)
    token_result = await db.execute(query)
    user_token = token_result.scalar_one_or_none()

    # 2. 没有这个token → 返回None
    if not user_token:
        return None
    
    # 3. token过期了 → 返回None
    if user_token.expires_at < datetime.now():
        return None
    
    # 4. 查对应的用户
    user_query = select(User).where(User.id == user_token.user_id)
    user_result = await db.execute(user_query)
    return user_result.scalar_one_or_none()

async def get_user_by_id(db: AsyncSession, user_id: int):
    """
    根据用户ID获取用户信息
    """
    query = select(User).where(User.id == user_id)
    result = await db.execute(query)
    return result.scalar_one_or_none()

async def update_user_avatar(db: AsyncSession, user_id: int, avatar_url: str):
    """
    更新用户头像
    """
    user = await get_user_by_id(db, user_id)
    if not user:
        return None
    user.avatar = avatar_url
    await db.commit()
    await db.refresh(user)
    return user