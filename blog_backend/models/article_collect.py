from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, ForeignKey, UniqueConstraint
from config.db_conf import Base

class ArticleCollect(Base):
    __tablename__ = "article_collect"
    
    __table_args__ = (
        UniqueConstraint("user_id", "article_id", name="uq_user_article_collect"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="收藏记录id,主键自增")

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("user.id"), nullable=False, comment="收藏用户id,关联用户表id字段")

    article_id: Mapped[int] = mapped_column(Integer, ForeignKey("article.id"), nullable=False, comment="收藏文章id,关联文章表id字段")