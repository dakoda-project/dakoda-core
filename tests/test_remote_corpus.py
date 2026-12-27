from pathlib import Path
from zipfile import ZipFile
import io

import pytest

from dakoda.corpus import DakodaCorpus, DakodaPublicCorpusName


# =========================================================
# FIXTURES
# =========================================================

@pytest.fixture
def local_corpus_dir(tmp_path: Path) -> Path:
    corpus_dir = tmp_path / "TEST_CORPUS"
    corpus_dir.mkdir()

    (corpus_dir / "doc1.xmi").write_text("<xmi></xmi>")
    (corpus_dir / "doc2.xmi").write_text("<xmi></xmi>")

    return corpus_dir


@pytest.fixture
def fake_remote_zip() -> bytes:
    buffer = io.BytesIO()

    with ZipFile(buffer, "w") as zf:
        zf.writestr("doc1.xmi", "<xmi></xmi>")
        zf.writestr("doc2.xmi", "<xmi></xmi>")

    buffer.seek(0)
    return buffer.read()


# =========================================================
# LOCAL LOADING
# =========================================================

def test_local_corpus_loading(local_corpus_dir):

    corpus = DakodaCorpus(local_corpus_dir)

    assert corpus.remote is False
    assert corpus.name == "TEST_CORPUS"

    assert len(corpus) == 2
    assert corpus.size == 2

    assert corpus.document_paths is not None
    assert len(corpus.document_paths) == 2


def test_local_corpus_invalid_path():

    with pytest.raises(FileNotFoundError):
        DakodaCorpus(Path("does_not_exist"))


def test_local_corpus_loading_from_string_path(local_corpus_dir):

    corpus = DakodaCorpus(str(local_corpus_dir))

    assert corpus.remote is False
    assert corpus.name == "TEST_CORPUS"
    assert len(corpus) == 2


# =========================================================
# REMOTE LOADING (ENUM)
# =========================================================

def test_remote_corpus_loading_enum(monkeypatch, tmp_path, fake_remote_zip):

    class FakeResponse:
        status_code = 200
        content = fake_remote_zip

        def raise_for_status(self):
            return None

    monkeypatch.setattr(
        "dakoda.corpus.requests.get",
        lambda *a, **k: FakeResponse(),
    )

    monkeypatch.setattr(
        DakodaCorpus,
        "CACHE_DIR",
        tmp_path / ".dakoda" / "corpora",
    )

    corpus = DakodaCorpus(DakodaPublicCorpusName.BMAT_L2)

    assert corpus.remote is True
    assert corpus.name == "BMAT-L2"
    assert len(corpus) == 2

    cache_path = tmp_path / ".dakoda" / "corpora" / "BMAT-L2"

    assert cache_path.exists()
    assert (cache_path / "doc1.xmi").exists()


# =========================================================
# REMOTE LOADING (STRING)
# =========================================================

def test_remote_corpus_loading_string(monkeypatch, tmp_path, fake_remote_zip):

    class FakeResponse:
        status_code = 200
        content = fake_remote_zip

        def raise_for_status(self):
            return None

    monkeypatch.setattr(
        "dakoda.corpus.requests.get",
        lambda *a, **k: FakeResponse(),
    )

    monkeypatch.setattr(
        DakodaCorpus,
        "CACHE_DIR",
        tmp_path / ".dakoda" / "corpora",
    )

    corpus = DakodaCorpus("BMAT_L2")

    assert corpus.remote is True
    assert corpus.name == "BMAT-L2"
    assert len(corpus) == 2


# =========================================================
# CACHE USAGE (NO DOWNLOAD)
# =========================================================

def test_remote_uses_cache(monkeypatch, tmp_path):

    cache_dir = tmp_path / ".dakoda" / "corpora" / "BMAT-L2"
    cache_dir.mkdir(parents=True)

    (cache_dir / "doc1.xmi").write_text("<xmi></xmi>")
    (cache_dir / "doc2.xmi").write_text("<xmi></xmi>")

    called = False

    def fake_get(*args, **kwargs):
        nonlocal called
        called = True
        raise RuntimeError("Should not download")

    monkeypatch.setattr("dakoda.corpus.requests.get", fake_get)

    monkeypatch.setattr(
        DakodaCorpus,
        "CACHE_DIR",
        tmp_path / ".dakoda" / "corpora",
    )

    corpus = DakodaCorpus("BMAT_L2")

    assert len(corpus) == 2
    assert called is False


