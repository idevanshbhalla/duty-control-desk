CREATE TABLE IF NOT EXISTS rulings (
    id            integer GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    ruling_number text NOT NULL,
    ruling_date   date NOT NULL,
    product_name  text NOT NULL,
    description   text NOT NULL,
    hs_code       text NOT NULL CHECK (hs_code ~ '^([0-9]{6}|[0-9]{8}|[0-9]{10})$'),
    hs6           text GENERATED ALWAYS AS (left(hs_code, 6)) STORED,
    source_url    text NOT NULL
);

CREATE INDEX IF NOT EXISTS rulings_hs6 ON rulings (hs6);
CREATE INDEX IF NOT EXISTS rulings_date ON rulings (ruling_date);