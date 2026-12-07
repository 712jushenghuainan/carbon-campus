from datetime import date

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.models.activity import Activity
from app.models.base import get_db
from app.models.carbon_factor import CarbonFactor
from app.models.user import User
from app.schemas.activity import ActivitySubmit
from app.services.carbon_calc import calculate_reduction

router = APIRouter(prefix="/activities", tags=["低碳打卡"])


@router.post("", summary="提交打卡")
def submit_activity(
    data: ActivitySubmit,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    factor = (
        db.query(CarbonFactor)
        .filter(CarbonFactor.id == data.factor_id, CarbonFactor.status == 1)
        .first()
    )
    if not factor:
        raise HTTPException(status_code=400, detail="碳因子不存在或已停用")

    today = date.today()
    exists = (
        db.query(Activity)
        .filter(
            Activity.user_id == current_user.id,
            Activity.factor_id == data.factor_id,
            Activity.biz_date == today,
        )
        .first()
    )
    if exists:
        raise HTTPException(status_code=400, detail="你今天已经打过这个卡了，明天再来吧！")

    reduction = calculate_reduction(data.amount, factor.emission_factor)
    new_activity = Activity(
        user_id=current_user.id,
        factor_id=data.factor_id,
        amount=data.amount,
        reduction=reduction,
        image_path=data.image_path,
        biz_date=today,
    )

    try:
        db.add(new_activity)
        db.commit()
        db.refresh(new_activity)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=400, detail="你今天已经打过这个卡了，明天再来吧！")

    return {
        "code": 0,
        "message": "打卡成功，等待审核",
        "data": {
            "activity_id": new_activity.id,
            "reduction": float(reduction),
            "status": new_activity.status,
        },
    }


@router.get("/my", summary="我的打卡记录")
def my_activities(
    limit: int = Query(50, ge=1, le=200),
    offset: int = Query(0, ge=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    rows = (
        db.query(Activity, CarbonFactor)
        .join(CarbonFactor, Activity.factor_id == CarbonFactor.id)
        .filter(Activity.user_id == current_user.id)
        .order_by(Activity.biz_date.desc(), Activity.id.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )

    data = [
        {
            "id": activity.id,
            "factorId": activity.factor_id,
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
        for activity, factor in rows
    ]
    return {"code": 0, "message": "ok", "data": data}
