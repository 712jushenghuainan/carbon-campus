from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.models.activity import Activity
from app.models.base import get_db
from app.models.points_ledger import PointsLedger
from app.models.user import User

router = APIRouter(prefix="/points", tags=["积分"])


def level_of(points: int) -> str:
    if points >= 1000:
        return "碳中和先锋"
    if points >= 300:
        return "低碳达人"
    if points >= 50:
        return "绿色新星"
    return "低碳新人"


@router.get("/balance", summary="我的积分余额与碳账户概览")
def my_balance(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    points = (
        db.query(func.coalesce(func.sum(PointsLedger.delta), 0))
        .filter(PointsLedger.user_id == current_user.id)
        .scalar()
        or 0
    )
    total_reduction = (
        db.query(func.coalesce(func.sum(Activity.reduction), 0))
        .filter(
            Activity.user_id == current_user.id,
            Activity.status == "approved",
        )
        .scalar()
        or 0
    )
    approved_count = (
        db.query(func.count(Activity.id))
        .filter(
            Activity.user_id == current_user.id,
            Activity.status == "approved",
        )
        .scalar()
        or 0
    )
    pending_count = (
        db.query(func.count(Activity.id))
        .filter(
            Activity.user_id == current_user.id,
            Activity.status == "pending",
        )
        .scalar()
        or 0
    )

    points_int = int(points)
    return {
        "code": 0,
        "message": "ok",
        "data": {
            "points": points_int,
            "level": level_of(points_int),
            "totalReduction": round(float(total_reduction), 3),
            "badgeCount": int(approved_count),
            "approvedCount": int(approved_count),
            "pendingCount": int(pending_count),
        },
    }
