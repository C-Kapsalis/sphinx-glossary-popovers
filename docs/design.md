# Design and upstream plan

## Goal

Keep glossary definitions in a standalone Sphinx glossary page while showing
short explanations in place. A reader should not have to navigate away from a
guide to understand an acronym.

## Prototype behavior

The extension reads definition-list entries from a configured Sphinx glossary
document and scans resolved document trees. It wraps the first exact, case-sensitive, whole-word match for
each glossary entry in each document with a non-navigating control. It does not
infer capitalization variants or plural forms.
The glossary document itself is never annotated.

Matching intentionally skips headings, link contents, inline literals, code
blocks, and raw nodes. This avoids changing navigation labels, code examples,
or existing links. Other output builders keep plain text.

On desktop, the HTML control appears on pointer hover and disappears when the
pointer leaves. On touch devices, tapping toggles it open or closed. Keyboard
users can activate the focused button; Escape and clicking elsewhere dismiss
the definition. The definition is exposed with `aria-describedby` and rendered
as escaped text.

## Why an extension

Sphinx's built-in `:term:` role creates an explicit cross-reference wherever it
is used; the glossary directive has no first-occurrence option. The extension
uses the standard glossary as its data source and leaves the source prose free
of per-occurrence roles.

## Upstream plan

1. Validate the prototype with supported Sphinx versions and representative
   themes; check HTML, dirhtml, and non-HTML builders.
2. Review the matching rules with documentation authors, especially case,
   plurals, headings, links, code, and terms that are also common words.
3. Run keyboard, screen-reader, zoom, touch, and reduced-motion checks. Confirm
   popovers never obscure essential controls and remain usable on narrow screens.
4. Publish as a standalone extension first. Collect feedback from Canonical
   documentation teams before proposing any Sphinx-core API.
5. If the project proves useful, consider submitting it to the `sphinx-contrib`
   organization and relevant extension directories. This improves stewardship
   and discovery but does not remove the package-install step.
6. If upstream interest exists, open a Sphinx discussion with the use case,
   prototype, test results, accessibility notes, and the argument for keeping
   this behavior in an extension rather than core.

## Decisions to revisit

- Whether glossary matching should remain case-sensitive.
- Whether plural forms should be explicit glossary aliases rather than inferred.
- Whether matching should include section titles or only body text.
- Whether definitions should support inline markup or stay plain text in popovers.
- Whether authors need opt-out and per-term ignore configuration.
