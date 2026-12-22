import pytest

from dutydesk.baseline import vote
from dutydesk.evaluate import score


def test_vote_adds_up_similarity_for_each_code():
    codes = ["950300", "392690", "392690"]
    similarities = [0.5, 0.3, 0.4]
    assert vote(codes, similarities) == ["392690", "950300"]


def test_score_counts_first_and_top_five():
    predictions = [["111111", "222222"], ["333333", "444444"], ["555555"]]
    answers = ["111111", "444444", "999999"]
    assert score(predictions, answers) == {"cases": 3, "top_1": 0.333, "top_5": 0.667}


def test_score_refuses_missing_predictions():
    with pytest.raises(ValueError):
        score([["111111"]], ["111111", "222222"])
