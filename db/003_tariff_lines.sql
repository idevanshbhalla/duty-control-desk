CREATE TABLE IF NOT EXISTS tariff_lines (
    code         text PRIMARY KEY CHECK (code ~ '^([0-9]{4}|[0-9]{6}|[0-9]{8}|[0-9]{10})$'),
    path         text NOT NULL,
    general_rate text NOT NULL,
    rate_percent numeric
);