from __future__ import annotations

from html import escape
from pathlib import Path
import re

from docutils import nodes
from sphinx import addnodes
from sphinx.application import Sphinx
from sphinx.config import Config
from sphinx.util import logging

__version__ = "0.1.0"

_LOGGER = logging.getLogger(__name__)
_SKIP_ANCESTORS = (
    addnodes.pending_xref,
    nodes.doctest_block,
    nodes.literal,
    nodes.literal_block,
    nodes.raw,
    nodes.reference,
    nodes.title,
)


def setup(app: Sphinx) -> dict[str, object]:
    app.add_config_value("glossary_popovers_doc", "reference/glossary", "env")
    app.connect("config-inited", _add_static_path)
    app.add_css_file("glossary-popovers.css")
    app.add_js_file("glossary-popovers.js")
    app.connect("doctree-resolved", _add_popovers)
    return {
        "version": __version__,
        "parallel_read_safe": True,
        "parallel_write_safe": True,
    }


def _add_static_path(app: Sphinx, config: Config) -> None:
    static_dir = Path(__file__).resolve().parent / "static"
    config.html_static_path.insert(0, str(static_dir))


def _read_glossary(app: Sphinx) -> dict[str, str]:
    docname = app.config.glossary_popovers_doc
    if docname not in app.env.found_docs:
        _LOGGER.warning(
            "Glossary document %r was not found; glossary popovers are disabled",
            docname,
            type="glossary-popovers",
            subtype="missing-document",
        )
        return {}

    glossary_tree = app.env.get_doctree(docname)
    entries: dict[str, str] = {}
    for item in glossary_tree.findall(nodes.definition_list_item):
        terms = [child for child in item.children if isinstance(child, nodes.term)]
        definitions = [
            child for child in item.children if isinstance(child, nodes.definition)
        ]
        if not terms or not definitions:
            continue

        definition = " ".join(definitions[0].astext().split())
        if not definition:
            continue
        for term_node in terms:
            term = " ".join(term_node.astext().split())
            if term:
                entries.setdefault(term, definition)
    return entries


def _has_skipped_ancestor(node: nodes.Node) -> bool:
    parent = node.parent
    while parent is not None:
        if isinstance(parent, _SKIP_ANCESTORS):
            return True
        parent = parent.parent
    return False


def _make_pattern(terms: list[str]) -> re.Pattern[str]:
    alternatives = sorted(terms, key=len, reverse=True)
    return re.compile(
        r"(?<!\w)(?P<term>" + "|".join(re.escape(term) for term in alternatives) + r")(?!\w)"
    )


def _popover_html(
    *, docname: str, sequence: int, term: str, display: str, definition: str
) -> str:
    doc_id = re.sub(r"[^a-zA-Z0-9_-]+", "-", docname).strip("-")
    tooltip_id = f"sphinx-glossary-{doc_id}-{sequence}"
    return (
        '<span class="sphinx-glossary-popover">'
        '<button class="sphinx-glossary-popover__trigger" type="button" '
        f'aria-describedby="{tooltip_id}" aria-expanded="false">'
        f"{escape(display)}"
        "</button>"
        f'<span class="sphinx-glossary-popover__tooltip" id="{tooltip_id}" '
        f'role="tooltip" data-term="{escape(term, quote=True)}">'
        f"{escape(definition)}"
        "</span>"
        "</span>"
    )


def _add_popovers(app: Sphinx, doctree: nodes.document, docname: str) -> None:
    if app.builder.format != "html" or docname == app.config.glossary_popovers_doc:
        return

    glossary = _read_glossary(app)
    if not glossary:
        return

    pattern = _make_pattern(list(glossary))
    seen: set[str] = set()
    sequence = 0

    for text_node in list(doctree.findall(nodes.Text)):
        if _has_skipped_ancestor(text_node):
            continue

        text = str(text_node)
        replacements: list[nodes.Node] = []
        cursor = 0
        matched = False

        for match in pattern.finditer(text):
            term = match.group("term")
            if term in seen:
                continue

            if match.start() > cursor:
                replacements.append(nodes.Text(text[cursor : match.start()]))
            sequence += 1
            display = match.group()
            markup = _popover_html(
                docname=docname,
                sequence=sequence,
                term=term,
                display=display,
                definition=glossary[term],
            )
            replacements.append(nodes.raw("", markup, format="html"))
            seen.add(term)
            cursor = match.end()
            matched = True

        if matched:
            if cursor < len(text):
                replacements.append(nodes.Text(text[cursor:]))
            parent = text_node.parent
            if parent is not None:
                parent.replace(text_node, replacements)
