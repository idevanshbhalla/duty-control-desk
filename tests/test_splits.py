"""Checks the real data, so run the loaders and dutydesk.splits first."""

from dutydesk.db import connect


def count(sql):
    with connect() as conn:
        return conn.execute(sql).fetchone()[0]


def test_each_split_has_500_cases():
    assert count("SELECT count(*) FROM eval_cases WHERE split = 'validation'") == 500
    assert count("SELECT count(*) FROM eval_cases WHERE split = 'test'") == 500


def test_no_eval_ruling_is_searchable():
    leaked = count("""
        SELECT count(*)
        FROM eval_cases e
        JOIN searchable_rulings s USING (ruling_number)
    """)
    assert leaked == 0


def test_no_eval_description_is_searchable():
    leaked = count("""
        SELECT count(*)
        FROM eval_cases e
        JOIN searchable_rulings s ON lower(s.description) = lower(e.description)
    """)
    assert leaked == 0


def test_retired_codes_are_not_searchable():
    retired = count("""
        SELECT count(*)
        FROM searchable_rulings s
        WHERE NOT EXISTS (
            SELECT 1 FROM tariff_lines t WHERE left(t.code, 6) = s.hs6
        )
    """)
    assert retired == 0
