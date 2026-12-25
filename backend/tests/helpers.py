from datetime import date, timedelta
from decimal import Decimal

from app.core.security import create_access_token, get_password_hash
from app.models.activity import Activity
from app.models.carbon_factor import CarbonFactor
from app.models.task import Task, TaskParticipation
from app.models.user import User

_PASSWORD_HASH = get_password_hash("Password123!")


def add_user(db, role="student", student_id="stu00001", username="测试学生", dorm_id=1):
    user = User(
        student_id=student_id,
        username=username,
        password_hash=_PASSWORD_HASH,
        role=role,
        dorm_id=dorm_id,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user


def token_for(user):
    return create_access_token(data={"sub": str(user.id), "role": user.role})


def headers_for(user):
    return {"Authorization": f"Bearer {token_for(user)}"}


def add_factor(db, name="步行", ef="0.1710", status=1, unit="km"):
    factor = CarbonFactor(
        name=name,
        unit=unit,
        emission_factor=Decimal(ef),
        status=status,
    )
    db.add(factor)
    db.commit()
    db.refresh(factor)
    return factor


def add_activity(db, user, factor, status="pending", amount="1.00", reduction="0.171"):
    activity = Activity(
        user_id=user.id,
        factor_id=factor.id,
        amount=Decimal(amount),
        reduction=Decimal(reduction),
        image_path="evidence/test.jpg",
        status=status,
        biz_date=date.today(),
    )
    db.add(activity)
    db.commit()
    db.refresh(activity)
    return activity


def add_task(db, *, category="低碳行动", target_count=1, points=20, status="active"):
    today = date.today()
    task = Task(
        title="测试低碳任务",
        description="测试说明",
        category=category,
        points=points,
        target_count=target_count,
        start_date=today - timedelta(days=1),
        end_date=today + timedelta(days=7),
        status=status,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def join_task(db, task, user, status="joined", progress=0):
    part = TaskParticipation(
        task_id=task.id,
        user_id=user.id,
        status=status,
        progress=progress,
    )
    db.add(part)
    db.commit()
    db.refresh(part)
    return part
