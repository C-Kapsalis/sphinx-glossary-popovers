from __future__ import annotations

from pathlib import Path
from io import StringIO

from sphinx.application import Sphinx


def _build(tmp_path: Path, *, override_static: bool = False) -> Path:
    source = tmp_path / "source"
    output = tmp_path / "output"
    doctrees = tmp_path / "doctrees"
    source.mkdir()
    if override_static:
        (source / "static").mkdir()
        (source / "static" / "glossary-popovers.css").write_text(
            "/* project override */", encoding="utf-8"
        )
    (source / "conf.py").write_text(
        'project = "test"\n'
        'extensions = ["sphinx_glossary_popovers"]\n'
        'glossary_popovers_doc = "glossary"\n'
        "root_doc = 'index'\n"
        + ("html_static_path = ['static']\n" if override_static else ""),
        encoding="utf-8",
    )
    (source / "index.rst").write_text(
        "Index\n=====\n\n"
        ".. toctree::\n\n"
        "   page-one\n"
        "   page-two\n",
        encoding="utf-8",
    )
    (source / "page-one.rst").write_text(
        "Page one\n========\n\n"
        "CKF and CKF. Lowercase ckf and plural CKFs do not match.\n\n"
        "``CKF`` is literal, and `CKF link <https://example.com>`_ is linked.\n",
        encoding="utf-8",
    )
    (source / "page-two.rst").write_text(
        "Page two\n========\n\nCKF appears again on this page.\n",
        encoding="utf-8",
    )
    (source / "glossary.rst").write_text(
        ":orphan:\n\nGlossary\n========\n\n"
        ".. glossary::\n\n"
        "   CKF\n"
        "      Charmed Kubeflow.\n",
        encoding="utf-8",
    )

    app = Sphinx(
        srcdir=str(source),
        confdir=str(source),
        outdir=str(output),
        doctreedir=str(doctrees),
        buildername="html",
        status=StringIO(),
        warning=StringIO(),
        freshenv=True,
    )
    app.build(force_all=True)
    return output


def test_matches_exact_glossary_term_once_per_page(tmp_path: Path) -> None:
    output = _build(tmp_path)
    page_one = (output / "page-one.html").read_text(encoding="utf-8")
    page_two = (output / "page-two.html").read_text(encoding="utf-8")

    assert page_one.count('class="sphinx-glossary-popover__trigger"') == 1
    assert page_two.count('class="sphinx-glossary-popover__trigger"') == 1
    assert "Lowercase ckf and plural CKFs do not match." in page_one
    assert "Charmed Kubeflow." in page_one
    assert (output / "_static" / "glossary-popovers.js").is_file()
    assert (output / "_static" / "glossary-popovers.css").is_file()


def test_does_not_add_popovers_to_glossary_page(tmp_path: Path) -> None:
    output = _build(tmp_path)
    glossary = (output / "glossary.html").read_text(encoding="utf-8")

    assert 'class="sphinx-glossary-popover__trigger"' not in glossary


def test_project_static_files_override_extension_files(tmp_path: Path) -> None:
    output = _build(tmp_path, override_static=True)
    assert (output / "_static" / "glossary-popovers.css").read_text(
        encoding="utf-8"
    ) == "/* project override */"
