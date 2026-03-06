import pytest

from src.data_loader import load_csv, get_texts_and_labels, DataValidationError


@pytest.fixture
def valid_csv(tmp_path):
    csv_path = tmp_path / "valid.csv"
    csv_path.write_text(
        'task_description,priority\n'
        '"Fix login bug",high\n'
        '"Update readme",low\n'
        '"Fix payment issue",high\n'
        '"Change button color",low\n',
        encoding="utf-8",
    )
    return str(csv_path)


@pytest.fixture
def csv_missing_columns(tmp_path):
    csv_path = tmp_path / "bad_columns.csv"
    csv_path.write_text(
        "description,label\n"
        '"Fix bug",high\n',
        encoding="utf-8",
    )
    return str(csv_path)


@pytest.fixture
def csv_invalid_priority(tmp_path):
    csv_path = tmp_path / "bad_priority.csv"
    csv_path.write_text(
        'task_description,priority\n'
        '"Fix bug",critical\n',
        encoding="utf-8",
    )
    return str(csv_path)


@pytest.fixture
def csv_with_empty_rows(tmp_path):
    csv_path = tmp_path / "empty_rows.csv"
    csv_path.write_text(
        'task_description,priority\n'
        '"Fix login bug",high\n'
        ',low\n'
        '"Update readme",\n'
        '"Fix payment issue",high\n',
        encoding="utf-8",
    )
    return str(csv_path)


class TestLoadCSV:
    def test_load_valid_csv(self, valid_csv):
        df = load_csv(valid_csv)
        assert len(df) == 4
        assert "task_description" in df.columns
        assert "priority" in df.columns

    def test_file_not_found(self):
        with pytest.raises(FileNotFoundError):
            load_csv("nonexistent.csv")

    def test_missing_columns(self, csv_missing_columns):
        with pytest.raises(DataValidationError, match="Missing required columns"):
            load_csv(csv_missing_columns)

    def test_invalid_priority(self, csv_invalid_priority):
        with pytest.raises(DataValidationError, match="Invalid priority values"):
            load_csv(csv_invalid_priority)

    def test_drops_empty_rows(self, csv_with_empty_rows):
        df = load_csv(csv_with_empty_rows)
        assert len(df) == 2  # Only rows with both fields filled

    def test_priority_normalized(self, valid_csv):
        df = load_csv(valid_csv)
        for p in df["priority"]:
            assert p in ("high", "low")


class TestGetTextsAndLabels:
    def test_returns_lists(self, valid_csv):
        df = load_csv(valid_csv)
        texts, labels = get_texts_and_labels(df)
        assert isinstance(texts, list)
        assert isinstance(labels, list)
        assert len(texts) == len(labels) == 4

    def test_content_matches(self, valid_csv):
        df = load_csv(valid_csv)
        texts, labels = get_texts_and_labels(df)
        assert "Fix login bug" in texts
        assert "high" in labels
        assert "low" in labels
