from sqlalchemy.orm import Session

from app.models.task import Task, TaskStatus
from app.models.user import User
from app.repositories import task_repository as TaskRepository
from app.schemas.task import TaskCreate, TaskListResponse, TaskUpdate


def _normalize_title(title: str) -> str:
    normalized_title = title.strip()
    if not normalized_title:
        raise ValueError("Task title is required")
    return normalized_title


def _normalize_description(description: str | None) -> str | None:
    if description is None:
        return None

    normalized_description = description.strip()
    return normalized_description or None


def get_user_tasks(
    db: Session,
    current_user: User,
    *,
    status: TaskStatus | None = None,
    sort_by: str = "created_at",
    sort_order: str = "desc",
    page: int = 1,
    page_size: int = 20,
) -> TaskListResponse:
    total = TaskRepository.count_by_user(db, user_id=current_user.id, status=status)
    items = TaskRepository.list_by_user(
        db,
        user_id=current_user.id,
        status=status,
        sort_by=sort_by,
        sort_order=sort_order,
        page=page,
        page_size=page_size,
    )
    total_pages = max((total + page_size - 1) // page_size, 1) if total > 0 else 0
    return TaskListResponse(
        items=items,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages,
    )


def get_task_for_user(db: Session, current_user: User, task_id: int) -> Task:
    task = TaskRepository.get_by_id_for_user(db, task_id=task_id, user_id=current_user.id)
    if task is None:
        raise LookupError("Task not found")
    return task


def create_task(db: Session, current_user: User, task_in: TaskCreate) -> Task:
    return TaskRepository.create(
        db,
        user_id=current_user.id,
        title=_normalize_title(task_in.title),
        description=_normalize_description(task_in.description),
        status=task_in.status,
    )


def update_task(db: Session, current_user: User, task_id: int, task_in: TaskUpdate) -> Task:
    task = get_task_for_user(db, current_user, task_id)

    title = None
    if task_in.title is not None:
        title = _normalize_title(task_in.title)

    description = None
    if task_in.description is not None:
        description = _normalize_description(task_in.description)

    return TaskRepository.update(
        db,
        task,
        title=title,
        description=description,
        status=task_in.status,
    )


def delete_task(db: Session, current_user: User, task_id: int) -> None:
    task = get_task_for_user(db, current_user, task_id)
    TaskRepository.delete(db, task)