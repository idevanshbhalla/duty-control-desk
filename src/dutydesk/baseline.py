from collections import defaultdict

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.neighbors import NearestNeighbors

from dutydesk.db import connect
from dutydesk.evaluate import load_cases, save, score

NEIGHBOURS = 10


def load_rulings() -> tuple[list[str], list[str]]:
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT product_name || '. ' || description, hs6
            FROM searchable_rulings
            ORDER BY id
            """
        ).fetchall()
    return [text for text, _ in rows], [hs6 for _, hs6 in rows]


def vote(codes: list[str], similarities: list[float]) -> list[str]:
    points = defaultdict(float)
    for code, similarity in zip(codes, similarities, strict=True):
        points[code] += similarity
    return sorted(points, key=points.get, reverse=True)


class Baseline:
    def __init__(self, texts: list[str], codes: list[str]) -> None:
        self.codes = codes
        self.vectorizer = TfidfVectorizer(
            stop_words="english", ngram_range=(1, 2), min_df=2, sublinear_tf=True
        )
        vectors = self.vectorizer.fit_transform(texts)
        self.index = NearestNeighbors(n_neighbors=NEIGHBOURS, metric="cosine")
        self.index.fit(vectors)

    def predict(self, texts: list[str]) -> list[list[str]]:
        vectors = self.vectorizer.transform(texts)
        distances, positions = self.index.kneighbors(vectors)

        predictions = []
        for row_distances, row_positions in zip(distances, positions, strict=True):
            codes = [self.codes[position] for position in row_positions]
            similarities = [1 - distance for distance in row_distances]
            predictions.append(vote(codes, similarities))
        return predictions


def main() -> None:
    model = Baseline(*load_rulings())
    texts, answers = load_cases("validation")
    result = score(model.predict(texts), answers)
    save("baseline", "validation", result)
    print(result)


if __name__ == "__main__":
    main()
