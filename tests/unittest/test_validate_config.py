import pytest

from tap_google_sheets.config import validate_config


@pytest.mark.parametrize("max_col_letter", ["A", "Z", "AC", "ZZZ", None, ""])
def test_validate_config_accepts(max_col_letter):
    validate_config({"max_col_letter": max_col_letter})


def test_validate_config_accepts_missing_key():
    validate_config({})


@pytest.mark.parametrize("max_col_letter", ["ac", "Ac", " A", "A ", "A1", "1", "A-C", "Ä"])
def test_validate_config_rejects(max_col_letter):
    with pytest.raises(ValueError, match="max_col_letter"):
        validate_config({"max_col_letter": max_col_letter})
