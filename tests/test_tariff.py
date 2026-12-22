import pytest

from dutydesk.tariff import build_lines, parse_rate


def make_row(code, indent, description, rate=""):
    return {
        "htsno": code,
        "indent": indent,
        "description": description,
        "general": rate,
    }


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Free", 0.0),
        ("2.5%", 2.5),
        ("4.4¢/kg", None),
        ("$1.865/kg + 8.5%", None),
        ("", None),
    ],
)
def test_parse_rate(text, expected):
    assert parse_rate(text) == expected


def test_each_line_includes_its_parents():
    rows = [
        make_row("4016", "0", "Other articles of rubber:"),
        make_row("4016.10.00.00", "1", "Of cellular rubber", "Free"),
        make_row("", "1", "Other:"),
        make_row("4016.92.00.00", "2", "Erasers", "4.2%"),
    ]

    lines = build_lines(rows)

    assert lines[1][1] == "Other articles of rubber > Of cellular rubber"
    assert lines[2] == (
        "4016920000",
        "Other articles of rubber > Other > Erasers",
        "4.2%",
        4.2,
    )


def test_special_and_medicine_chapters_are_skipped():
    rows = [make_row("3004", "0", "Medicines"), make_row("9903.88.03", "0", "Extra")]
    assert build_lines(rows) == []
