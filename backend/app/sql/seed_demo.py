"""Create local-only demo users; password values come from environment variables."""

import os

from sqlalchemy.orm import Session

from app.core.security import get_password_hash
from app.models.base import SessionLocal
from app.models.user import User

DEMO_USERS = (
    ("S20260001", "演示学生", "student", "DEMO_STUDENT_PASSWORD"),
    ("R20260001", "演示审核员", "reviewer", "DEMO_REVIEWER_PASSWORD"),
    ("A20260001", "演示管理员", "admin", "DEMO_ADMIN_PASSWORD"),
)


def seed_demo_users(db: Session) -> int:
    created = 0
    for student_id, username, role, password_variable in DEMO_USERS:
        if db.query(User).filter(User.student_id == student_id).first():
            continue
        password = os.getenv(password_variable)
        if not password:
            raise RuntimeError(f"Set {password_variable} before creating demo accounts")
        db.add(
            User(
                student_id=student_id,
                username=username,
                role=role,
                password_hash=get_password_hash(password),
            )
        )
        created += 1
    db.commit()
    return created


def main() -> None:
    with SessionLocal() as db:
        created = seed_demo_users(db)
    print(f"Demo accounts ready; created {created} new user(s).")


if __name__ == "__main__":
    main()
