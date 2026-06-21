from sqlalchemy import select
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.task import Task, TaskStatus


def create(
    db: Session,
    *,
    user_id: int,
    title: str,
    description: str | None = None,
    status: TaskStatus = TaskStatus.TODO,
) -> Task:
    task = Task(
        user_id=user_id,
        title=title,
        description=description,
        status=status,
    )
    db.add(task)
    db.commit()
    db.refresh(task)
    return task


def get_by_id_for_user(db: Session, *, task_id: int, user_id: int) -> Task | None:
    stmt = select(Task).where(Task.id == task_id, Task.user_id == user_id)
    return db.scalar(stmt)


def count_by_user(db: Session, *, user_id: int, status: TaskStatus | None = None) -> int:
    stmt = select(func.count()).select_from(Task).where(Task.user_id == user_id)
    if status is not None:
        stmt = stmt.where(Task.status == status)
    return db.scalar(stmt) or 0


def list_by_user(
    db: Session,
    *,
    user_id: int,
    status: TaskStatus | None = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    page: int = 1,
    page_size: int = 20,
) -> list[Task]:
    stmt = select(Task).where(Task.user_id == user_id)
    if status is not None:
        stmt = stmt.where(Task.status == status)

    sort_column = Task.created_at if sort_by == "created_at" else Task.updated_at
    if sort_order == "asc":
        stmt = stmt.order_by(sort_column.asc(), Task.id.asc())
    else:
        stmt = stmt.order_by(sort_column.desc(), Task.id.desc())

    offset_value = (page - 1) * page_size
    stmt = stmt.offset(offset_value).limit(page_size)
    return list(db.scalars(stmt).all())


def update(
    db: Session,
    task: Task,
    *,
    title: str | None = None,
    description: str | None = None,
    status: TaskStatus | None = None,
) -> Task:
    if title is not None:
        task.title = title
    if description is not None:
        task.description = description
    if status is not None:
        task.status = status

    db.commit()
    db.refresh(task)
    return task


def delete(db: Session, task: Task) -> None:
    db.delete(task)
    db.commit()