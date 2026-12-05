from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from datetime import date
from app.models.base import get_db
from app.models.activity import Activity
from app.models.carbon_factor import CarbonFactor
from app.schemas.activity import ActivitySubmit
from app.services.carbon_calc import calculate_reduction, calculate_points

router = APIRouter(prefix="/activities", tags=["低碳打卡"])

@router.post("", summary="提交打卡")
def submit_activity(data: ActivitySubmit, db: Session = Depends(get_db)):
    # 测试阶段，先写死 user_id 为 1（真实情况要从 Token 解析）
    current_user_id = 1
    
    # 1. 查因子，看是否有效
    factor = db.query(CarbonFactor).filter(CarbonFactor.id == data.factor_id, CarbonFactor.status == 1).first()
    if not factor:
        raise HTTPException(status_code=400, detail="碳因子不存在或已停用")

    # 2. 核算减排量
    reduction = calculate_reduction(data.amount, factor.emission_factor)
    
    # 3. 防重复提交（数据库层唯一索引拦截）
    today = date.today()
    new_activity = Activity(
        user_id=current_user_id,
        factor_id=data.factor_id,
        amount=data.amount,
        reduction=reduction,
        image_path=data.image_path,
        biz_date=today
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
            "status": new_activity.status
        }
    }