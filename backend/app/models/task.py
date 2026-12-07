from sqlalchemy import (
    BigInteger,
    Column,
    Date,
    Enum,
    Integer,
    String,
    TIMESTAMP,
    UniqueConstraint,
    text,
)

from app.models.base import Base


class Task(Base):
    __tablename__ = "task"

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    title = Column(String(100), nullable=False, comment="任务标题")
    description = Column(String(500), nullable=True, comment="任务说明")
    category = Column(String(30), nullable=False, default="低碳行动", comment="任务分类")
    points = Column(Integer, nullable=False, default=10, comment="完成奖励积分")
    target_count = Column(Integer, nullable=False, default=1, comment="目标次数")
    start_date = Column(Date, nullable=False, comment="开始日期")
    end_date = Column(Date, nullable=False, comment="结束日期")
    status = Column(Enum("active", "closed"), default="active", comment="任务状态")
    created_by = Column(BigInteger, nullable=True, comment="创建人")
    created_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))


class TaskParticipation(Base):
    __tablename__ = "task_participation"
    __table_args__ = (
        UniqueConstraint("task_id", "user_id", name="uk_task_participation_task_user"),
    )

    id = Column(BigInteger, primary_key=True, autoincrement=True)
    task_id = Column(BigInteger, nullable=False, comment="任务ID")
    user_id = Column(BigInteger, nullable=False, comment="用户ID")
    status = Column(
        Enum("joined", "completed", "abandoned"),
        default="joined",
        comment="参与状态",
    )
    progress = Column(Integer, nullable=False, default=0, comment="当前进度")
    joined_at = Column(TIMESTAMP, server_default=text("CURRENT_TIMESTAMP"))
    completed_at = Column(TIMESTAMP, nullable=True)
