from sqlalchemy import TIMESTAMP, BigInteger, Column, Integer, String, text

from app.models.base import Base


class PointsLedger(Base):
    __tablename__ = "points_ledger"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, nullable=False)
    delta = Column(Integer, nullable=False, comment='积分变动')
    reason = Column(String(100), nullable=False, comment='变动原因')
    ref_id = Column(BigInteger, nullable=True, comment='关联记录id')
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))