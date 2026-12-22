import hashlib
import json
import urllib.request

from psycopg.types.json import Jsonb

from dutydesk.config import PROJECT_ROOT
from dutydesk.db import connect

REVISION = "ce9119795acef4ca537b2175e10a3feb7a0ecae9"
URL = (
    "https://huggingface.co/datasets/ATH-MaaS/HSCodeComp"
    f"/resolve/{REVISION}/data/test_data.jsonl"
)
SHA256 = "8f5cf65150c04df10bbcd44985031bd2267a5658578f374102c95244706a9f3c"

DATA_FILE = PROJECT_ROOT / "data" / "hscodecomp.jsonl"
SCHEMA_FILE = PROJECT_ROOT / "db" / "001_benchmark_products.sql"

INSERT = """
    INSERT INTO benchmark_products (task_id, name, category, attributes, hs_code)
    VALUES (%s, %s, %s, %s, %s)
"""


def download() -> None:
    if not DATA_FILE.exists():
        with urllib.request.urlopen(URL, timeout=60) as response:
            content = response.read()

        DATA_FILE.parent.mkdir(exist_ok=True)
        DATA_FILE.write_bytes(content)

    if hashlib.sha256(DATA_FILE.read_bytes()).hexdigest() != SHA256:
        raise ValueError(f"{DATA_FILE} is damaged or changed. Delete it and try again.")


def clean_code(raw: int | str) -> str:
    code = str(raw).zfill(10)
    if len(code) != 10 or not code.isdigit():
        raise ValueError(f"Not a 10-digit code: {raw!r}")
    return code


def parse_product(line: str) -> tuple:
    raw = json.loads(line)
    levels = [raw[f"cate_lv{n}_desc"] for n in range(1, 6)]
    category = " > ".join(dict.fromkeys(levels))
    attributes = json.loads(raw["product_attributes"])
    return (
        raw["task_id"],
        raw["product_name"],
        category,
        Jsonb(attributes),
        clean_code(raw["hs_code"]),
    )


def load() -> int:
    lines = DATA_FILE.read_text(encoding="utf-8").splitlines()
    products = [parse_product(line) for line in lines]

    with connect() as conn, conn.cursor() as cur:
        cur.execute(SCHEMA_FILE.read_text(encoding="utf-8"))
        cur.execute("TRUNCATE benchmark_products")
        cur.executemany(INSERT, products)

    return len(products)


if __name__ == "__main__":
    download()
    print(f"Loaded {load()} products")
