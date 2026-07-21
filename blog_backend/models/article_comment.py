from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, ForeignKey, Text
from config.db_conf import Base

class ArticleComment(Base):
    __tablename__ = "article_comment"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="评论id,主键自增")

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("user.id"), nullable=False, comment="用户id,关联用户表id字段")

    article_id: Mapped[int] = mapped_column(Integer, ForeignKey("article.id"), nullable=False, comment="文章id,关联文章表id字段")

    content: Mapped[str] = mapped_column(Text, nullable=False, comment="评论内容(长文本)")

    status: Mapped[int] = mapped_column(Integer, default=1, nullable=False, comment="0删除, 1正常")