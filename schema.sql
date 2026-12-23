CREATE TABLE orders (
 id INTEGER PRIMARY KEY, paid_at TEXT NOT NULL, status TEXT NOT NULL,
 approved INTEGER NOT NULL, channel TEXT, seller_id INTEGER,
 gross_cents INTEGER NOT NULL, refund_cents INTEGER, external_ref TEXT
);