@pytest.fixture
def download_count(monkeypatch, tmp_path, fake_remote_zip):
    """Serve the fake zip into an empty cache and record each download."""
    downloads = []

    class FakeResponse:
        content = fake_remote_zip

        def raise_for_status(self):
            return None

    def fake_get(url, *args, **kwargs):
        downloads.append(url)
        return FakeResponse()

    monkeypatch.setattr("dakoda.corpus.requests.get", fake_get)
    monkeypatch.setattr(DakodaCorpus, "CACHE_DIR", tmp_path / ".dakoda" / "corpora")
    return lambda: len(downloads)


def test_cached_archive_is_extracted_without_keep_archived(download_count):
    """Loading with keep_archived=True must not break later loads without it."""
    archived = DakodaCorpus("BMAT_L2", keep_archived=True)
    assert archived.is_archive is True

    # the second load reads the files extracted by the first one
    for _ in range(2):
        corpus = DakodaCorpus("BMAT_L2")
        assert corpus.is_archive is False
        assert corpus.name == "BMAT-L2"
        assert [doc.id for doc in corpus] == ["doc1", "doc2"]

    assert download_count() == 1

    # the archive is still there for keep_archived=True
    assert DakodaCorpus("BMAT_L2", keep_archived=True).is_archive is True
    assert download_count() == 1


def test_empty_cache_folder_triggers_download(download_count):
    (DakodaCorpus.CACHE_DIR / "BMAT-L2").mkdir(parents=True)

    assert len(DakodaCorpus("BMAT_L2")) == 2
    assert download_count() == 1


def test_remote_pathlike_string_error_has_hint(monkeypatch, tmp_path):

    called = False

    def fake_get(*args, **kwargs):
        nonlocal called
        called = True
        raise RuntimeError("Should not download")

    monkeypatch.setattr("dakoda.corpus.requests.get", fake_get)

    monkeypatch.setattr(
        DakodaCorpus,
        "CACHE_DIR",
        tmp_path / ".dakoda" / "corpora",
    )

    with pytest.raises(ValueError, match="local path"):
        DakodaCorpus("missing/folder")

    assert called is False


# =========================================================
# URL BUILDER
# =========================================================

def test_build_remote_url():

    url = DakodaCorpus._build_remote_url("BMAT-L2")

    assert "BMAT-L2_xmi.zip" in url
    assert "dakoda.org" in url


# =========================================================
# COLLECTION BEHAVIOUR
# =========================================================

def test_len(local_corpus_dir):

    corpus = DakodaCorpus(local_corpus_dir)

    assert len(corpus) == 2
    assert corpus.size == 2


def test_iteration(local_corpus_dir):

    corpus = DakodaCorpus(local_corpus_dir)

    docs = list(corpus)

    assert len(docs) == 2


def test_getitem_index(local_corpus_dir):

    corpus = DakodaCorpus(local_corpus_dir)

    doc = corpus[0]

    assert doc.id == "doc1"


def test_getitem_path(local_corpus_dir):

    corpus = DakodaCorpus(local_corpus_dir)

    doc = corpus["doc1"]

    assert doc.id == "doc1"


def test_getitem_slice(local_corpus_dir):

    corpus = DakodaCorpus(local_corpus_dir)

    docs = corpus[:1]

    assert isinstance(docs, list)
    assert len(docs) == 1


def test_getitem_iterable(local_corpus_dir):

    corpus = DakodaCorpus(local_corpus_dir)

    docs = corpus[[0, 1]]

    assert isinstance(docs, list)
    assert len(docs) == 2


# =========================================================
# EQUALITY
# =========================================================

def test_corpus_equality(local_corpus_dir):

    c1 = DakodaCorpus(local_corpus_dir)
    c2 = DakodaCorpus(local_corpus_dir)

    assert c1 == c2


# =========================================================
# REPR / STR
# =========================================================

def test_repr(local_corpus_dir):

    corpus = DakodaCorpus(local_corpus_dir)

    r = repr(corpus)

    assert "DakodaCorpus" in r
    assert corpus.name in r


def test_str(local_corpus_dir):

    corpus = DakodaCorpus(local_corpus_dir)

    s = str(corpus)

    assert corpus.name in s


# =========================================================
# RANDOM DOC
# =========================================================

def test_random_doc(local_corpus_dir):

    corpus = DakodaCorpus(local_corpus_dir)

    doc = corpus.random_doc()

    assert doc is not None
    assert doc.id in {"doc1", "doc2"}


# =========================================================
# INVALID INPUT
# =========================================================

def test_invalid_constructor_type():

    with pytest.raises(TypeError):
        DakodaCorpus(12345)