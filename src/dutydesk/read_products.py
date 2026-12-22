import csv

from dutydesk.config import PROJECT_ROOT
from dutydesk.db import connect

NOTES_FILE = PROJECT_ROOT / "data" / "reading_notes.csv"

PICK_30 = """
    SELECT task_id, name, category, attributes, hs_code
    FROM benchmark_products
    ORDER BY md5(task_id::text)
    LIMIT 30
"""


def main() -> None:
    with connect() as conn:
        products = conn.execute(PICK_30).fetchall()

    done = set()
    if NOTES_FILE.exists():
        with NOTES_FILE.open(encoding="utf-8", newline="") as file:
            done = {int(row[0]) for row in csv.reader(file)}

    for number, product in enumerate(products, 1):
        task_id, name, category, attributes, hs_code = product
        if task_id in done:
            continue

        print(f"\n--- {number} of 30 ---\n{name}\n{category}")
        for key, value in attributes.items():
            print(f" {key} : {value}")

        guess = input("Your guess for the first two digits: ")
        print(f"Answer: {hs_code[:2]} | {hs_code[:4]} | {hs_code[:6]}")
        note = input("What made it easy or hard? ")

        with NOTES_FILE.open("a", encoding="utf-8", newline="") as file:
            csv.writer(file).writerow([task_id, guess, hs_code, note])


if __name__ == "__main__":
    main()
