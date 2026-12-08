-- Safe to rerun on the existing News OPS schema used in this project.
-- No DROP, DELETE, TRUNCATE or subscriber activation.
BEGIN;
CREATE TABLE IF NOT EXISTS subscribers (
    id SERIAL PRIMARY KEY,
    email VARCHAR(254) NOT NULL,
    source VARCHAR(100) NOT NULL,
    active BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (email, source)
);
CREATE TABLE IF NOT EXISTS delivery_history (
    id SERIAL PRIMARY KEY,
    email VARCHAR(254) NOT NULL,
    source VARCHAR(100) NOT NULL,
    delivery_date DATE NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('sending', 'sent', 'needs_review')),
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (email, source, delivery_date)
);
COMMIT;
