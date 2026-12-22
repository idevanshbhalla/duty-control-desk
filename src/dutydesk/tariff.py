import hashlib
import json
import re
import urllib.request

from dutydesk.config import PROJECT_ROOT
from dutydesk.db import connect

# US tariff, 2026 Revision 24, in force from 7 December 2026.
URL = (
    "https://www.usitc.gov/sites/default/files/tata/hts/hts_2026_revision_24_json.json"
)
SHA256 = "39007812753ca8938aa48e16cbb6aa9efd26a3ddcaaf3a53586210e3403c5c60"

DATA_FILE = PROJECT_ROOT / "data" / "tariff.json"
SCHEMA_FILE = PROJECT_ROOT / "db" / "003_tariff_lines.sql"

SKIP_CHAPTERS = ("30", "98", "99")
PERCENT = re.compile(r"(\d+(?:\.\d+)?)%")

INSERT = """
    INSERT INTO tariff_lines (code, path, general_rate, rate_percent)
    VALUES (%s, %s, %s, %s)
"""


def download() -> None:
    if not DATA_FILE.exists():
        with urllib.request.urlopen(URL, timeout=120) as response:
            content = response.read()
        DATA_FILE.parent.mkdir(exist_ok=True)
        DATA_FILE.write_bytes(content)

    if hashlib.sha256(DATA_FILE.read_bytes()).hexdigest() != SHA256:
        raise ValueError(f"{DATA_FILE} is damaged or changed. Delete it and try again.")


def parse_rate(text: str) -> float | None:
    if text == "Free":
        return 0.0
    match = PERCENT.fullmatch(text)
    if match:
        return float(match.group(1))
    return None


def build_lines(rows: list[dict]) -> list[tuple]:
    lines = []
    parents = []

    for row in rows:
        level = int(row["indent"])
        description = row["description"].strip().rstrip(":")
        parents = parents[:level] + [description]

        code = row["htsno"].replace(".", "")
        if not code or code.startswith(SKIP_CHAPTERS):
            continue

        rate = (row["general"] or "").strip()
        lines.append((code, " > ".join(parents), rate, parse_rate(rate)))

    return lines


def load() -> int:
    rows = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    lines = build_lines(rows)

    with connect() as conn, conn.cursor() as cur:
        cur.execute(SCHEMA_FILE.read_text(encoding="utf-8"))
        cur.execute("TRUNCATE tariff_lines")
        cur.executemany(INSERT, lines)

    return len(lines)


if __name__ == "__main__":
    download()
    print(f"Loaded {load()} tariff lines")
