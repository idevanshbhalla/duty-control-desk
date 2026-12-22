import csv
import hashlib
import re
import urllib.request
from collections import Counter, defaultdict

from dutydesk.config import PROJECT_ROOT
from dutydesk.db import connect

REVISION = "276991818f41efcbf372a30cf45a1bc850c1e856"
URL = (
    "https://huggingface.co/datasets/fklc/cbp-rulings-past-2012"
    f"/resolve/{REVISION}/products.csv"
)
SHA256 = "666af90b479c4d6b0bffdda99a71b731bb16ae3e4d328fd6d8840bd051014853"

DATA_FILE = PROJECT_ROOT / "data" / "rulings.csv"
SCHEMA_FILE = PROJECT_ROOT / "db" / "002_rulings.sql"

CODE_FORMAT = re.compile(r"\d{4}\.\d{2}(\.\d{2}(\d{2})?)?")

INSERT = """
    INSERT INTO rulings
        (ruling_number, ruling_date, product_name, description, hs_code, source_url)
    VALUES (%s, %s, %s, %s, %s, %s)
"""


def download() -> None:
    if not DATA_FILE.exists():
        with urllib.request.urlopen(URL, timeout=120) as response:
            content = response.read()
        DATA_FILE.parent.mkdir(exist_ok=True)
        DATA_FILE.write_bytes(content)

    if hashlib.sha256(DATA_FILE.read_bytes()).hexdigest() != SHA256:
        raise ValueError(f"{DATA_FILE} is damaged or changed. Delete it and try again.")


def reject_reason(row: dict) -> str | None:
    if not CODE_FORMAT.fullmatch(row["hs_code"]):
        return "badly formatted code"
    if row["hs_code"][:2] in ("98", "99"):
        return "special duty code, not a product code"
    if row["hs_code"][:2] == "30":
        return "pharmaceutical, out of scope"
    if row["in_metadata"] != "1":
        return "code not confirmed by ruling metadata"
    if not row["product_description"].strip():
        return "no description"
    return None


def clean_text(text: str) -> str:
    return text.replace("\x00", "").strip()


def clean(rows: list[dict]) -> tuple[list[tuple], Counter]:
    rejected = Counter()
    groups = defaultdict(list)

    for r in rows:
        reason = reject_reason(r)
        if reason:
            rejected[reason] += 1
            continue
        key = (r["ruling_number"], r["product_name"], r["product_description"])
        groups[key].append(r)

    products = []
    for g in groups.values():
        six_digit_codes = {r["hs_code"][:7] for r in g}
        if len(six_digit_codes) > 1:
            rejected["one product, several codes"] += len(g)
            continue

        r = g[0]
        rejected["repeat of the same product"] += len(g) - 1
        products.append(
            (
                r["ruling_number"],
                r["ruling_date"][:10],
                clean_text(r["product_name"]),
                clean_text(r["product_description"]),
                r["hs_code"].replace(".", ""),
                r["source_url"],
            )
        )
    return products, rejected


def load() -> None:
    with DATA_FILE.open(encoding="utf-8", newline="") as file:
        rows = list(csv.DictReader(file))
    products, rejected = clean(rows)

    with connect() as conn, conn.cursor() as cur:
        cur.execute(SCHEMA_FILE.read_text(encoding="utf-8"))
        cur.execute("TRUNCATE rulings RESTART IDENTITY")
        cur.executemany(INSERT, products)

        print(f"Read {len(rows)} rows, loaded {len(products)}")
    for reason, count in rejected.most_common():
        print(f"  rejected {count}: {reason}")


if __name__ == "__main__":
    download()
    load()
