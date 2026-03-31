"""
explore.py — Interactive query runner against live Supabase DB
Run: python3 backend/explore.py
"""

import os, psycopg2, psycopg2.extras
from dotenv import load_dotenv

load_dotenv(os.path.join(os.path.dirname(__file__), '.env'))

con = psycopg2.connect(
    host     = os.getenv('SUPABASE_DB_HOST'),
    port     = int(os.getenv('SUPABASE_DB_PORT', 5432)),
    dbname   = os.getenv('SUPABASE_DB_NAME', 'postgres'),
    user     = os.getenv('SUPABASE_DB_USER'),
    password = os.getenv('SUPABASE_DB_PASSWORD'),
    sslmode  = 'require',
)
con.autocommit = True
cur = con.cursor(cursor_factory=psycopg2.extras.RealDictCursor)

QUERIES = {
    "1": ("Orders with full context (20 most recent)", """
        SELECT o.order_id, c.name AS customer, r.name AS restaurant,
               dp.name AS delivery_partner, o.status,
               o.expected_payout_idr, o.final_payout_idr,
               o.pickup_distance_km, o.drop_distance_km, o.order_time
        FROM orders o
        JOIN customers c ON c.customer_id = o.customer_id
        JOIN restaurants r ON r.restaurant_id = o.restaurant_id
        LEFT JOIN delivery_partners dp ON dp.partner_id = o.partner_id
        ORDER BY o.order_time DESC LIMIT 20
    """),
    "2": ("Order status breakdown", """
        SELECT status, COUNT(*) AS count,
               ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER(),1) AS pct
        FROM orders GROUP BY status ORDER BY count DESC
    """),
    "3": ("New DP starter programme progress", """
        SELECT partner_id, name, starter_deliveries AS done,
               5 - starter_deliveries AS remaining, status, home_area
        FROM delivery_partners WHERE is_new_dp = TRUE
        ORDER BY starter_deliveries DESC
    """),
    "4": ("Payout & distance summary (delivered orders)", """
        SELECT COUNT(*) AS total,
               ROUND(AVG(pickup_distance_km)::numeric,2) AS avg_pickup_km,
               ROUND(AVG(drop_distance_km)::numeric,2)   AS avg_drop_km,
               ROUND(AVG(expected_payout_idr)::numeric)  AS avg_expected,
               ROUND(AVG(final_payout_idr)::numeric)     AS avg_final,
               ROUND(AVG(tip_idr)::numeric)               AS avg_tip
        FROM orders WHERE status = 'delivered'
    """),
    "5": ("Top 10 restaurants by order volume", """
        SELECT r.name, r.area, r.cuisine_type,
               COUNT(*) AS orders,
               ROUND(AVG(o.order_value_idr)::numeric) AS avg_order_value
        FROM orders o JOIN restaurants r ON r.restaurant_id = o.restaurant_id
        GROUP BY r.restaurant_id, r.name, r.area, r.cuisine_type
        ORDER BY orders DESC LIMIT 10
    """),
    "6": ("All customers", "SELECT * FROM customers ORDER BY joined_date DESC"),
    "7": ("All restaurants", "SELECT * FROM restaurants ORDER BY area"),
    "8": ("All delivery partners", "SELECT * FROM delivery_partners ORDER BY joined_date DESC"),
}

SEP = "─" * 72

def print_table(rows):
    if not rows:
        print("  (no rows)")
        return
    cols = list(rows[0].keys())
    widths = {c: max(len(c), max(len(str(r[c] or '')) for r in rows)) for c in cols}
    widths = {c: min(w, 28) for c, w in widths.items()}  # cap column width
    header = "  " + "  ".join(c.ljust(widths[c]) for c in cols)
    print(header)
    print("  " + "  ".join("-" * widths[c] for c in cols))
    for r in rows:
        print("  " + "  ".join(str(r[c] or '')[:widths[c]].ljust(widths[c]) for c in cols))
    print(f"\n  {len(rows)} row(s)")

while True:
    print(f"\n{'═'*72}")
    print("  Supabase Explorer — GrabDP")
    print(f"{'═'*72}")
    for k, (label, _) in QUERIES.items():
        print(f"  {k}. {label}")
    print("  q. Quit")
    print("  Or type a custom SQL query")
    print(SEP)
    choice = input("  > ").strip()

    if choice.lower() == 'q':
        break
    elif choice in QUERIES:
        label, sql = QUERIES[choice]
        print(f"\n{SEP}\n  {label}\n{SEP}")
        cur.execute(sql)
        print_table(cur.fetchall())
    elif choice:
        try:
            cur.execute(choice)
            if cur.description:
                print_table(cur.fetchall())
            else:
                print(f"  OK — {cur.rowcount} row(s) affected")
        except Exception as e:
            print(f"  Error: {e}")

con.close()
print("  Bye.")
