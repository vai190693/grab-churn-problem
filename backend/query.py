"""
query.py — Quick exploration queries against grab_dp.db
Run: python3 query.py
"""

import sqlite3, os

DB_PATH = os.path.join(os.path.dirname(__file__), 'grab_dp.db')
con = sqlite3.connect(DB_PATH)
con.row_factory = sqlite3.Row
cur = con.cursor()

SEP = "─" * 70

def show(title, rows, cols=None):
    print(f"\n{SEP}")
    print(f"  {title}")
    print(SEP)
    if not rows:
        print("  (no rows)")
        return
    if cols is None:
        cols = list(rows[0].keys())
    col_widths = {c: max(len(c), max(len(str(r[c] or '')) for r in rows)) for c in cols}
    header = "  " + "  ".join(c.ljust(col_widths[c]) for c in cols)
    print(header)
    print("  " + "  ".join("-" * col_widths[c] for c in cols))
    for r in rows:
        print("  " + "  ".join(str(r[c] or '').ljust(col_widths[c]) for c in cols))

# 1. Overview counts
cur.execute("SELECT COUNT(*) n FROM orders")
n_orders = cur.fetchone()['n']
cur.execute("SELECT COUNT(*) n FROM delivery_partners")
n_dp = cur.fetchone()['n']
cur.execute("SELECT COUNT(*) n FROM restaurants")
n_rest = cur.fetchone()['n']
cur.execute("SELECT COUNT(*) n FROM customers")
n_cust = cur.fetchone()['n']

print(f"\n{'═'*70}")
print("  GrabDP Database — Summary")
print(f"{'═'*70}")
print(f"  Orders:             {n_orders}")
print(f"  Delivery Partners:  {n_dp}  (10 in Starter Programme)")
print(f"  Restaurants:        {n_rest}")
print(f"  Customers:          {n_cust}")

# 2. Order status breakdown
cur.execute("""
    SELECT status,
           COUNT(*) AS count,
           ROUND(100.0*COUNT(*)/SUM(COUNT(*)) OVER(),1) AS pct
    FROM orders GROUP BY status ORDER BY count DESC
""")
show("Order Status Breakdown", cur.fetchall(), ['status','count','pct'])

# 3. Sample orders with full context
cur.execute("""
    SELECT o.order_id,
           dp.name  AS partner,
           r.name   AS restaurant,
           c.name   AS customer,
           o.status,
           o.item_count,
           o.order_value_idr,
           o.expected_payout_idr,
           o.final_payout_idr,
           o.pickup_distance_km,
           o.drop_distance_km,
           o.total_distance_km
    FROM orders o
    LEFT JOIN delivery_partners dp ON dp.partner_id = o.partner_id
    JOIN restaurants r ON r.restaurant_id = o.restaurant_id
    JOIN customers   c ON c.customer_id   = o.customer_id
    WHERE o.status = 'delivered'
    LIMIT 8
""")
show("Sample Delivered Orders", cur.fetchall())

# 4. New DP (starter programme) progress
cur.execute("""
    SELECT dp.partner_id,
           dp.name,
           dp.starter_deliveries AS done,
           5 - dp.starter_deliveries AS remaining,
           dp.status,
           dp.home_area
    FROM delivery_partners dp
    WHERE dp.is_new_dp = 1
    ORDER BY dp.starter_deliveries DESC
""")
show("Starter Programme — New DP Progress (target: 5 deliveries)", cur.fetchall())

# 5. Payout analysis
cur.execute("""
    SELECT
        COUNT(*) AS total_orders,
        ROUND(AVG(pickup_distance_km),2) AS avg_pickup_km,
        ROUND(AVG(drop_distance_km),2)   AS avg_drop_km,
        ROUND(AVG(total_distance_km),2)  AS avg_total_km,
        ROUND(AVG(expected_payout_idr))  AS avg_expected_payout,
        ROUND(AVG(final_payout_idr))     AS avg_final_payout,
        ROUND(AVG(tip_idr),0)            AS avg_tip
    FROM orders WHERE status = 'delivered'
""")
show("Payout & Distance — Delivered Orders", cur.fetchall())

# 6. Top restaurants by order volume
cur.execute("""
    SELECT r.name, r.area, r.cuisine_type,
           COUNT(*) AS orders,
           ROUND(AVG(o.order_value_idr)) AS avg_order_value
    FROM orders o JOIN restaurants r ON r.restaurant_id = o.restaurant_id
    GROUP BY o.restaurant_id
    ORDER BY orders DESC LIMIT 10
""")
show("Top 10 Restaurants by Order Volume", cur.fetchall())

con.close()
print(f"\n{SEP}")
print("  Done. Run `sqlite3 backend/grab_dp.db` to explore interactively.")
print(SEP)
