from dutydesk.db import connect


def test_database_answers():
    with connect() as conn:
        row = conn.execute("SELECT 1").fetchone()

    assert row == (1,)
