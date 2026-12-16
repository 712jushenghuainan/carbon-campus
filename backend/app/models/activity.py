from sqlalchemy import (
    DECIMAL,
    TIMESTAMP,
    BigInteger,
    Column,
    Date,
    Enum,
    String,
    UniqueConstraint,
    text,
)

from app.models.base import Base


class Activity(Base):
    __tablename__ = "activity"
    __table_args__ = (
        UniqueConstraint("user_id", "factor_id", "biz_date", name="uk_activity_user_factor_date"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)
    factor_id = Column(BigInteger, nullable=False)
    amount = Column(DECIMAL(10, 2), nullable=False, comment='活动数量')
    reduction = Column(DECIMAL(10, 3), nullable=False, comment='减排量kg')
    image_path = Column(String(255), nullable=True)
    status = Column(Enum('pending', 'approved', 'rejected'), default='pending')
    biz_date = Column(Date, nullable=False, comment='业务日期')
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))