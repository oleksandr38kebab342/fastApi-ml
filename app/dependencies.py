from app.repositories.memory import InMemoryTaskRepository
from app.services.task_service import TaskService

_repository = InMemoryTaskRepository()


def get_task_service() -> TaskService:
    return TaskService(_repository)
