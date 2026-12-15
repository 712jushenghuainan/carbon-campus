from pydantic import BaseModel, Field


class UserRegister(BaseModel):
    student_id: str = Field(..., min_length=5, max_length=20, description="学号")
    username: str = Field(..., max_length=50, description="姓名")
    password: str = Field(..., min_length=6, max_length=20, description="密码")

class UserLogin(BaseModel):
    student_id: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str