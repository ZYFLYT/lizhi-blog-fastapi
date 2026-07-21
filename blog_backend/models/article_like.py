from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, Integer, UniqueConstraint
from config.db_conf import Base
from .users import User
from .article import Article

class ArticleLike(Base):
    __tablename__ = "article_like"

    # 唯一联合：同一个用户不能对同一片文章重复点赞
    __table_args__ = (
        UniqueConstraint("user_id", "article_id", name="uq_user_article_like"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="点赞记录id,主键自增")

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("user.id"), nullable=False, comment="点赞用户id,关联用户表id字段")

    user: Mapped[User] = relationship("User")

    article_id: Mapped[int] = mapped_column(Integer, ForeignKey("article.id"), nullable=False, comment="点赞文章id,关联文章表id字段")

    article: Mapped[Article] = relationship("Article")