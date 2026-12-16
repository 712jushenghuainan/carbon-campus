from datetime import UTC, datetime, timedelta

from fastapi import APIRouter, Depends, Query
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.models.base import get_db
from app.models.points_ledger import PointsLedger
from app.models.user import User

router = APIRouter(prefix="/leaderboards", tags=["排行榜"])


@router.get("", summary="排行榜（个人/宿舍/班级）")
def leaderboards(
    board_type: str = Query("personal", alias="type", pattern="^(personal|dorm|class)$"),
    period: str = Query("week", pattern="^(week|month)$"),
    limit: int = Query(50, ge=1, le=200),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    days = 7 if period == "week" else 30
    since = datetime.now(UTC).replace(tzinfo=None) - timedelta(days=days)

    if board_type == "personal":
        rows = (
            db.query(
                User.student_id,
                User.username,
                func.sum(PointsLedger.delta).label("points"),
                func.count(PointsLedger.id).label("count"),
            )
            .join(PointsLedger, PointsLedger.user_id == User.id)
            .filter(
                PointsLedger.created_at >= since,
                User.role == "student",
            )
            .group_by(User.id, User.student_id, User.username)
            .order_by(func.sum(PointsLedger.delta).desc(), User.student_id.asc())
            .limit(limit)
            .all()
        )
        data = [
            {
                "rank": index + 1,
                "studentId": row.student_id,
                "name": row.username,
                "points": int(row.points or 0),
                "count": int(row.count or 0),
            }
            for index, row in enumerate(rows)
        ]
        return {"code": 0, "message": "ok", "data": data}

    if board_type == "dorm":
        rows = (
            db.query(
                User.dorm_id,
                func.sum(PointsLedger.delta).label("points"),
                func.count(PointsLedger.id).label("count"),
                func.count(func.distinct(User.id)).label("member_count"),
            )
            .join(PointsLedger, PointsLedger.user_id == User.id)
            .filter(
                PointsLedger.created_at >= since,
                User.role == "student",
                User.dorm_id.isnot(None),
            )
            .group_by(User.dorm_id)
            .order_by(func.sum(PointsLedger.delta).desc(), User.dorm_id.asc())
            .limit(limit)
            .all()
        )
        data = [
            {
                "rank": index + 1,
                "dormId": row.dorm_id,
                "name": f"宿舍 {row.dorm_id}",
                "points": int(row.points or 0),
                "count": int(row.count or 0),
                "memberCount": int(row.member_count or 0),
            }
            for index, row in enumerate(rows)
        ]
        return {"code": 0, "message": "ok", "data": data}

    # 班级榜依赖 class 表，当前版本尚未建表，先返回空列表，前端显示空态。
    return {"code": 0, "message": "ok", "data": []}
