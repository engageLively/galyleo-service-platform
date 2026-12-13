'''
Tests for sdml_export: turning a table's schema and rows into a downloadable
SDML document.

The bug these guard against (galyleo-dashboard#235): tables with date columns
returned 500 from /services/galyleo/download_table because the rows held
datetime.date objects, which json.dumps cannot serialize.
'''
import datetime
from json import dumps, loads

from src.sdml_export import sdml_document

SCHEMA = [
  {'name': 'Date', 'type': 'date'},
  {'name': 'When', 'type': 'datetime'},
  {'name': 'At', 'type': 'timeofday'},
  {'name': 'City', 'type': 'string'},
  {'name': 'Temp', 'type': 'number'},
]

ROW = [
  datetime.date(2023, 7, 20),
  datetime.datetime(2023, 7, 20, 9, 30, 15),
  datetime.time(9, 30),
  'Naha',
  31.5,
]


def test_date_rows_serialize_as_iso_strings():
  # Reproduces #235: this dumps() call raised TypeError before the fix.
  document = loads(dumps(sdml_document(SCHEMA, [ROW])))
  assert document['rows'] == [['2023-07-20', '2023-07-20T09:30:15', '09:30:00', 'Naha', 31.5]]


def test_document_is_a_loadable_row_table():
  document = sdml_document(SCHEMA, [ROW])
  assert document['type'] == 'RowTable'
  assert document['schema'] == SCHEMA


def test_missing_values_stay_null():
  # A missing date must come out as null, not crash and not become a fake date.
  document = loads(dumps(sdml_document(SCHEMA, [[None, None, None, None, None]])))
  assert document['rows'] == [[None, None, None, None, None]]


def test_zero_and_several_rows():
  assert sdml_document(SCHEMA, [])['rows'] == []
  later = [datetime.date(2023, 7, 21), None, None, 'Uruma', 30]
  rows = sdml_document(SCHEMA, [ROW, later])['rows']
  assert [row[0] for row in rows] == ['2023-07-20', '2023-07-21']
  assert rows[1][3:] == ['Uruma', 30]


def test_input_rows_are_not_modified():
  rows = [list(ROW)]
  sdml_document(SCHEMA, rows)
  assert rows == [ROW]
