from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import String, Integer
from config.db_conf import Base

class Tag(Base):
    __tablename__ = "tag"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="标签id,主键自增")

    name: Mapped[str] = mapped_column(String(25), unique=True, nullable=False, comment="标签名称,唯一不重复")

    sort: Mapped[int] = mapped_column(Integer, default=1, nullable=False, comment="排序序号,数字越小越靠前")

