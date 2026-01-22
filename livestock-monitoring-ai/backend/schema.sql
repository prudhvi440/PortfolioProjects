CREATE TABLE livestock_profiles (
    id UUID PRIMARY KEY,
    tag_id TEXT UNIQUE NOT NULL,
    species TEXT NOT NULL,
    breed TEXT,
    age_months INTEGER,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE TABLE livestock_vitals (
    id UUID PRIMARY KEY,
    livestock_id UUID NOT NULL REFERENCES livestock_profiles(id) ON DELETE CASCADE,
    recorded_at TIMESTAMPTZ NOT NULL,
    heart_rate_bpm INTEGER,
    temperature_c NUMERIC(4, 2),
    source TEXT,
    metadata JSONB
);

CREATE INDEX idx_livestock_vitals_livestock_time
    ON livestock_vitals(livestock_id, recorded_at DESC);

CREATE TABLE livestock_locations (
    id UUID PRIMARY KEY,
    livestock_id UUID NOT NULL REFERENCES livestock_profiles(id) ON DELETE CASCADE,
    recorded_at TIMESTAMPTZ NOT NULL,
    latitude NUMERIC(9, 6) NOT NULL,
    longitude NUMERIC(9, 6) NOT NULL,
    accuracy_m NUMERIC(6, 2),
    source TEXT,
    metadata JSONB
);

CREATE INDEX idx_livestock_locations_livestock_time
    ON livestock_locations(livestock_id, recorded_at DESC);

CREATE TABLE alerts (
    id UUID PRIMARY KEY,
    livestock_id UUID REFERENCES livestock_profiles(id) ON DELETE SET NULL,
    alert_type TEXT NOT NULL,
    severity TEXT NOT NULL,
    message TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'open',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    metadata JSONB
);
