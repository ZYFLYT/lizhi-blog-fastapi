from pydantic import BaseModel, Field, ConfigDict
from typing import Optional


# 基础用户字段
class UserBase(BaseModel):
    username: str = Field(..., min_length=1, max_length=50)
    nickname: Optional[str] = Field("默认用户", max_length=50)
    avatar: Optional[str] = Field(
        default="/static/avatars/default.jpg",
        description="头像路径：默认或用户上传的路径"
    )

# user_info 对应的类 : 基础类+Info类
class UserInfoResponse(UserBase):
    id: int
    status: int

    # 模型类配置
    model_config = ConfigDict(
        # 允许从ORM中取值
        from_attributes=True,
    )


# data 数据类型
class UserAuthResponse(BaseModel):
    token: str
    user_info: UserInfoResponse = Field(..., alias="userinfo")

    # 模型类配置
    model_config = ConfigDict(
        # alias 别名和字段名兼容
        populate_by_name=True,
        # 允许从ORM中取值
        from_attributes=True,
    )


# 注册，需要密码
class UserCreate(UserBase):
    password: str = Field(..., min_length=6, max_length=50, description="密码(需要加密)")

# 登录
class UserLogin(BaseModel):
    username: str
    password: str

class UserUpdateName(BaseModel):
    username: Optional[str] = Field(None, min_length=1, max_length=50)
    nickname: Optional[str] = Field(None, max_length=50)
    avatar: Optional[str] = Field(
        default=None,
        description="头像路径：默认或用户上传的路径"
    )

# class UserResponse(UserBase):
#     id: int
#     status: int
    
#     class Config:
#         from_attributes = True