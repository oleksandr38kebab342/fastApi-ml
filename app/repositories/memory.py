from datetime import datetime, timezone
from typing import Dict, List, Optional
from uuid import UUID
from app.models.task import Task, TaskCreate, TaskUpdate
from app.repositories.base import TaskRepositoryInterface


class InMemoryTaskRepository(TaskRepositoryInterface):
    def __init__(self):
        self._storage: Dict[UUID, Task] = {}

    def create(self, task_data: TaskCreate) -> Task:
        task = Task(**task_data.model_dump())
        self._storage[task.id] = task
        return task

    def get_by_id(self, task_id: UUID) -> Optional[Task]:
        return self._storage.get(task_id)

    def get_all(self, completed: Optional[bool] = None, limit: int = 100, offset: int = 0) -> List[Task]:
        tasks = sorted(self._storage.values(), key=lambda t: t.created_at)
        if completed is not None:
            tasks = [t for t in tasks if t.completed == completed]
        return tasks[offset:offset + limit]

    def update(self, task_id: UUID, task_data: TaskUpdate) -> Optional[Task]:
        task = self._storage.get(task_id)
        if not task:
            return None
        update_data = task_data.model_dump(exclude_unset=True)
        updated_task = task.model_copy(update={"updated_at": datetime.now(timezone.utc), **update_data})
        self._storage[task_id] = updated_task
        return updated_task

    def delete(self, task_id: UUID) -> bool:
        if task_id in self._storage:
            del self._storage[task_id]
            return True
        return False
