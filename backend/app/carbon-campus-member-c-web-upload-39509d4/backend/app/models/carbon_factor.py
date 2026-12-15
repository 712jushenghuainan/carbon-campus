from sqlalchemy import DECIMAL, TIMESTAMP, BigInteger, Column, SmallInteger, String, text

from app.models.base import Base


class CarbonFactor(Base):
    __tablename__ = "carbon_factor"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    name = Column(String(50), nullable=False, comment='行为名称')
    unit = Column(String(20), nullable=False, comment='单位')
    emission_factor = Column(DECIMAL(10, 4), nullable=False, comment='排放/减排因子')
    status = Column(SmallInteger, default=1, comment='1启用 0停用') # 这里改了
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))