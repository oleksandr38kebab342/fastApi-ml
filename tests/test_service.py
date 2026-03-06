import pytest
from unittest.mock import MagicMock
from uuid import uuid4
from app.models.task import Task, TaskCreate, TaskUpdate
from app.services.task_service import TaskService


@pytest.fixture
def mock_repo():
    return MagicMock()


@pytest.fixture
def service(mock_repo):
    return TaskService(mock_repo)


class TestCreateTask:
    def test_delegates_to_repository(self, service, mock_repo):
        task_data = TaskCreate(title="Test")

        service.create_task(task_data)

        mock_repo.create.assert_called_once_with(task_data)

    def test_returns_created_task(self, service, mock_repo):
        task_data = TaskCreate(title="Test")
        expected = Task(title="Test")
        mock_repo.create.return_value = expected

        result = service.create_task(task_data)

        assert result == expected


class TestGetTask:
    def test_delegates_to_repository(self, service, mock_repo):
        task_id = uuid4()

        service.get_task(task_id)

        mock_repo.get_by_id.assert_called_once_with(task_id)

    def test_returns_none_when_not_found(self, service, mock_repo):
        mock_repo.get_by_id.return_value = None

        assert service.get_task(uuid4()) is None


class TestGetTasks:
    def test_passes_filters_to_repository(self, service, mock_repo):
        mock_repo.get_all.return_value = []

        service.get_tasks(completed=True, limit=10, offset=5)

        mock_repo.get_all.assert_called_once_with(True, 10, 5)


class TestUpdateTask:
    def test_delegates_to_repository(self, service, mock_repo):
        task_id = uuid4()
        update_data = TaskUpdate(title="Updated")

        service.update_task(task_id, update_data)

        mock_repo.update.assert_called_once_with(task_id, update_data)

    def test_returns_none_when_not_found(self, service, mock_repo):
        mock_repo.update.return_value = None

        assert service.update_task(uuid4(), TaskUpdate(title="X")) is None


class TestDeleteTask:
    def test_delegates_to_repository(self, service, mock_repo):
        task_id = uuid4()
        mock_repo.delete.return_value = True

        result = service.delete_task(task_id)

        mock_repo.delete.assert_called_once_with(task_id)
        assert result is True

    def test_returns_false_when_not_found(self, service, mock_repo):
        mock_repo.delete.return_value = False

        assert service.delete_task(uuid4()) is False
