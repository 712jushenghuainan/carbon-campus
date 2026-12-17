from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.security import create_access_token, get_password_hash, verify_password
from app.models.base import get_db
from app.models.user import User
from app.schemas.user import TokenResponse, UserLogin, UserRegister

router = APIRouter(prefix="/auth", tags=["认证管理"])

@router.post("/register", summary="学生注册")
def register(user_in: UserRegister, db: Session = Depends(get_db)):
    # 检查学号是否已存在
    if db.query(User).filter(User.student_id == user_in.student_id).first():
        raise HTTPException(status_code=400, detail="该学号已被注册")
    # End the read transaction before CPU-intensive password hashing.
    db.rollback()
    password_hash = get_password_hash(user_in.password)
    # 创建新用户
    new_user = User(
        student_id=user_in.student_id,
        username=user_in.username,
        password_hash=password_hash
    )
    db.add(new_user)
    db.commit()
    return {"code": 0, "message": "注册成功", "data": None}

@router.post("/login", response_model=TokenResponse, summary="用户登录")
def login(user_in: UserLogin, db: Session = Depends(get_db)):
    user = (
        db.query(User.id, User.role, User.password_hash)
        .filter(User.student_id == user_in.student_id)
        .first()
    )
    # Column values remain usable after releasing the read connection.
    db.rollback()
    if not user or not verify_password(user_in.password, user.password_hash):
        raise HTTPException(status_code=401, detail="学号或密码错误")
    
    # 生成 Token
    access_token = create_access_token(data={"sub": str(user.id), "role": user.role})
    return {"access_token": access_token, "token_type": "bearer", "role": user.role}
