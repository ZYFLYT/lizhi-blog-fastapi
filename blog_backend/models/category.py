from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer
from config.db_conf import Base

class Category(Base):
    __tablename__ = "category"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="分类id,主键自增")

    name: Mapped[str] = mapped_column(String(25), unique=True, nullable=False, comment="分类名称,唯一不重复")

    sort: Mapped[int] = mapped_column(Integer, default=1, nullable=False, comment="排序序号,数字越小越靠前")
               