from sqlalchemy import TIMESTAMP, BigInteger, Column, Enum, String, text

from app.models.base import Base


class User(Base):
    __tablename__ = "user"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    student_id = Column(String(20), unique=True, nullable=False, comment='学号')
    username = Column(String(50), nullable=False, comment='姓名')
    password_hash = Column(String(255), nullable=False, comment='加密密码')
    role = Column(Enum('student', 'reviewer', 'admin'), default='student')
    dorm_id = Column(BigInteger, nullable=True)
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))