from fastapi import Header, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from config.db_conf import get_db
from crud.user import get_user_by_token

async def get_current_user(
    authorization: str = Header(None, alias="Authorization"), # 前端请求头传 token
    db: AsyncSession = Depends(get_db)
):
    """
    核心功能：
    1. 前端请求头带 token → 查对应的用户
    2. 没token/过期/无效 → 抛401异常(要求登录)
    """
    # # 1. 没有传token → 要求登录
    # if not token:
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="请先登录"
    #     )
    
    # # 2. 查token对应的用户（自动校验过期）
    # user = await get_user_by_token(db, token)
    # if not user:
    #     raise HTTPException(
    #         status_code=status.HTTP_401_UNAUTHORIZED,
    #         detail="登录已失效，请重新登录"
    #     )
    if not authorization:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="请先登录"
        )
    
    try:
        token_type, token = authorization.split()
        if token_type.lower() != "bearer":
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="认证类型不支持"
            )
    except ValueError:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="认证头格式错误"
        )
    
    user = await get_user_by_token(db, token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="登录已失效，请重新登录"
        )
    
    # 3. 返回当前登录的用户
    return user