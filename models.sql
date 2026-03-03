CREATE TABLE listings (
    id SERIAL PRIMARY KEY,
    external_id TEXT UNIQUE,
    address TEXT,
    zip_code TEXT,
    price NUMERIC,
    sqft NUMERIC,
    units INT,
    ppsqft NUMERIC,
    created_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE zip_baseline (
    zip_code TEXT PRIMARY KEY,
    median_ppsqft NUMERIC,
    std_ppsqft NUMERIC,
    median_cap_rate NUMERIC,
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE alerts_sent (
    listing_id TEXT PRIMARY KEY,
    sent_at TIMESTAMP DEFAULT NOW()
);
