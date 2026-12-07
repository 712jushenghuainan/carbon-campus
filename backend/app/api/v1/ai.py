from datetime import date, datetime, time, timedelta

from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.models.activity import Activity
from app.models.base import get_db
from app.models.carbon_factor import CarbonFactor
from app.models.points_ledger import PointsLedger
from app.models.user import User
from app.schemas.ai import AIChatRequest

router = APIRouter(prefix="/ai", tags=["AI 助手"])


def _week_stats(db: Session, user_id: int) -> dict:
    start_date = date.today() - timedelta(days=6)
    rows = (
        db.query(
            CarbonFactor.name,
            func.count(Activity.id).label("count"),
            func.sum(Activity.reduction).label("reduction"),
        )
        .join(CarbonFactor, Activity.factor_id == CarbonFactor.id)
        .filter(
            Activity.user_id == user_id,
            Activity.status == "approved",
            Activity.biz_date >= start_date,
        )
        .group_by(CarbonFactor.id, CarbonFactor.name)
        .order_by(func.count(Activity.id).desc(), func.sum(Activity.reduction).desc())
        .all()
    )
    count = sum(int(row.count or 0) for row in rows)
    reduction = sum(float(row.reduction or 0) for row in rows)
    top = rows[0].name if rows else None

    points = (
        db.query(func.coalesce(func.sum(PointsLedger.delta), 0))
        .filter(
            PointsLedger.user_id == user_id,
            PointsLedger.created_at >= datetime.combine(start_date, time.min),
        )
        .scalar()
        or 0
    )

    return {
        "count": count,
        "reduction": round(reduction, 3),
        "points": int(points),
        "top": top,
    }


def _weekly_report(db: Session, user_id: int) -> dict:
    stats = _week_stats(db, user_id)
    if stats["count"] == 0:
        report = (
            "本周还没有已通过的低碳打卡。建议先从步行、骑行、节水节电等"
            "容易坚持的小行动开始，提交后等待审核通过即可获得积分。"
        )
        suggestions = [
            "每天选择一次步行或骑行代替短途乘车",
            "宿舍随手关灯、节约用水",
            "打卡时上传清晰凭证，减少审核驳回",
        ]
    else:
        top = stats["top"] or "低碳行动"
        report = (
            f"本周你完成 {stats['count']} 次低碳打卡，累计减排 "
            f"{stats['reduction']:.3f} kg，获得 {stats['points']} 积分。"
            f"最常做的是「{top}」，继续保持。"
        )
        suggestions = [
            f"继续坚持「{top}」，尝试把频率稳定到每天一次",
            "可以搭配公交/地铁出行，扩大减排量",
            "邀请室友一起参与，宿舍榜会同步累计",
        ]

    return {
        "report": report,
        "highlights": [
            f"本周通过审核 {stats['count']} 次",
            f"累计减排 {stats['reduction']:.3f} kg",
            f"获得积分 {stats['points']}",
        ],
        "suggestions": suggestions,
        "source": "rule",
        "degraded": True,
        "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }


@router.post("/weekly-report", summary="生成我的低碳周报")
def weekly_report(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return {"code": 0, "message": "ok", "data": _weekly_report(db, current_user.id)}


@router.get("/weekly", summary="生成我的低碳周报（兼容旧路径）", include_in_schema=False)
def weekly_report_compat(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return {"code": 0, "message": "ok", "data": _weekly_report(db, current_user.id)}


@router.post("/chat", summary="低碳问答")
def chat(
    data: AIChatRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    message = data.message.strip()
    stats = _week_stats(db, current_user.id)

    if "积分" in message:
        answer = (
            "积分按减排量换算，当前规则约为每 1 kg 减排对应 100 积分，"
            f"你本周已获得 {stats['points']} 积分。积分来自审核通过的打卡，"
            "重复打卡或未通过审核不会发放。"
        )
    elif "任务" in message:
        answer = (
            "可以在任务中心报名低碳任务，完成任务目标后可获得额外积分。"
            "当前任务进度由参与记录维护，报名后可在「我的任务」查看。"
        )
    elif "怎么" in message or "如何" in message or "建议" in message:
        top = stats["top"] or "步行、骑行"
        answer = (
            f"你本周已通过 {stats['count']} 次打卡、减排 {stats['reduction']:.3f} kg。"
            f"建议继续坚持「{top}」，并尝试公交/地铁、节水节电、光盘行动等场景；"
            "每次打卡上传清晰凭证，审核通过后积分会自动入账。"
        )
    else:
        answer = (
            "你可以问我：本周减排多少、怎么提高积分、有哪些低碳行动、"
            "任务怎么报名等。当前回答由规则模板生成，未调用外部大模型。"
        )

    return {
        "code": 0,
        "message": "ok",
        "data": {
            "answer": answer,
            "source": "rule",
            "degraded": True,
            "generatedAt": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        },
    }
