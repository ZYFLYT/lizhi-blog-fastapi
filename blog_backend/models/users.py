from sqlalchemy import String, Integer, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from config.db_conf import Base

class User(Base):
    __tablename__ = "user"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True, comment="用户id,主键自增")

    username: Mapped[str] = mapped_column(String(50), unique=True, nullable=False, comment="登录账号,唯一不可重复")

    password: Mapped[str] = mapped_column(String(100), nullable=False, comment="登录密码(加密储存,不存明文)")

    nickname: Mapped[str] = mapped_column(String(50), default="默认用户", nullable=True, comment="用户昵称")

    avatar: Mapped[str] = mapped_column(String(100), default="", nullable=True, comment="头像相对路径")

    status: Mapped[int] = mapped_column(Integer, default=1, nullable=False, comment="账号状态:1=正常 0=已注销 2=封禁")