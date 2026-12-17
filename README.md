# Sphinx Glossary Popovers

Sphinx Glossary Popovers reads definitions from a standard Sphinx glossary and
shows each definition beside the term's first exact mention on a page. Readers
stay in the current page, and authors do not need to add `:term:` roles to
content.

The glossary can remain hidden from navigation and search while serving as the
extension's source.

## Install

Once the package is available on PyPI, install it with:

```bash
python -m pip install sphinx-glossary-popovers
```

Python 3.12 or newer and Sphinx 7.4.7 or newer are required. Projects using
the Sphinx Stack's Python 3.11 Read the Docs configuration must upgrade their
build environment.

## Configure

Enable the extension in `conf.py`:

```python
extensions = [
    # Other extensions
    "sphinx_glossary_popovers",
]

glossary_popovers_doc = "reference/glossary"
```

The configured value is the Sphinx document name without the `.rst` suffix.
The default is `reference/glossary`.

Keep the glossary out of search by adding the Sphinx `:no-search:` metadata at
the top of the glossary page:

```rst
:no-search:

Glossary
========

.. glossary::
   :sorted:

   CKF
      Charmed Kubeflow. Canonical's distribution of Kubeflow deployed with Juju charms.
```

To keep it out of visible navigation while still including it in the Sphinx
build, add it to a hidden toctree in the reference index:

```rst
.. toctree::
   :hidden:

   Glossary <glossary>
```

## Behavior

- Terms are matched exactly as written in the glossary, including
  capitalization, at word boundaries. No case variants or plural forms are
  inferred.
- Only the first matching occurrence of each term on each page is interactive.
- Matching skips headings, existing links, inline literals, and code blocks.
- On desktop, hovering over a term shows its definition; moving away hides it.
- On touch devices, tapping toggles the definition; tapping again, tapping
  elsewhere, or pressing Escape closes it. Keyboard users can activate the
  focused button and use Escape to close it.
- Non-HTML builders retain the original text without popover markup.

## Next steps for Charmed Kubeflow docs

After the package is published on PyPI:

1. Add `sphinx-glossary-popovers` to `docs/requirements.txt`.
2. Add `"sphinx_glossary_popovers"` to `extensions` in `docs/conf.py` and set
   `glossary_popovers_doc = "reference/glossary"`.
3. Keep `docs/reference/glossary.rst` as the glossary source. Add `:no-search:`
   to its metadata and include it in a separate `:hidden:` toctree in
   `docs/reference/index.rst`.
4. Keep the glossary excluded from `sitemap_excludes` in `docs/conf.py`.
5. Remove any remaining `:term:` roles from content pages. The extension adds
   popovers automatically at first exact mention; no per-use markup is needed.
6. Build the documentation and check the popovers on desktop and touch
   devices.

The current Charmed Kubeflow docs already have no `:term:` roles, and the
glossary is excluded from search and the sitemap.

After publishing on PyPI, consider proposing the extension to
[sphinx-extensions](https://github.com/humitos/sphinx-extensions). It is a
curated list whose entries include a live example and minimal configuration;
inclusion is at its maintainers' discretion. A listing improves discovery
but does not bundle the package with Sphinx.

## Development

```bash
python -m pip install -e ".[test]"
pytest
```

See [the design and upstream plan](https://github.com/C-Kapsalis/sphinx-glossary-popovers/blob/main/docs/design.md)
for implementation choices, limitations, and a proposal path for Sphinx.

## Publishing

The GitHub Actions release workflow builds and checks the source distribution
and wheel, tests the installed wheel, and publishes through PyPI Trusted
Publishing when a GitHub release is published. Before the first release:

1. Verify that `sphinx-glossary-popovers` is available on PyPI and create a
   [pending Trusted Publisher](https://docs.pypi.org/trusted-publishers/creating-a-project-through-oidc/)
   with owner `C-Kapsalis`, repository `sphinx-glossary-popovers`, workflow
   `publish.yml`, and environment `pypi`. A pending publisher does not reserve
   the name.
2. Configure the `pypi` GitHub environment and any desired approval rules.
3. Update the version in `pyproject.toml` and `src/sphinx_glossary_popovers/__init__.py`.
   Create a GitHub release with a matching tag, such as `v0.1.0`. Publishing
   the release triggers the workflow and uploads the distributions to PyPI.

Review the built distributions and test the installed package before releasing.
PyPI does not allow reusing a version's uploaded filenames.
