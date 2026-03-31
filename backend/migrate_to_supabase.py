"""
migrate_to_supabase.py
──────────────────────
Reads grab_dp.db (SQLite) and pushes all rows to a Supabase PostgreSQL
instance via psycopg2 (direct PostgreSQL connection).

Setup:
  1. pip3 install psycopg2-binary python-dotenv
  2. Create backend/.env with your Supabase credentials (see below)
  3. python3 backend/migrate_to_supabase.py

.env format:
  SUPABASE_DB_HOST=db.<your-project-ref>.supabase.co
  SUPABASE_DB_PORT=5432
  SUPABASE_DB_NAME=postgres
  SUPABASE_DB_USER=postgres
  SUPABASE_DB_PASSWORD=<your-db-password>

Where to find credentials:
  Supabase Dashboard → Project Settings → Database → Connection string
  Use the "URI" tab and split out the components, OR use the direct
  "Connection parameters" section.
"""

import sqlite3, os, sys
from datetime import datetime

# ── dependency check ──────────────────────────────────────────
try:
    import psycopg2
    import psycopg2.extras
    from dotenv import load_dotenv
except ImportError:
    print("Installing required packages...")
    os.system(f"{sys.executable} -m pip install psycopg2-binary python-dotenv -q")
    import psycopg2
    import psycopg2.extras
    from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

SQLITE_PATH = os.path.join(os.path.dirname(__file__), 'grab_dp.db')
SCHEMA_PATH = os.path.join(os.path.dirname(__file__), 'schema_postgres.sql')

# ── helpers ───────────────────────────────────────────────────
def get_pg_conn():
    required = ['SUPABASE_DB_HOST','SUPABASE_DB_PORT','SUPABASE_DB_NAME',
                'SUPABASE_DB_USER','SUPABASE_DB_PASSWORD']
    missing  = [k for k in required if not os.getenv(k)]
    if missing:
        print(f"\nMissing env vars: {', '.join(missing)}")
        print("Create backend/.env — see file header for format.")
        sys.exit(1)

    return psycopg2.connect(
        host     = os.getenv('SUPABASE_DB_HOST'),
        port     = int(os.getenv('SUPABASE_DB_PORT', 5432)),
        dbname   = os.getenv('SUPABASE_DB_NAME', 'postgres'),
        user     = os.getenv('SUPABASE_DB_USER', 'postgres'),
        password = os.getenv('SUPABASE_DB_PASSWORD'),
        sslmode  = 'require',    # Supabase requires SSL
        connect_timeout = 10,
    )

def iso_to_ts(val):
    """Convert SQLite ISO string to Python datetime (psycopg2 handles the rest)."""
    if val is None:
        return None
    for fmt in ('%Y-%m-%dT%H:%M:%S', '%Y-%m-%d %H:%M:%S', '%Y-%m-%d'):
        try:
            return datetime.strptime(val, fmt)
        except ValueError:
            continue
    return val

def int_to_bool(val):
    return bool(val) if val is not None else None

SEP = "─" * 60

