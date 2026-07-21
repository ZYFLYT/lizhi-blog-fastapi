from datetime import datetime
from sqlalchemy import Integer, String, ForeignKey, Index, DateTime, func
from sqlalchemy.orm import Mapped, DeclarativeBase, mapped_column
from config.db_conf import Base

class UserToken(Base):
    __tablename__ = "user_token"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="用户token记录id,主键自增")

    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("user.id"), nullable=False, comment="用户id,关联用户表id字段")

    token: Mapped[str] = mapped_column(String(512), unique=True, nullable=False, comment="用户token")

    expires_at: Mapped[datetime] = mapped_column(DateTime, nullable=False, comment="token过期时间")
    
    __table_args__ = (
        Index("idx_token", "token"),
        Index("idx_user_id", "user_id"),
    )