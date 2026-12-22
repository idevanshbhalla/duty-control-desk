import json

import pytest

from dutydesk.hscodecomp import clean_code, parse_product


def test_clean_code_restores_a_lost_leading_zero():
    assert clean_code(901210000) == "0901210000"


def test_clean_code_rejects_bad_values():
    with pytest.raises(ValueError):
        clean_code("71.17.19")


def test_parse_product_joins_categories_without_repeats():
    line = json.dumps(
        {
            "task_id": 1,
            "product_name": "Dragon Pendant",
            "product_attributes": '{"Material": "Metal"}',
            "cate_lv1_desc": "Jewelry",
            "cate_lv2_desc": "Fashion Jewelry",
            "cate_lv3_desc": "Pendants",
            "cate_lv4_desc": "Pendants",
            "cate_lv5_desc": "Pendants",
            "hs_code": 7117199000,
        }
    )

    _, _, category, attributes, hs_code = parse_product(line)

    assert category == "Jewelry > Fashion Jewelry > Pendants"
    assert attributes.obj == {"Material": "Metal"}
    assert hs_code == "7117199000"
