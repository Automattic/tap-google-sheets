import re
from typing import TypedDict

COLUMN_LETTERS = re.compile(r'[A-Z]+')


class Config(TypedDict):
    credentials_file: str
    spreadsheet_id: str
    start_date: str
    max_col_letter: str
    batch_rows: int


def validate_config(config: Config):
    max_col_letter = config.get('max_col_letter')
    if max_col_letter and not COLUMN_LETTERS.fullmatch(max_col_letter):
        raise ValueError(
            "max_col_letter must be uppercase column letters such as 'AC', got {!r}".format(max_col_letter))
