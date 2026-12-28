import json
import tempfile

import pytest
from xsdata.models.datatype import XmlDate, XmlPeriod

from dakoda.metadata import MetaData
from pathlib import Path


def test_meta(test_cas):
    meta = MetaData.from_cas(test_cas)
    assert meta.text.text_tokenCount == 185
    assert meta.corpus.administrative.corpus_admin_acronym == "MERLIN"

def test_serialization_deserialization_with_tmpfile(test_corpus):
    """Test that MetaData can be serialized to JSON and deserialized back correctly"""
    doc = test_corpus[0]
    meta = doc.meta

    with tempfile.NamedTemporaryFile(
        mode="w+", suffix=".json", delete=False
    ) as tmp_file:
        tmp_path = Path(tmp_file.name)

        try:
            tmp_file.write(meta.to_json_string())
            tmp_file.flush()  # Ensure data is written

            deserialized_meta = MetaData.from_json_file(tmp_path)

            assert meta == deserialized_meta

        finally:
            tmp_path.unlink(missing_ok=True)


def _meta_with_publication_date(value):
    return MetaData.from_json_string(
        json.dumps(
            {
                "corpus": {
                    "administrative": {"corpus_admin_dateOfPublication": value}
                }
            }
        )
    )


def _publication_date(meta):
    return meta.corpus.administrative.corpus_admin_dateOfPublication


@pytest.mark.parametrize(
    "value, expected",
    [
        ("2018-08-24", XmlDate(2018, 8, 24)),
        ("2018-08-24Z", XmlDate(2018, 8, 24, 0)),
        ("2018-08", XmlPeriod("2018-08")),
        ("2018", XmlPeriod("2018")),
    ],
)
def test_publication_date_roundtrip(value, expected):
    """Dates keep type and value when written to and read back from JSON."""
    meta = _meta_with_publication_date(value)
    reloaded = MetaData.from_json_string(meta.to_json_string())

    for m in (meta, reloaded):
        date = _publication_date(m)
        assert type(date) is type(expected)
        assert date == expected


@pytest.mark.parametrize("value", ["2018-08-24", "2018-08-24Z", "2018-08", "2018"])
def test_publication_date_is_written_as_iso_string(value):
    data = json.loads(_meta_with_publication_date(value).to_json_string())
    admin = data["corpus"]["administrative"]
    assert admin["corpus_admin_dateOfPublication"] == value


def test_publication_date_from_list():
    """JSON caches written up to version 0.2 contain dates as [year, month, day, offset]."""
    meta = _meta_with_publication_date([2018, 8, 24, None])
    assert _publication_date(meta) == XmlDate(2018, 8, 24)


def test_iter_flat_yields_date_as_single_value():
    meta = _meta_with_publication_date("2018-08-24")
    values = [v for k, v in meta.iter_flat() if k == "corpus_admin_dateOfPublication"]
    assert values == [XmlDate(2018, 8, 24)]
