import warnings
from enum import Enum

import pytest
from xsdata.exceptions import ConverterError
from xsdata.formats.converter import EnumConverter, converter

from dakoda.metadata import MetaData
from dakoda.metadata.constants import LanguageCode, NaString, ProficiencyLevel
from dakoda.metadata.enum_converter import FastEnumConverter
from dakoda.uima import get_cas_meta_json_string


class Spaced(Enum):
    A = "foo bar"
    B = "foo  bar"  # only reachable via exact match
    C = "baz"


class Mixed(Enum):
    ONE = 1
    TWO = "two"


ENUMS = [LanguageCode, NaString, ProficiencyLevel, Spaced, Mixed]

VALUES = [
    "notAvailable",
    "  notAvailable  ",
    "deu",
    "B2",
    "foo bar",
    "foo  bar",
    " foo   bar ",
    "baz",
    "two",
    "",
    "   ",
    "unknown",
    ["notAvailable"],
    ["deu"],
    ["foo", "bar"],
    [],
    ("baz",),
    True,
    False,
    0,
    1,
    30,
    1.0,
    None,
]


def _convert(conv, value, data_type):
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            return conv.deserialize(value, data_type=data_type)
        except ConverterError:
            return ConverterError


@pytest.mark.parametrize("data_type", ENUMS, ids=lambda e: e.__name__)
@pytest.mark.parametrize("value", VALUES, ids=repr)
def test_fast_enum_converter_matches_xsdata(data_type, value):
    expected = _convert(EnumConverter(), value, data_type)
    actual = _convert(FastEnumConverter(), value, data_type)
    assert actual == expected


def test_fast_enum_converter_rejects_non_enum():
    with pytest.raises(ConverterError):
        FastEnumConverter().deserialize("x", data_type=str)


def test_metadata_parsing_unchanged(test_corpus):
    """Parsing the corpus metadata gives identical results with either converter."""
    json_strings = [get_cas_meta_json_string(doc.cas) for doc in test_corpus.docs]

    fast = [MetaData.from_json_string(j) for j in json_strings]

    converter.register_converter(Enum, EnumConverter())
    try:
        original = [MetaData.from_json_string(j) for j in json_strings]
    finally:
        converter.register_converter(Enum, FastEnumConverter())

    assert fast == original
