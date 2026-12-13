from fastapi import FastAPI

from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.tasks import router as tasks_router
from app.api.v1.endpoints.users import router as users_router
from app.db.base import Base
from app.db.session import engine

# Import model để SQLAlchemy biết bảng nào cần tạo
from app.models.task import Task
from app.models.user import User


import os

from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title="Task Manager API")

# Allowed frontend origins come from CORS_ORIGINS (comma-separated).
# Falls back to the local Vite dev server so the app works out of the box.
DEFAULT_CORS_ORIGINS = "http://localhost:5173,http://127.0.0.1:5173"
cors_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", DEFAULT_CORS_ORIGINS).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

Base.metadata.create_all(bind=engine)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(tasks_router)


@app.get("/")
def root() -> dict[str, str]:
    return {"message": "Task Manager API is running"}


if __name__ == "__main__":
    import uvicorn

    uvicorn.run("app.main:app", host="127.0.0.1", port=8000, reload=True)