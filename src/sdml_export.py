'''
Build SDML documents for download.

An SDML document is the JSON form of a Galyleo table: a "type", a "schema"
(a list of {name, type} columns) and "rows" (a list of lists, one value per
column). The service's download route uses this module to turn a stored
table into a file that can be loaded back into Galyleo or into sdtp.

Tables keep date, datetime and time-of-day values as Python objects, which
json.dumps cannot serialize. This module converts them to ISO 8601 strings,
the form SDML uses for those types.
'''
from sdtp.sdtp_utils import NON_JSONIFIABLE_TYPES  # type: ignore


def sdml_document(schema, rows):
  '''
  Make a JSON-serializable SDML RowTable document from a schema and rows.
  Parameters:
    schema: the table's columns, a list of {"name": ..., "type": ...} dicts
      in SDTP types ("string", "number", "boolean", "date", "datetime",
      "timeofday")
    rows: the table's rows, a list of lists in schema column order
  Returns:
    {"type": "RowTable", "schema": schema, "rows": converted_rows}, where
    every date, datetime and timeofday value is an ISO 8601 string and a
    missing value (None) stays None, so it is written as null.
  Side Effects:
    None: the rows passed in are not modified.
  '''
  column_types = [column['type'] for column in schema]
  converted_rows = [
    [_jsonifiable_value(value, column_type) for value, column_type in zip(row, column_types)]
    for row in rows
  ]
  return {'type': 'RowTable', 'schema': schema, 'rows': converted_rows}


def _jsonifiable_value(value, column_type):
  '''
  Return value in a form json.dumps accepts: an ISO 8601 string for a date,
  datetime or timeofday, and the value unchanged otherwise.

  We don't use sdtp_utils.jsonifiable_value because it calls isoformat()
  on None and crashes on a table with a missing date.
  '''
  if value is None or column_type not in NON_JSONIFIABLE_TYPES:
    return value
  return value.isoformat()
