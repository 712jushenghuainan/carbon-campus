from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.models.base import get_db
from app.models.carbon_factor import CarbonFactor

router = APIRouter(prefix="/factors", tags=["碳因子管理"])

@router.get("", summary="获取所有启用的碳因子")
def get_active_factors(db: Session = Depends(get_db)):
    factors = db.query(CarbonFactor).filter(CarbonFactor.status == 1).all()
    data = [{"id": f.id, "name": f.name, "unit": f.unit, "ef": float(f.emission_factor)} for f in factors]
    return {"code": 0, "message": "ok", "data": data}