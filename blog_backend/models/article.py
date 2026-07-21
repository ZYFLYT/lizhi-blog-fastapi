from typing import Optional
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, String, Integer, Text, Boolean

from config.db_conf import Base
from models.users import User
from models.category import Category

class Article(Base):
    __tablename__ = "article"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="文章id,主键自增")

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("user.id"), nullable=False, comment="作者id,关联user表id字段")

    user: Mapped["User"] = relationship("User")

    category_id: Mapped[Optional[int]] = mapped_column(
        Integer, 
        nullable=True, 
        default=None,
        comment="分类id"
        )
    
    # 暂时移除category关系，避免外键约束错误
    # category: Mapped["Category"] = relationship("Category")

    title: Mapped[str] = mapped_column(String(50), nullable=False, comment="文章标题")

    content: Mapped[str] = mapped_column(Text, nullable=False, comment="文章内容(长文本)")

    cover_img: Mapped[str] = mapped_column(String(200), default=None, nullable=True, comment="文章封面图片相对路径")

    content_imgs: Mapped[str] = mapped_column(String(1000), default=None, nullable=True, comment="文章内容图片相对路径")

    like_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="点赞数")

    collect_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="收藏数")

    comment_count: Mapped[int] = mapped_column(Integer, default=0, nullable=False, comment="评论数")

    is_top: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False, comment="是否置顶")

    status: Mapped[int] = mapped_column(Integer, default=1, nullable=False, comment="0草稿, 1发布, 2下架")