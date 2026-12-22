CREATE TABLE IF NOT EXISTS benchmark_products (
    task_id integer PRIMARY KEY,
    name text NOT NULL,
    category text NOT NULL,
    attributes jsonb NOT NULL,
    hs_code text NOT NULL CHECK (hs_code ~ '^[0-9]{10}$'),
    hs6 text GENERATED ALWAYS AS (left(hs_code, 6)) STORED
);