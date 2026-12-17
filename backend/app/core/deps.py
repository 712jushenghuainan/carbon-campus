
import jwt
from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt import InvalidTokenError
from sqlalchemy.orm import Session

from app.core.config import settings
from app.models.base import get_db
from app.models.user import User

bearer_scheme = HTTPBearer(auto_error=False)


def _unauthorized(detail: str = "未登录或登录已过期") -> HTTPException:
    return HTTPException(
        status_code=401,
        detail=detail,
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db),
) -> User:
    """从 Authorization: Bearer <token> 解析当前用户。"""
    if credentials is None:
        raise _unauthorized()

    try:
        payload = jwt.decode(
            credentials.credentials,
            settings.SECRET_KEY,
            algorithms=[settings.ALGORITHM],
        )
        user_id = payload.get("sub")
        if user_id is None:
            raise _unauthorized("Token 缺少用户信息")
        user_id_int = int(user_id)
    except (InvalidTokenError, ValueError, TypeError):
        raise _unauthorized("Token 无效或已过期")

    user = db.query(User).filter(User.id == user_id_int).first()
    if user is None:
        db.rollback()
        raise _unauthorized("用户不存在")
    # Do not hold a connection between the auth dependency and sync handler.
    # Detach loaded scalar fields first so rollback cannot expire them and
    # trigger another query when the handler reads the authenticated user.
    db.expunge(user)
    db.rollback()
    return user


def require_roles(*roles: str):
    """角色依赖：只有指定角色可以访问。"""

    def checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in roles:
            raise HTTPException(status_code=403, detail="无权限执行该操作")
        return current_user

    return checker
