-- ─────────────────────────────────────────────────────────────────────────
-- GrabDP Starter App — PostgreSQL Schema (Supabase-compatible)
-- ─────────────────────────────────────────────────────────────────────────
-- Key upgrades from SQLite schema:
--   • TIMESTAMPTZ  for all date/time columns (timezone-aware)
--   • BOOLEAN      instead of INTEGER 0/1 flags
--   • NUMERIC(12,2) for all IDR money values  (no float rounding)
--   • NUMERIC(6,2)  for distances
--   • Row Level Security (RLS) stubs — enable per table when auth is added
-- ─────────────────────────────────────────────────────────────────────────

-- ─── Extensions ──────────────────────────────────────────────────────────
CREATE EXTENSION IF NOT EXISTS "pgcrypto";   -- for gen_random_uuid() if needed

-- ─── Delivery Partners ───────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS delivery_partners (
    partner_id          TEXT         PRIMARY KEY,          -- e.g. DP-000001
    name                TEXT         NOT NULL,
    phone               TEXT         NOT NULL,
    vehicle_type        TEXT         NOT NULL
                            CHECK (vehicle_type IN ('motorcycle', 'car', 'bicycle')),
    rating              NUMERIC(3,1) NOT NULL DEFAULT 5.0
                            CHECK (rating BETWEEN 1.0 AND 5.0),
    status              TEXT         NOT NULL DEFAULT 'offline'
                            CHECK (status IN ('online', 'offline', 'on_delivery')),
    home_area           TEXT,
    joined_date         DATE         NOT NULL,
    total_deliveries    INTEGER      NOT NULL DEFAULT 0,
    is_new_dp           BOOLEAN      NOT NULL DEFAULT TRUE,
    starter_deliveries  INTEGER      NOT NULL DEFAULT 0
                            CHECK (starter_deliveries BETWEEN 0 AND 5),
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- ─── Restaurants ─────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS restaurants (
    restaurant_id       TEXT         PRIMARY KEY,          -- e.g. REST-000001
    name                TEXT         NOT NULL,
    brand               TEXT,
    address             TEXT         NOT NULL,
    area                TEXT         NOT NULL,
    cuisine_type        TEXT         NOT NULL,
    rating              NUMERIC(3,1) NOT NULL DEFAULT 4.5
                            CHECK (rating BETWEEN 1.0 AND 5.0),
    avg_prep_minutes    INTEGER      NOT NULL DEFAULT 15,
    is_active           BOOLEAN      NOT NULL DEFAULT TRUE,
    latitude            NUMERIC(9,6),
    longitude           NUMERIC(9,6),
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- ─── Customers ───────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS customers (
    customer_id         TEXT         PRIMARY KEY,          -- e.g. CUST-000001
    name                TEXT         NOT NULL,
    phone               TEXT         NOT NULL,
    address             TEXT         NOT NULL,
    area                TEXT         NOT NULL,
    latitude            NUMERIC(9,6),
    longitude           NUMERIC(9,6),
    total_orders        INTEGER      NOT NULL DEFAULT 0,
    joined_date         DATE         NOT NULL,
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- ─── Orders ──────────────────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS orders (
    order_id            TEXT         PRIMARY KEY,          -- GFD-20250331-000001
    partner_id          TEXT         REFERENCES delivery_partners(partner_id) ON DELETE SET NULL,
    restaurant_id       TEXT         NOT NULL REFERENCES restaurants(restaurant_id),
    customer_id         TEXT         NOT NULL REFERENCES customers(customer_id),

    -- Lifecycle
    status              TEXT         NOT NULL DEFAULT 'pending'
                            CHECK (status IN ('pending','accepted','picked_up','delivered','cancelled')),
    order_time          TIMESTAMPTZ  NOT NULL,
    accepted_time       TIMESTAMPTZ,
    pickup_time         TIMESTAMPTZ,
    delivery_time       TIMESTAMPTZ,
    cancellation_reason TEXT,

    -- Items
    item_count          INTEGER      NOT NULL DEFAULT 1,
    items_summary       TEXT         NOT NULL,
    order_value_idr     NUMERIC(12,2) NOT NULL,

    -- Financials  (all in IDR)
    expected_payout_idr NUMERIC(12,2) NOT NULL,
    final_payout_idr    NUMERIC(12,2),
    tip_idr             NUMERIC(12,2) NOT NULL DEFAULT 0,
    platform_fee_idr    NUMERIC(12,2) NOT NULL DEFAULT 0,

    -- Distance (km)
    pickup_distance_km  NUMERIC(6,2) NOT NULL,
    drop_distance_km    NUMERIC(6,2) NOT NULL,
    total_distance_km   NUMERIC(6,2) GENERATED ALWAYS AS
                            (pickup_distance_km + drop_distance_km) STORED,

    -- Metadata
    payment_method      TEXT         NOT NULL DEFAULT 'GrabPay'
                            CHECK (payment_method IN ('GrabPay','Cash','GrabFood Credits')),
    notes               TEXT,
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW(),
    updated_at          TIMESTAMPTZ  NOT NULL DEFAULT NOW()
);

-- ─── Indexes ─────────────────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_orders_partner      ON orders(partner_id);
CREATE INDEX IF NOT EXISTS idx_orders_restaurant   ON orders(restaurant_id);
CREATE INDEX IF NOT EXISTS idx_orders_customer     ON orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_status       ON orders(status);
CREATE INDEX IF NOT EXISTS idx_orders_time         ON orders(order_time DESC);
CREATE INDEX IF NOT EXISTS idx_dp_status           ON delivery_partners(status);
CREATE INDEX IF NOT EXISTS idx_dp_starter          ON delivery_partners(is_new_dp, starter_deliveries)
                                                      WHERE is_new_dp = TRUE;

-- ─── Auto-update updated_at ──────────────────────────────────────────────
CREATE OR REPLACE FUNCTION touch_updated_at()
RETURNS TRIGGER LANGUAGE plpgsql AS $$
BEGIN NEW.updated_at = NOW(); RETURN NEW; END;
$$;

CREATE OR REPLACE TRIGGER trg_orders_updated_at
    BEFORE UPDATE ON orders
    FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

CREATE OR REPLACE TRIGGER trg_dp_updated_at
    BEFORE UPDATE ON delivery_partners
    FOR EACH ROW EXECUTE FUNCTION touch_updated_at();

-- ─── Row Level Security stubs ─────────────────────────────────────────────
-- Uncomment and customise once Supabase Auth is wired up.
--
-- ALTER TABLE orders              ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE delivery_partners   ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE customers           ENABLE ROW LEVEL SECURITY;
-- ALTER TABLE restaurants         ENABLE ROW LEVEL SECURITY;
--
-- Example: DPs can only read their own orders
-- CREATE POLICY dp_own_orders ON orders
--     FOR SELECT USING (partner_id = current_setting('app.current_partner_id'));
