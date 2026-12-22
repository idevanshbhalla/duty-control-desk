import pytest

from dutydesk.rulings import clean, reject_reason


def make_row(**changes):
    row = {
        "ruling_number": "N123456",
        "ruling_date": "2020-05-01T00:00:00",
        "product_name": "rubber mallet",
        "product_description": "A mallet made of natural rubber.",
        "hs_code": "4016.99.3500",
        "in_metadata": "1",
        "source_url": "https://rulings.cbp.gov/ruling/N123456",
    }
    return row | changes


def test_good_row_is_kept():
    assert reject_reason(make_row()) is None


@pytest.mark.parametrize(
    "changes",
    [
        {"hs_code": "6108.31.010"},
        {"hs_code": "9903.88.03"},
        {"hs_code": "3004.90.9290"},
        {"in_metadata": "0"},
        {"product_description": "  "},
    ],
)
def test_bad_rows_are_rejected(changes):
    assert reject_reason(make_row(**changes)) is not None


def test_clean_removes_dots_from_the_code():
    products, _ = clean([make_row()])
    assert products[0][4] == "4016993500"


def test_product_with_two_different_codes_is_rejected():
    rows = [make_row(), make_row(hs_code="4202.99.9000")]
    products, rejected = clean(rows)
    assert products == []
    assert rejected["one product, several codes"] == 2


def test_extra_duty_code_does_not_remove_the_product():
    products, _ = clean([make_row(), make_row(hs_code="9903.88.03")])
    assert len(products) == 1
