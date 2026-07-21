from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, ForeignKey, UniqueConstraint
from config.db_conf import Base

class ArticleLike(Base):
    __tablename__ = "article_like"

    __table_args__ = (
        UniqueConstraint("user_id", "article_id", name="uq_user_article_like"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="点赞记录id,主键自增")

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("user.id"), nullable=False, comment="点赞用户id,关联用户表id字段")

    comment: Mapped[int] = mapped_column(Integer, ForeignKey("article_comment.id"), nullable=False, comment="被点赞的评论id,关联评论表id字段")