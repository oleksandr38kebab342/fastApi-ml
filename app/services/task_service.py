from typing import List, Optional
from uuid import UUID
from app.models.task import Task, TaskCreate, TaskUpdate
from app.repositories.base import TaskRepositoryInterface


class TaskService:
    def __init__(self, repository: TaskRepositoryInterface):
        self._repository = repository

    def create_task(self, task_data: TaskCreate) -> Task:
        return self._repository.create(task_data)

    def get_task(self, task_id: UUID) -> Optional[Task]:
        return self._repository.get_by_id(task_id)

    def get_tasks(self, completed: Optional[bool] = None, limit: int = 100, offset: int = 0) -> List[Task]:
        return self._repository.get_all(completed, limit, offset)

    def update_task(self, task_id: UUID, task_data: TaskUpdate) -> Optional[Task]:
        return self._repository.update(task_id, task_data)

    def delete_task(self, task_id: UUID) -> bool:
        return self._repository.delete(task_id)
