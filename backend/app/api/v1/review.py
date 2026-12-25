from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.deps import require_roles
from app.core.metrics import TASK_FAILURES
from app.models.activity import Activity
from app.models.base import get_db
from app.models.carbon_factor import CarbonFactor
from app.models.points_ledger import PointsLedger
from app.models.user import User
from app.services.carbon_calc import calculate_points
from app.services.task_progress import apply_activity_to_tasks

router = APIRouter(prefix="/review", tags=["审核工作台"])


@router.get("/pending", summary="待审核打卡列表")
def pending_activities(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("reviewer", "admin")),
):
    rows = (
        db.query(Activity, User, CarbonFactor)
        .join(User, Activity.user_id == User.id)
        .join(CarbonFactor, Activity.factor_id == CarbonFactor.id)
        .filter(Activity.status == "pending")
        .order_by(Activity.created_at.asc(), Activity.id.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    data = [
        {
            "id": activity.id,
            "studentId": student.student_id,
            "studentName": student.username,
            "factorName": factor.name,
            "amount": float(activity.amount),
            "reduction": float(activity.reduction),
            "imagePath": activity.image_path,
            "status": activity.status,
            "date": activity.biz_date.isoformat(),
            "createdAt": (
                activity.created_at.isoformat()
                if hasattr(activity.created_at, "isoformat")
                else activity.created_at
            ),
        }
        for activity, student, factor in rows
    ]
    return {"code": 0, "message": "ok", "data": data}


@router.post("/{activity_id}/approve", summary="审核通过并发放积分")
def approve_activity(
    activity_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("reviewer", "admin")),
):
    activity = (
        db.query(Activity)
        .filter(Activity.id == activity_id)
        .with_for_update()
        .first()
    )
    if not activity:
        raise HTTPException(status_code=404, detail="记录不存在")
    if activity.status != "pending":
        raise HTTPException(status_code=400, detail="该记录已审核过，请勿重复操作")

    activity.status = "approved"
    points = calculate_points(activity.reduction)
    ledger = PointsLedger(
        user_id=activity.user_id,
        delta=points,
        reason="低碳打卡审核通过",
        ref_id=activity.id,
    )
    db.add(ledger)
    try:
        task_progress = apply_activity_to_tasks(db, activity)
    except Exception:
        TASK_FAILURES.labels(operation="activity_task_progress").inc()
        db.rollback()
        raise
    db.commit()

    return {
        "code": 0,
        "message": "审核通过，积分已发放",
        "data": {
            "points_issued": points,
            "task_progress": task_progress,
        },
    }
