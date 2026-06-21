from sqlalchemy import delete, select

from app.db.base import Base
from app.db.session import SessionLocal, engine
from app.models.task import Task
from app.models.user import User


SAMPLE_EMAIL = "sample.user@example.com"


def main() -> None:
    # 1) Create the tables mapped by SQLAlchemy metadata.
    Base.metadata.create_all(bind=engine)

    # 2) Remove the sample row if this script was already run before.
    with SessionLocal() as session:
        session.execute(delete(User).where(User.email == SAMPLE_EMAIL))
        session.commit()

    # 3) Insert one sample user.
    with SessionLocal() as session:
        user = User(
            full_name="Sample User",
            email=SAMPLE_EMAIL,
            hashed_password="hashed-password-placeholder",
            is_active=True,
        )
        session.add(user)
        session.commit()
        session.refresh(user)
        user_id = user.id

    # 4) Query the same user back and print it.
    with SessionLocal() as session:
        stmt = select(User).where(User.id == user_id)
        result = session.execute(stmt)
        loaded_user = result.scalar_one()
        print(loaded_user)


if __name__ == "__main__":
    main()