from pydantic import BaseModel, Field
from decimal import Decimal
from datetime import date

class ActivitySubmit(BaseModel):
    factor_id: int = Field(..., description="碳因子ID")
    amount: Decimal = Field(..., gt=0, description="活动数量(必须大于0)")
    # 真实项目中这里是上传文件，为了联调方便，现在先传个模拟字符串
    image_path: str = Field(..., description="凭证图片路径") 

class ActivityResponse(BaseModel):
    id: int
    reduction: Decimal
    status: str
    message: str