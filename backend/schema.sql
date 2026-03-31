-- ─────────────────────────────────────────────────────────────
-- GrabDP Starter App — Database Schema
-- Engine: SQLite 3
-- ─────────────────────────────────────────────────────────────

PRAGMA foreign_keys = ON;

-- ─── Delivery Partners ────────────────────────────────────────
CREATE TABLE IF NOT EXISTS delivery_partners (
    partner_id          TEXT PRIMARY KEY,           -- e.g. DP-000001
    name                TEXT NOT NULL,
    phone               TEXT NOT NULL,
    vehicle_type        TEXT NOT NULL CHECK(vehicle_type IN ('motorcycle', 'car', 'bicycle')),
    rating              REAL NOT NULL DEFAULT 5.0 CHECK(rating BETWEEN 1.0 AND 5.0),
    status              TEXT NOT NULL DEFAULT 'offline' CHECK(status IN ('online', 'offline', 'on_delivery')),
    home_area           TEXT,                        -- Jakarta zone (e.g. Kelapa Gading)
    joined_date         TEXT NOT NULL,               -- ISO 8601 date
    total_deliveries    INTEGER NOT NULL DEFAULT 0,
    is_new_dp           INTEGER NOT NULL DEFAULT 1 CHECK(is_new_dp IN (0, 1)),  -- 1 = in starter programme
    starter_deliveries  INTEGER NOT NULL DEFAULT 0   -- deliveries completed within starter 5
);

-- ─── Restaurants ──────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS restaurants (
    restaurant_id       TEXT PRIMARY KEY,            -- e.g. REST-000001
    name                TEXT NOT NULL,
    brand               TEXT,
    address             TEXT NOT NULL,
    area                TEXT NOT NULL,               -- Jakarta zone
    cuisine_type        TEXT NOT NULL,
    rating              REAL NOT NULL DEFAULT 4.5 CHECK(rating BETWEEN 1.0 AND 5.0),
    avg_prep_minutes    INTEGER NOT NULL DEFAULT 15, -- average preparation time
    is_active           INTEGER NOT NULL DEFAULT 1
);

-- ─── Customers ────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS customers (
    customer_id         TEXT PRIMARY KEY,            -- e.g. CUST-000001
    name                TEXT NOT NULL,
    phone               TEXT NOT NULL,
    address             TEXT NOT NULL,
    area                TEXT NOT NULL,
    latitude            REAL,
    longitude           REAL,
    total_orders        INTEGER NOT NULL DEFAULT 0,
    joined_date         TEXT NOT NULL
);

-- ─── Orders ───────────────────────────────────────────────────
CREATE TABLE IF NOT EXISTS orders (
    order_id            TEXT PRIMARY KEY,            -- e.g. GFD-20250331-000001
    partner_id          TEXT REFERENCES delivery_partners(partner_id),
    restaurant_id       TEXT NOT NULL REFERENCES restaurants(restaurant_id),
    customer_id         TEXT NOT NULL REFERENCES customers(customer_id),

    -- Lifecycle
    status              TEXT NOT NULL DEFAULT 'pending'
                            CHECK(status IN ('pending','accepted','picked_up','delivered','cancelled')),
    order_time          TEXT NOT NULL,               -- ISO 8601 datetime
    accepted_time       TEXT,
    pickup_time         TEXT,
    delivery_time       TEXT,
    cancellation_reason TEXT,

    -- Items
    item_count          INTEGER NOT NULL DEFAULT 1,
    items_summary       TEXT NOT NULL,               -- e.g. "2x McChicken, 1x McFlurry"
    order_value_idr     INTEGER NOT NULL,            -- customer-facing order total

    -- Financials
    expected_payout_idr INTEGER NOT NULL,            -- shown to DP before accepting
    final_payout_idr    INTEGER,                     -- settled after delivery (may differ: tips, adjustments)
    tip_idr             INTEGER NOT NULL DEFAULT 0,
    platform_fee_idr    INTEGER NOT NULL DEFAULT 0,

    -- Distance
    pickup_distance_km  REAL NOT NULL,               -- restaurant → DP location at time of assignment
    drop_distance_km    REAL NOT NULL,               -- restaurant → customer
    total_distance_km   REAL GENERATED ALWAYS AS (pickup_distance_km + drop_distance_km) STORED,

    -- Metadata
    payment_method      TEXT NOT NULL DEFAULT 'GrabPay' CHECK(payment_method IN ('GrabPay','Cash','GrabFood Credits')),
    notes               TEXT
);

-- ─── Indexes ──────────────────────────────────────────────────
CREATE INDEX IF NOT EXISTS idx_orders_partner    ON orders(partner_id);
CREATE INDEX IF NOT EXISTS idx_orders_restaurant ON orders(restaurant_id);
CREATE INDEX IF NOT EXISTS idx_orders_customer   ON orders(customer_id);
CREATE INDEX IF NOT EXISTS idx_orders_status     ON orders(status);
CREATE INDEX IF NOT EXISTS idx_orders_time       ON orders(order_time);
CREATE INDEX IF NOT EXISTS idx_dp_status         ON delivery_partners(status);
CREATE INDEX IF NOT EXISTS idx_dp_starter        ON delivery_partners(is_new_dp, starter_deliveries);
