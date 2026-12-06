"""Tests for cress.typography — straight quotes, dashes and dots to their typographic forms."""

import pytest

from cress.typography import smarten


@pytest.mark.parametrize(
    ("source", "expected"),
    [
        ('"Hello," she said.', "“Hello,” she said."),
        ("XG's engine", "XG’s engine"),
        ("don't", "don’t"),
        ("'single'", "‘single’"),
        ("the '90s", "the ’90s"),
        ('("quoted")', "(“quoted”)"),
        ("\"'nested'\"", "“‘nested’”"),
        ('word—"quote"', "word—“quote”"),
        ("a---b", "a—b"),
        ("10--20", "10–20"),
        ("Wait...", "Wait…"),
        ("plain text", "plain text"),
        ("", ""),
    ],
)
def test_smarten(source: str, expected: str) -> None:
    assert smarten(source) == expected


def test_quote_after_a_letter_in_the_previous_token_closes() -> None:
    assert smarten('"', before="d") == "”"


def test_quote_after_a_space_in_the_previous_token_opens() -> None:
    assert smarten('"', before=" ") == "“"


def test_apostrophe_after_a_letter_in_the_previous_token_closes() -> None:
    assert smarten("'s", before="G") == "’s"
