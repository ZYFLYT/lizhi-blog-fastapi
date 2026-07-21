from venv import create
from click import Option
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

# 文章基础模型，抽出来方便复用
class ArticleBase(BaseModel):
    title: str = Field(..., min_length=2, max_length=100, description="文章标题")

    content: str = Field(..., min_length=2, description="文章正文内容")

    category_id: Optional[int] = Field(None, description="文章分类id")

    cover_img: Optional[str] = Field(None, description="文章封面URL")

    is_top: Optional[bool] = Field(False, description="文章是否置顶")

class ArticleCreate(ArticleBase):
    pass

class ArticleUpdate(ArticleBase):
    title: Optional[str] = Field(None, min_length=2, max_length=100, description="修改标题")
    content: Optional[str] = Field(None, min_length=2, description="修改正文内容")
    category_id: Optional[int] = Field(None, description="修改文章分类")
    cover_img: Optional[str] = Field(None, description="修改封面URL")
    is_top: Optional[bool] = Field(None, description="修改文章是否置顶")

# 接口返回给前端的完整article模型
# 模型需要我们自己定义，账号密码不能以并返回
class Article(BaseModel):
    id: int = Field(..., description="文章自增id")
    user_id: int = Field(..., description="作者id")
    create_time: datetime = Field(..., description="创建时间")
    update_time: Optional[datetime] = Field(None, description="修改时间")

    # 必须加：让pydantic支持从SQLalchemy ORM对象读取数据
    class Config:
        from_attributes = True