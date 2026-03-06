import pytest

from src.preprocessing import clean_text, clean_texts


class TestCleanText:
    def test_basic_cleaning(self):
        result = clean_text("  Fix Login BUG!  ")
        assert result == "fix login bug"

    def test_removes_special_characters(self):
        result = clean_text("Fix bug #123 — urgent!!!")
        assert result == "fix bug 123 urgent"

    def test_collapses_whitespace(self):
        result = clean_text("Fix   the    bug")
        assert result == "fix the bug"

    def test_empty_string(self):
        assert clean_text("") == ""

    def test_non_string_input(self):
        assert clean_text(None) == ""
        assert clean_text(123) == ""

    def test_preserves_alphanumeric(self):
        result = clean_text("Update API v2 endpoint")
        assert result == "update api v2 endpoint"


class TestCleanTexts:
    def test_cleans_list(self):
        texts = ["Fix BUG!", "  Update README  ", "Deploy v2.0"]
        result = clean_texts(texts)
        assert result == ["fix bug", "update readme", "deploy v2 0"]

    def test_empty_list(self):
        assert clean_texts([]) == []
