from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_roles
from app.models.base import get_db
from app.models.carbon_factor import CarbonFactor
from app.models.task import Task, TaskParticipation
from app.models.user import User
from app.schemas.task import TaskCreate

router = APIRouter(prefix="/tasks", tags=["任务中心"])

ACTIVE_STATUSES = ("joined", "completed")


def _task_dict(task: Task, part: TaskParticipation | None, participant_count: int) -> dict:
    return {
        "id": task.id,
        "title": task.title,
        "description": task.description,
        "category": task.category,
        "points": task.points,
        "targetCount": task.target_count,
        "startDate": task.start_date.isoformat(),
        "endDate": task.end_date.isoformat(),
        "status": task.status,
        "joined": bool(part and part.status in ACTIVE_STATUSES),
        "participationStatus": part.status if part else None,
        "progress": part.progress if part else 0,
        "participantCount": participant_count,
    }


@router.get("", summary="任务列表")
def list_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    tasks = (
        db.query(Task)
        .filter(Task.status == "active", Task.end_date >= date.today())
        .order_by(Task.end_date.asc(), Task.id.asc())
        .all()
    )
    task_ids = [task.id for task in tasks]
    parts = {}
    counts = {}
    if task_ids:
        parts = {
            part.task_id: part
            for part in db.query(TaskParticipation)
            .filter(
                TaskParticipation.user_id == current_user.id,
                TaskParticipation.task_id.in_(task_ids),
            )
            .all()
        }
        counts = dict(
            db.query(TaskParticipation.task_id, func.count(TaskParticipation.id))
            .filter(
                TaskParticipation.task_id.in_(task_ids),
                TaskParticipation.status.in_(ACTIVE_STATUSES),
            )
            .group_by(TaskParticipation.task_id)
            .all()
        )

    return {
        "code": 0,
        "message": "ok",
        "data": [
            _task_dict(task, parts.get(task.id), int(counts.get(task.id, 0)))
            for task in tasks
        ],
    }


@router.get("/my", summary="我的任务")
def my_tasks(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(Task, TaskParticipation)
        .join(TaskParticipation, TaskParticipation.task_id == Task.id)
        .filter(
            TaskParticipation.user_id == current_user.id,
            TaskParticipation.status.in_(ACTIVE_STATUSES),
        )
        .order_by(TaskParticipation.joined_at.desc())
        .all()
    )
    data = []
    for task, part in rows:
        count = (
            db.query(func.count(TaskParticipation.id))
            .filter(
                TaskParticipation.task_id == task.id,
                TaskParticipation.status.in_(ACTIVE_STATUSES),
            )
            .scalar()
            or 0
        )
        item = _task_dict(task, part, int(count))
        item["joinedAt"] = (
            part.joined_at.isoformat()
            if hasattr(part.joined_at, "isoformat")
            else part.joined_at
        )
        data.append(item)
    return {"code": 0, "message": "ok", "data": data}


@router.post("/{task_id}/join", summary="报名任务")
def join_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("student")),
):
    task = (
        db.query(Task)
        .filter(Task.id == task_id, Task.status == "active", Task.end_date >= date.today())
        .first()
    )
    if not task:
        raise HTTPException(status_code=404, detail="任务不存在或已结束")

    part = (
        db.query(TaskParticipation)
        .filter(
            TaskParticipation.task_id == task_id,
            TaskParticipation.user_id == current_user.id,
        )
        .first()
    )
    if part and part.status in ACTIVE_STATUSES:
        raise HTTPException(status_code=400, detail="你已经报名过该任务")

    if part:
        part.status = "joined"
        part.progress = 0
        part.joined_at = datetime.utcnow()
    else:
        part = TaskParticipation(task_id=task_id, user_id=current_user.id)
        db.add(part)

    db.commit()
    return {
        "code": 0,
        "message": "报名成功",
        "data": {"taskId": task_id, "status": "joined", "progress": 0},
    }


@router.post("/{task_id}/abandon", summary="放弃任务")
def abandon_task(
    task_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("student")),
):
    part = (
        db.query(TaskParticipation)
        .filter(
            TaskParticipation.task_id == task_id,
            TaskParticipation.user_id == current_user.id,
        )
        .first()
    )
    if not part or part.status == "abandoned":
        raise HTTPException(status_code=400, detail="你还没有报名该任务")
    if part.status == "completed":
        raise HTTPException(status_code=400, detail="已完成的任务不能放弃")

    part.status = "abandoned"
    db.commit()
    return {"code": 0, "message": "已放弃任务", "data": {"taskId": task_id}}


@router.post("", summary="创建任务（管理员）")
def create_task(
    data: TaskCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    if data.end_date < data.start_date:
        raise HTTPException(status_code=400, detail="结束日期不能早于开始日期")

    if data.category != "低碳行动":
        factor = (
            db.query(CarbonFactor)
            .filter(CarbonFactor.name == data.category, CarbonFactor.status == 1)
            .first()
        )
        if not factor:
            raise HTTPException(
                status_code=400,
                detail="分类必须是有效碳因子名称，或使用「低碳行动」作为通用任务",
            )

    task = Task(
        title=data.title,
        description=data.description,
        category=data.category,
        points=data.points,
        target_count=data.target_count,
        start_date=data.start_date,
        end_date=data.end_date,
        status="active",
        created_by=current_user.id,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return {"code": 0, "message": "任务创建成功", "data": _task_dict(task, None, 0)}
