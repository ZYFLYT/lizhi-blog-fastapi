from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, ForeignKey, UniqueConstraint
from config.db_conf import Base

class ArticleTag(Base):
    __tablename__ = "article_tag"

    __table_args__ = (
        UniqueConstraint("article_id", "tag_id", name="uq_article_tag"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="文章标签关联中间表id,主键自增")

    article_id: Mapped[int] = mapped_column(Integer, ForeignKey("article.id"), nullable=False, comment="文章id,关联文章表id字段")

    tag_id: Mapped[int] = mapped_column(Integer, ForeignKey("tag.id"), nullable=False, comment="标签id,关联标签表id字段")