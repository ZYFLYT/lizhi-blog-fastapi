import token
from fastapi import APIRouter, Depends, HTTPException, Header
from sqlalchemy.ext.asyncio import AsyncSession
from schemas.user import UserCreate, UserAuthResponse, UserInfoResponse, UserLogin

from config.db_conf import get_db
from crud import user
from utils.response import success_response
from starlette import status

from fastapi import File
from config.settings import AVATAR_UPLOAD_DIR, AVATAR_URL_PREFIX
from crud import user as user_crud
from utils.current_user import get_current_user
from models.users import User
import uuid
import aiofiles


router = APIRouter(prefix="/api/user", tags=["users"])

@router.post("/register")
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    # 注册逻辑，验证用户是否存在->创建用户->生成token->响应结果
    created_user = await user.create_user(db, user_data)
    token = await user.create_token(db, created_user.id)
    response_data = UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(created_user))
    return success_response(message="注册成功", data=response_data)

@router.post("/login")
async def login(user_data: UserLogin, db: AsyncSession = Depends(get_db)):
    # 登录逻辑，验证用户是否存在->验证密码->生成token->响应结果
    login_user = await user.authenticate_user(db, user_data.username, user_data.password)
    if not login_user: # 用户不存在或者密码错误
        return HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="用户名或密码错误")
    token = await user.create_token(db, login_user.id)
    response_data = UserAuthResponse(token=token, user_info=UserInfoResponse.model_validate(login_user))
    return success_response(message="登录成功", data=response_data)




@router.post("/update_avatar")
async def update_avatar(
    avatar: bytes = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    # 生成唯一文件名
    filename = f"{uuid.uuid4().hex}.jpg"
    file_path = AVATAR_UPLOAD_DIR / filename
    # 异步写入文件
    async with aiofiles.open(file_path, "wb") as f:
        await f.write(avatar)
    # 更新用户头像
    avatar_url = f"{AVATAR_URL_PREFIX}/{filename}"
    await user_crud.update_user_avatar(db, current_user.id, avatar_url)
    return success_response(message="头像更新成功", data={"avatar_url": avatar_url})

@router.get("/info/{user_id}")
async def get_user_info(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    user_info = await user_crud.get_user_by_id(db, user_id)
    if not user_info:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="用户不存在")
    return success_response(message="获取用户信息成功", data=UserInfoResponse.model_validate(user_info))