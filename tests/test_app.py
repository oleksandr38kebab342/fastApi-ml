import csv
import os
from unittest.mock import patch, MagicMock
from fastapi.testclient import TestClient
from app.main import app
from app.tasks import fetch_and_save_users

client = TestClient(app)

MOCK_USERS = [
    {"id": 1, "name": "John Doe", "email": "john@example.com"},
    {"id": 2, "name": "Jane Smith", "email": "jane@example.com"},
]


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "endpoints" in response.json()


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


def test_download_csv_not_found():
    with patch("app.main.os.path.exists", return_value=False):
        response = client.get("/download-csv")
        assert response.status_code == 404


@patch("app.tasks.requests.get")
def test_fetch_and_save_users(mock_get, tmp_path):
    mock_response = MagicMock()
    mock_response.json.return_value = MOCK_USERS
    mock_response.raise_for_status = MagicMock()
    mock_get.return_value = mock_response

    csv_path = tmp_path / "users.csv"

    with patch("app.tasks.OUTPUT_DIR", str(tmp_path)), \
         patch("app.tasks.CSV_FILENAME", "users.csv"):
        result = fetch_and_save_users.apply().get()

    assert result["status"] == "success"
    assert result["users_count"] == 2

    with open(csv_path, encoding="utf-8") as f:
        reader = csv.reader(f)
        rows = list(reader)
    assert rows[0] == ["id", "name", "email"]
    assert rows[1] == ["1", "John Doe", "john@example.com"]


@patch("app.tasks.requests.get")
def test_fetch_and_save_users_api_error(mock_get):
    from requests.exceptions import ConnectionError
    mock_get.side_effect = ConnectionError("Connection failed")

    result = fetch_and_save_users.apply()
    assert result.failed()
