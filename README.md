# Dakoda Core

A Python library for [DAKODA](https://dakoda.org/) corpus management.

DAKODA is an interdisciplinary project with the overarching goal of advancing the data competencies of early-career researchers in German as a Foreign/Second Language (DaF/DaZ) in the field of learner corpus research. The project develops language technology resources for acquisition-related research questions and tests them based on a broad data foundation.

## Installation

Requires Python 3.10 to 3.14.

```bash
pip install dakoda-core
```

## Usage

### Load a corpus

Public DAKODA corpora are downloaded by name on first use and cached in `.dakoda/corpora` in the current working directory:

```python
from dakoda import Dakoda

corpus = Dakoda("OSNA-L2")
print(len(corpus))  # 84
```

To see which corpora are available for download:

```python
from dakoda.corpus import DakodaPublicCorpusName

print([c.value for c in DakodaPublicCorpusName])
```

Pass `keep_archived=True` to keep the corpus zipped on disk. You can also load a corpus you already have, either a folder with XMI files or a zip archive:

```python
corpus = Dakoda("path/to/corpus")
corpus = Dakoda("path/to/corpus.zip")
```

Each corpus has its own licence, see `corpus_admin_licence` in the metadata.

### Work with documents

```python
doc = corpus[0]  # or by id: corpus["k002s01t01"]

print(doc.text)
print(doc.learner.pos_tags[:3])        # [POS(Da[ADV]), POS(kam[VVFIN]), POS(der[ART])]
print(doc.target_hypothesis.text)      # corrected version of the learner text
print([s.value for s in doc.learner.stages])  # acquisition stages, e.g. INV, SVO, SEP
```

The views `learner` and `target_hypothesis` both offer `text`, `tokens`, `lemmas`, `pos_tags`, `sentences` and `stages`.

### Read metadata

```python
admin = doc.meta.corpus.administrative
print(admin.corpus_admin_licence)            # CC BY-NC-SA 3.0
print(admin.corpus_admin_dateOfPublication)  # 2010-06-09

doc.meta.print_schema_tree()  # show all available fields
```

### Query a corpus

Index a corpus with a query to get the list of matching documents:

```python
from dakoda import annotation, count, field, value, view

# documents by learners with a given gender
docs = corpus[field("learner_socio_gender") & value("male")]

# learner texts that contain an inversion (INV)
docs = corpus[view("learner") & annotation("Stage") & value("INV")]

# learner texts with more than 100 tokens
docs = corpus[count(view("learner") & annotation("Token"), "gt", 100)]
```

`&`, `|` and `~` work on single index entries, not on whole documents. To combine conditions on different fields or annotations, run one query per condition and intersect the results by `doc.id`.

The first query on a corpus builds an index, which can take a while for large corpora.

## Development

### Setup

You need [Poetry](https://python-poetry.org/docs/#installing-with-the-official-installer) for dependency management.

```bash
git clone https://github.com/dakoda-project/dakoda-core.git
cd dakoda-core
poetry install
```

### Project structure

```
dakoda-core/
├── src/
│   └── dakoda/
│       ├── corpus.py              # corpora, documents, download, indexing
│       ├── query.py               # query predicates
│       ├── uima.py                # access to UIMA CAS views and annotations
│       ├── metadata/
│       │   ├── scheme.py          # metadata schema and MetaData class
│       │   ├── constants.py       # enums used by the schema
│       │   └── enum_converter.py  # fast enum parsing
│       └── res/                   # type system, logo, type mappings
├── tests/
└── data/                          # test data
```

### Running tests

```bash
poetry run pytest
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests: `poetry run pytest`
5. Submit a pull request

## Release (PyPI)

Short release checklist:

1. Update the version in `pyproject.toml`.
2. Run tests:

    ```bash
    poetry run pytest
    ```

3. Build distribution artifacts:

    ```bash
    poetry build
    ```

4. Publish:

    ```bash
    export POETRY_PYPI_TOKEN_PYPI="pypi-XXXXXXXXXXXXXXXXXXXX"
    poetry publish
    ```

Notes:

- Use API tokens for authentication (`__token__` username).
- Create a fresh build (`poetry build`) for every release.

## License

This project is licensed under the Apache License 2.0. See [LICENSE](https://github.com/dakoda-project/dakoda-core/blob/main/LICENSE).
