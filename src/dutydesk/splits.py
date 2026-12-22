from dutydesk.config import PROJECT_ROOT
from dutydesk.db import connect

SCHEMA_FILE = PROJECT_ROOT / "db" / "004_splits.sql"
CASES = 500

PERIODS = {
    "validation": ("2025-07-01", "2026-01-01"),
    "test": ("2026-01-01", "2027-01-01"),
}

PICK_CASES = """
    INSERT INTO eval_cases (ruling_number, split, product_name, description, hs6)
    SELECT ruling_number, %(split)s, product_name, description, hs6
    FROM (
        SELECT DISTINCT ON (ruling_number) *
        FROM current_rulings
        WHERE ruling_date >= %(start)s AND ruling_date < %(end)s
        ORDER BY ruling_number, md5(product_name || description)
    ) AS one_per_ruling
    ORDER BY md5(ruling_number)
    LIMIT %(cases)s
"""


def build() -> None:
    with connect() as conn:
        conn.execute(SCHEMA_FILE.read_text(encoding="utf-8"))
        conn.execute("TRUNCATE eval_cases")
        for split, (start, end) in PERIODS.items():
            values = {"split": split, "start": start, "end": end, "cases": CASES}
            picked = conn.execute(PICK_CASES, values).rowcount
            print(f"{split}: {picked} cases")

        row = conn.execute("SELECT count(*) FROM searchable_rulings").fetchone()
        print(f"searchable: {row[0]} products")


if __name__ == "__main__":
    build()