# ── main ──────────────────────────────────────────────────────
def main():
    print(f"\n{'═'*60}")
    print("  GrabDP → Supabase Migration")
    print(f"{'═'*60}")

    # 1. Source: SQLite
    if not os.path.exists(SQLITE_PATH):
        print(f"SQLite DB not found at {SQLITE_PATH}")
        print("Run seed.py first.")
        sys.exit(1)

    sq = sqlite3.connect(SQLITE_PATH)
    sq.row_factory = sqlite3.Row

    # 2. Target: Supabase / PostgreSQL
    print("Connecting to Supabase...")
    pg = get_pg_conn()
    pgc = pg.cursor()
    print("Connected.\n")

    # 3. Apply schema
    print("Applying schema...")
    with open(SCHEMA_PATH) as f:
        pgc.execute(f.read())
    pg.commit()
    print("Schema applied.\n")

    # ── delivery_partners ──────────────────────────────────────
    print(f"{SEP}\n  Migrating delivery_partners...")
    rows = sq.execute("SELECT * FROM delivery_partners").fetchall()
    for r in rows:
        pgc.execute("""
            INSERT INTO delivery_partners
            (partner_id,name,phone,vehicle_type,rating,status,home_area,
             joined_date,total_deliveries,is_new_dp,starter_deliveries)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (partner_id) DO NOTHING
        """, (
            r['partner_id'], r['name'], r['phone'], r['vehicle_type'],
            r['rating'], r['status'], r['home_area'],
            r['joined_date'], r['total_deliveries'],
            int_to_bool(r['is_new_dp']), r['starter_deliveries'],
        ))
    pg.commit()
    print(f"  ✓ {len(rows)} delivery partners")

    # ── restaurants ───────────────────────────────────────────
    print(f"  Migrating restaurants...")
    rows = sq.execute("SELECT * FROM restaurants").fetchall()
    for r in rows:
        pgc.execute("""
            INSERT INTO restaurants
            (restaurant_id,name,brand,address,area,cuisine_type,
             rating,avg_prep_minutes,is_active)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (restaurant_id) DO NOTHING
        """, (
            r['restaurant_id'], r['name'], r['brand'], r['address'],
            r['area'], r['cuisine_type'], r['rating'],
            r['avg_prep_minutes'], int_to_bool(r['is_active']),
        ))
    pg.commit()
    print(f"  ✓ {len(rows)} restaurants")

    # ── customers ─────────────────────────────────────────────
    print(f"  Migrating customers...")
    rows = sq.execute("SELECT * FROM customers").fetchall()
    for r in rows:
        pgc.execute("""
            INSERT INTO customers
            (customer_id,name,phone,address,area,latitude,longitude,
             total_orders,joined_date)
            VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
            ON CONFLICT (customer_id) DO NOTHING
        """, (
            r['customer_id'], r['name'], r['phone'], r['address'],
            r['area'], r['latitude'], r['longitude'],
            r['total_orders'], r['joined_date'],
        ))
    pg.commit()
    print(f"  ✓ {len(rows)} customers")

    # ── orders ────────────────────────────────────────────────
    print(f"  Migrating orders...")
    rows = sq.execute("SELECT * FROM orders").fetchall()
    for r in rows:
        pgc.execute("""
            INSERT INTO orders (
                order_id, partner_id, restaurant_id, customer_id, status,
                order_time, accepted_time, pickup_time, delivery_time,
                cancellation_reason, item_count, items_summary, order_value_idr,
                expected_payout_idr, final_payout_idr, tip_idr, platform_fee_idr,
                pickup_distance_km, drop_distance_km, payment_method, notes
            ) VALUES (
                %s,%s,%s,%s,%s, %s,%s,%s,%s, %s,%s,%s,%s, %s,%s,%s,%s, %s,%s,%s,%s
            )
            ON CONFLICT (order_id) DO NOTHING
        """, (
            r['order_id'], r['partner_id'], r['restaurant_id'], r['customer_id'], r['status'],
            iso_to_ts(r['order_time']), iso_to_ts(r['accepted_time']),
            iso_to_ts(r['pickup_time']), iso_to_ts(r['delivery_time']),
            r['cancellation_reason'], r['item_count'], r['items_summary'], r['order_value_idr'],
            r['expected_payout_idr'], r['final_payout_idr'], r['tip_idr'], r['platform_fee_idr'],
            r['pickup_distance_km'], r['drop_distance_km'], r['payment_method'], r['notes'],
        ))
    pg.commit()
    print(f"  ✓ {len(rows)} orders")

    # ── verify ────────────────────────────────────────────────
    print(f"\n{SEP}")
    print("  Verification (row counts in Supabase):")
    for tbl in ('delivery_partners','restaurants','customers','orders'):
        pgc.execute(f"SELECT COUNT(*) FROM {tbl}")
        print(f"    {tbl:<25} {pgc.fetchone()[0]} rows")

    sq.close()
    pg.close()
    print(f"\n  Migration complete.")
    print(f"{'═'*60}\n")

if __name__ == '__main__':
    main()
