from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.user import User


def get_by_email(db: Session, email: str) -> User | None:
    stmt = select(User).where(User.email == email)
    return db.scalar(stmt)


def get_by_id(db: Session, user_id: int) -> User | None:
    stmt = select(User).where(User.id == user_id)
    return db.scalar(stmt)


def create(
    db: Session,
    *,
    full_name: str,
    email: str,
    hashed_password: str,
    is_active: bool = True,
) -> User:
    user = User(
        full_name=full_name,
        email=email,
        hashed_password=hashed_password,
        is_active=is_active,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    return user
