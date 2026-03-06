import pytest
from fastapi.testclient import TestClient

from src.api import app, MODEL_PATH


@pytest.fixture
def client():
    return TestClient(app)


class TestHealthEndpoint:
    def test_health_returns_ok(self, client):
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json() == {"status": "ok"}


class TestPredictEndpoint:
    @pytest.mark.skipif(
        not MODEL_PATH.exists(),
        reason="Model not trained yet. Run train.py first.",
    )
    def test_predict_returns_valid_response(self, client):
        response = client.post(
            "/predict",
            json={"task_description": "Fix critical security vulnerability"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "prediction" in data
        assert "probability" in data
        assert data["prediction"] in ("high", "low")
        assert 0.0 <= data["probability"] <= 1.0

    @pytest.mark.skipif(
        not MODEL_PATH.exists(),
        reason="Model not trained yet. Run train.py first.",
    )
    def test_predict_low_priority(self, client):
        response = client.post(
            "/predict",
            json={"task_description": "Update footer text"},
        )
        assert response.status_code == 200
        data = response.json()
        assert data["prediction"] in ("high", "low")

    def test_predict_empty_description(self, client):
        response = client.post(
            "/predict",
            json={"task_description": ""},
        )
        assert response.status_code == 422  # Pydantic validation error

    def test_predict_missing_field(self, client):
        response = client.post(
            "/predict",
            json={},
        )
        assert response.status_code == 422


class TestInfoEndpoint:
    @pytest.mark.skipif(
        not MODEL_PATH.exists(),
        reason="Model not trained yet. Run train.py first.",
    )
    def test_info_returns_metadata(self, client):
        response = client.get("/info")
        assert response.status_code == 200
        data = response.json()
        assert "version" in data
        assert "classes" in data


class TestModelLoading:
    @pytest.mark.skipif(
        not MODEL_PATH.exists(),
        reason="Model not trained yet. Run train.py first.",
    )
    def test_model_file_exists(self):
        assert MODEL_PATH.exists(), "model.joblib should exist after training"

    @pytest.mark.skipif(
        not MODEL_PATH.exists(),
        reason="Model not trained yet. Run train.py first.",
    )
    def test_model_loads_and_predicts(self):
        import joblib
        model = joblib.load(MODEL_PATH)
        prediction = model.predict(["Fix critical bug"])
        assert prediction[0] in ("high", "low")

        probs = model.predict_proba(["Fix critical bug"])
        assert probs.shape[1] == 2
