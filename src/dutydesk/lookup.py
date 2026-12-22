import sys

from dutydesk.db import connect

FIND = """
    SELECT code, path, general_rate
    FROM tariff_lines
    WHERE code LIKE %s AND general_rate <> ''
    ORDER BY code
"""


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")

    if len(sys.argv) != 2:
        sys.exit("Usage: uv run python -m dutydesk.lookup 401699")

    hs6 = sys.argv[1].replace(".", "")
    if len(hs6) != 6 or not hs6.isdigit():
        sys.exit("Give a six-digit code, such as 401699")

    with connect() as conn:
        lines = conn.execute(FIND, (hs6 + "%",)).fetchall()

    if not lines:
        sys.exit(f"{hs6} is not in the current tariff")

    for code, path, rate in lines:
        print(f"{code}  {rate}\n    {path}")


if __name__ == "__main__":
    main()
