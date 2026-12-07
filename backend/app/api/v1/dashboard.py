from datetime import date, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.deps import get_current_user, require_roles
from app.models.activity import Activity
from app.models.base import get_db
from app.models.carbon_factor import CarbonFactor
from app.models.points_ledger import PointsLedger
from app.models.user import User

router = APIRouter(prefix="/dashboard", tags=["数据看板"])


def _period_start(period: str) -> date:
    days = 7 if period == "week" else 30
    return date.today() - timedelta(days=days - 1)


@router.get("/summary", summary="看板汇总")
def summary(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    total_reduction = (
        db.query(func.coalesce(func.sum(Activity.reduction), 0))
        .filter(Activity.status == "approved")
        .scalar()
        or 0
    )
    total_points = (
        db.query(func.coalesce(func.sum(PointsLedger.delta), 0)).scalar() or 0
    )
    student_count = (
        db.query(func.count(User.id)).filter(User.role == "student").scalar() or 0
    )
    approved_count = (
        db.query(func.count(Activity.id))
        .filter(Activity.status == "approved")
        .scalar()
        or 0
    )
    pending_count = (
        db.query(func.count(Activity.id))
        .filter(Activity.status == "pending")
        .scalar()
        or 0
    )

    return {
        "code": 0,
        "message": "ok",
        "data": {
            "totalReduction": round(float(total_reduction), 3),
            "totalPoints": int(total_points),
            "studentCount": int(student_count),
            "activityCount": int(approved_count),
            "approvedCount": int(approved_count),
            "pendingCount": int(pending_count),
        },
    }


@router.get("/trend", summary="近 N 日减排与积分趋势")
def trend(
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    start = date.today() - timedelta(days=days - 1)

    reduction_rows = (
        db.query(Activity.biz_date, func.sum(Activity.reduction))
        .filter(
            Activity.status == "approved",
            Activity.biz_date >= start,
        )
        .group_by(Activity.biz_date)
        .all()
    )
    reduction_map = {
        str(row[0]): float(row[1] or 0)
        for row in reduction_rows
    }

    point_rows = (
        db.query(func.date(PointsLedger.created_at), func.sum(PointsLedger.delta))
        .filter(func.date(PointsLedger.created_at) >= start.isoformat())
        .group_by(func.date(PointsLedger.created_at))
        .all()
    )
    point_map = {
        str(row[0]): int(row[1] or 0)
        for row in point_rows
    }

    dates = [(start + timedelta(days=i)).isoformat() for i in range(days)]
    return {
        "code": 0,
        "message": "ok",
        "data": {
            "dates": dates,
            "reduction": [round(reduction_map.get(d, 0), 3) for d in dates],
            "points": [point_map.get(d, 0) for d in dates],
        },
    }


@router.get("/composition", summary="低碳行为结构占比")
def composition(
    period: str = Query("week", pattern="^(week|month)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    start = _period_start(period)
    rows = (
        db.query(
            CarbonFactor.name,
            func.sum(Activity.reduction).label("value"),
            func.count(Activity.id).label("count"),
        )
        .join(CarbonFactor, Activity.factor_id == CarbonFactor.id)
        .filter(
            Activity.status == "approved",
            Activity.biz_date >= start,
        )
        .group_by(CarbonFactor.id, CarbonFactor.name)
        .order_by(func.sum(Activity.reduction).desc())
        .all()
    )

    total = sum(float(row.value or 0) for row in rows)
    data = [
        {
            "name": row.name,
            "value": round(float(row.value or 0), 3),
            "count": int(row.count or 0),
            "percentage": round(float(row.value or 0) / total * 100, 1) if total else 0,
        }
        for row in rows
    ]
    return {"code": 0, "message": "ok", "data": data}


@router.get("/class-compare", summary="班级减排对比（暂未接入班级表）")
def class_compare(
    period: str = Query("week", pattern="^(week|month)$"),
    db: Session = Depends(get_db),
    current_user: User = Depends(require_roles("admin")),
):
    # 当前 user 表只有 dorm_id，没有 class_id，班级表也未建立；
    # 先返回空列表，前端显示“班级数据未接入”，不造假数据。
    return {"code": 0, "message": "班级数据未接入", "data": []}
