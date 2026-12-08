import pytest

from tap_google_sheets import schema

cols = [
         {
             "columnIndex": 1,
             "columnLetter": "A",
             "columnName": "a",
             "columnType": "numberType.INTEGER",
             "columnSkipped": False
         },
         {
             "columnIndex": 2,
             "columnLetter": "B",
             "columnName": "b",
             "columnType": "numberType.INTEGER",
             "columnSkipped": False
         },
         {
             "columnIndex": 3,
             "columnLetter": "C",
             "columnName": "c",
             "columnType": "numberType",
             "columnSkipped": False
         }
     ]

cols_schema = {'a': {'type': ['null', 'integer']},
               'b': {'type': ['null', 'integer']},
               'c': {'type': ['null', 'number']}}

@pytest.mark.parametrize(
    "max_col_letter,expected_cols,expected_schema_cols",
    [
        pytest.param("A", cols[:1], {k: v for k, v in cols_schema.items() if k in ('a',)}, id='test_limit_max_col_A'),
        pytest.param("B", cols[:2], {k: v for k, v in cols_schema.items() if k in ('a', 'b',)}, id='test_limit_max_col_B'),
        pytest.param("C", cols, cols_schema, id='test_limit_max_col_C'),
        pytest.param("D", cols, cols_schema, id='test_limit_max_col_D'),
        pytest.param(None, cols, cols_schema, id='test_limit_max_col_None')
    ]
)
def test_limit_max_col(max_col_letter, expected_cols, expected_schema_cols):
    """
    Test when the config max col letter is set, the schema return the columns with the max col letter
    """
    sheet = {
        "properties":{
            "sheetId":1825500887,
            "title":"Sheet11"
        },
        "data":[
            {
                "rowData":[
                    {
                    "values":[
                        {
                            "formattedValue":"a",
                        },
                        {
                            "formattedValue":"b",
                        },
                        {
                            "formattedValue":"c",
                        }
                    ]
                    },
                    {
                    "values":[
                        {
                            "effectiveValue": {
                                "numberValue": 1
                            },
                            "effectiveFormat": {
                                "numberFormat": {
                                    "type": "NUMBER",
                                    "pattern": "0"
                                }
                            }
                        },
                        {
                            "effectiveValue": {
                                "numberValue": 2.0
                            },
                            "effectiveFormat": {
                                "numberFormat": {
                                    "type": "NUMBER",
                                    "pattern": "0"
                                }
                            }
                        },
                        {
                            "effectiveValue": {
                                "numberValue": 3.1
                            },
                            "effectiveFormat": {
                                "numberFormat": {
                                    "type": "NUMBER",
                                    "pattern": "0.0"
                                }
                            }
                        }
                    ]
                    }
                ]
            }
        ]
    }
    expected_schema = {
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "__sdc_spreadsheet_id": {
                "type": [
                    "null",
                    "string"
                ]
            },
            "__sdc_sheet_id": {
                "type": [
                    "null",
                    "integer"
                ]
            },
            "__sdc_row": {
                "type": [
                    "null",
                    "integer"
                ]
            },
            **expected_schema_cols
        }
    }
    sheet_json_schema, columns = schema.get_sheet_schema_columns(sheet, config={'max_col_letter': max_col_letter})
    assert expected_schema == sheet_json_schema
    assert expected_cols == columns



def wide_sheet(num_cols):
    headers = [{"formattedValue": schema.column_string(i)} for i in range(1, num_cols + 1)]
    values = [{"effectiveValue": {"stringValue": "x"}} for _ in range(num_cols)]
    return {
        "properties": {"sheetId": 1, "title": "Wide"},
        "data": [{"rowData": [{"values": headers}, {"values": values}]}],
    }


@pytest.mark.parametrize(
    "max_col_letter,expected_last_letter",
    [
        pytest.param("B", "B", id="single_letter"),
        pytest.param("Z", "Z", id="Z_cuts_two_letter_columns"),
        pytest.param("AA", "AA", id="AA"),
        pytest.param("AC", "AC", id="AC"),
        pytest.param("AZ", "AE", id="past_last_column"),
        pytest.param(None, "AE", id="None"),
    ]
)
def test_limit_max_col_two_letters(max_col_letter, expected_last_letter):
    """
    Test that a two-letter max col letter keeps every column up to and including it
    """
    _, columns = schema.get_sheet_schema_columns(wide_sheet(31), config={'max_col_letter': max_col_letter})
    assert [c["columnLetter"] for c in columns][-1] == expected_last_letter
    assert len(columns) == columns[-1]["columnIndex"]
