"""Smart typography: straight quotes, dashes and dots to their typographic forms.

A pure function on plain text, with no dependencies, in the manner of
SmartyPants:

* ``---`` becomes an em dash (—), and ``--`` an en dash (–).
* ``...`` becomes an ellipsis (…).
* ``"`` and ``'`` become curly quotes. A quote opens after the start of the
  text, white space, an opening bracket, a dash or an opening quote; it closes
  everywhere else. So ``XG's`` gets an apostrophe (’). A ``'`` before a digit
  after white space is an apostrophe too, as in ``the '90s``.

The function sees only the text it is given, so a caller that renders text in
pieces passes ``before``: the last character of the previous piece. A quote at
the start of an emphasis, after a code span or after a link then turns the
right way.

``cress.render`` calls it on the text tokens of a post's Markdown when the
``features.smart_typography`` flag is on; code spans, code blocks, raw HTML
and URLs are other token kinds, so they keep their characters. The
``smart_typography`` template filter (``cress.render.build_engine``) calls it
on titles and summaries.
"""

import re

_EM_DASH_RE = re.compile(r"---")
_EN_DASH_RE = re.compile(r"--")
_ELLIPSIS_RE = re.compile(r"\.\.\.")

# A quote after one of these characters, or after white space or nothing, opens.
_OPENERS = frozenset("([{‘“—–")


def smarten(text: str, before: str = "") -> str:
    """Return ``text`` with typographic quotes, dashes and ellipses.

    ``before`` is the character that comes before ``text`` on the page, or
    ``""`` at the start of a block. It decides the direction of a quote at the
    start of ``text``.
    """
    text = _EM_DASH_RE.sub("—", text)
    text = _EN_DASH_RE.sub("–", text)
    text = _ELLIPSIS_RE.sub("…", text)
    if '"' not in text and "'" not in text:
        return text
    out: list[str] = []
    prev = before
    for index, char in enumerate(text):
        if char == '"' or char == "'":
            opens = prev == "" or prev.isspace() or prev in _OPENERS
            if char == "'":
                after = text[index + 1 : index + 2]
                char = "‘" if opens and not after.isdigit() else "’"
            else:
                char = "“" if opens else "”"
        out.append(char)
        prev = char
    return "".join(out)
