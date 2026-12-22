import json

from dutydesk.config import PROJECT_ROOT
from dutydesk.db import connect

RESULTS_DIR = PROJECT_ROOT / "results"


def load_cases(split: str) -> tuple[list[str], list[str]]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT product_name || '. ' || description, hs6
            FROM eval_cases
            WHERE split = %s
            ORDER BY ruling_number
            """,
            (split,),
        ).fetchall()
    texts = [text for text, _ in rows]
    answers = [hs6 for _, hs6 in rows]
    return texts, answers


def score(predictions: list[list[str]], answers: list[str]) -> dict:
    if not answers or len(predictions) != len(answers):
        raise ValueError("Need one list of guesses for every answer")

    pairs = list(zip(predictions, answers, strict=True))
    first = sum(guesses[:1] == [answer] for guesses, answer in pairs)
    top_five = sum(answer in guesses[:5] for guesses, answer in pairs)
    return {
        "cases": len(answers),
        "top_1": round(first / len(answers), 3),
        "top_5": round(top_five / len(answers), 3),
    }


def save(name: str, split: str, result: dict) -> None:
    RESULTS_DIR.mkdir(exist_ok=True)
    file = RESULTS_DIR / f"{name}_{split}.json"
    file.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
