from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from app.models.base import get_db
from app.models.activity import Activity
from app.services.carbon_calc import calculate_points
from app.models.points_ledger import PointsLedger

router = APIRouter(prefix="/review", tags=["审核工作台"])

@router.post("/{activity_id}/approve", summary="审核通过并发放积分")
def approve_activity(activity_id: int, db: Session = Depends(get_db)):
    # 1. 查打卡记录
    activity = db.query(Activity).filter(Activity.id == activity_id).first()
    if not activity:
        raise HTTPException(status_code=404, detail="记录不存在")
    if activity.status != "pending":
        raise HTTPException(status_code=400, detail="该记录已审核过，请勿重复操作")

    # 2. 更改状态为通过
    activity.status = "approved"
    
    # 3. 计算积分 (使用我们在 services 里写的纯函数)
    points = calculate_points(activity.reduction)
    
    # 4. 写入积分账本
    ledger = PointsLedger(
        user_id=activity.user_id,
        delta=points,
        reason="低碳打卡审核通过",
        ref_id=activity.id
    )
    db.add(ledger)
    db.commit()
    
    return {
        "code": 0, 
        "message": "审核通过，积分已发放", 
        "data": {"points_issued": points}
    }