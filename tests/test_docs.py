"""Run the ``>>>`` examples embedded in the documentation pages.

Every Markdown page under ``src/docs`` that contains a ``>>>`` prompt is run
with :func:`doctest.testfile`, from the repository root, so that paths such as
``src/data/examples/valid`` resolve as they do for a reader of a checkout.
"""

import doctest
import os
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
DOCS = ROOT / "src" / "docs"
PAGES = sorted(p for p in DOCS.rglob("*.md") if ">>> " in p.read_text())


def test_pages_found():
    assert PAGES, "expected documentation pages with doctest examples"


@pytest.mark.parametrize("page", PAGES, ids=lambda p: str(p.relative_to(DOCS)))
def test_doc_examples(page: Path, monkeypatch):
    monkeypatch.chdir(ROOT)
    result = doctest.testfile(
        os.fspath(page),
        module_relative=False,
        optionflags=doctest.ELLIPSIS | doctest.NORMALIZE_WHITESPACE,
    )
    assert result.failed == 0, f"{result.failed} doctest failures in {page.relative_to(ROOT)}"
