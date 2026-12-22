CREATE OR REPLACE VIEW current_rulings AS
SELECT *
FROM rulings r
WHERE EXISTS (SELECT 1 FROM tariff_lines t WHERE left(t.code, 6) = r.hs6);

CREATE OR REPLACE VIEW searchable_rulings AS
SELECT *
FROM current_rulings
WHERE ruling_date < '2025-07-01';

CREATE TABLE IF NOT EXISTS eval_cases (
    ruling_number text PRIMARY KEY,
    split text NOT NULL CHECK (split IN ('validation', 'test')),
    product_name text NOT NULL,
    description text NOT NULL,
    hs6 text NOT NULL
);
