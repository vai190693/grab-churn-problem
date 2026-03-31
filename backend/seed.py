"""
seed.py — Generate and load dummy data into grab_dp.db
Run: python3 seed.py

Generates:
  - 50  delivery partners  (10 are "new" DP in starter programme)
  - 30  restaurants         (Jakarta areas)
  - 200 customers
  - 500 orders              (mix of statuses, realistic financials)
"""

import sqlite3, random, uuid, os
from datetime import datetime, timedelta
from faker import Faker

fake = Faker('id_ID')   # Indonesian locale for names/addresses
Faker.seed(42)
random.seed(42)

DB_PATH   = os.path.join(os.path.dirname(__file__), 'grab_dp.db')
SCHEMA    = os.path.join(os.path.dirname(__file__), 'schema.sql')

# ── Jakarta zones with rough lat/lng centres ─────────────────
ZONES = {
    'Kelapa Gading':   (-6.1619,  106.9021),
    'SCBD':            (-6.2146,  106.8089),
    'Cempaka Putih':   (-6.1776,  106.8727),
    'Menteng':         (-6.1944,  106.8344),
    'Kemang':          (-6.2607,  106.8136),
    'Senayan':         (-6.2245,  106.8010),
    'Pluit':           (-6.1186,  106.7973),
    'Bekasi':          (-6.2349,  106.9896),
    'Depok':           (-6.4025,  106.7942),
    'Tangerang':       (-6.1783,  106.6319),
}
ZONE_NAMES = list(ZONES.keys())

# ── Restaurant data ──────────────────────────────────────────
RESTAURANTS_DATA = [
    ("McD Kelapa Gading",        "McDonald's",      "Kelapa Gading",  "Fast Food",   4.3, 10),
    ("KFC Kelapa Gading",        "KFC",             "Kelapa Gading",  "Fast Food",   4.2, 12),
    ("Sate Pak Kumis",           None,              "Kemang",         "Indonesian",  4.7, 20),
    ("Warung Nasi Padang Minang","None",            "Menteng",        "Indonesian",  4.6, 15),
    ("Pizza Hut SCBD",           "Pizza Hut",       "SCBD",           "Pizza",       4.1, 20),
    ("Starbucks SCBD",           "Starbucks",       "SCBD",           "Café",        4.4,  8),
    ("Bakmi GM Cempaka Putih",   "Bakmi GM",        "Cempaka Putih",  "Chinese",     4.5, 18),
    ("Ayam Geprek Bu Rum",       None,              "Cempaka Putih",  "Indonesian",  4.8, 12),
    ("Yoshinoya Senayan",        "Yoshinoya",       "Senayan",        "Japanese",    4.0, 10),
    ("Chatime Menteng",          "Chatime",         "Menteng",        "Bubble Tea",  4.3,  5),
    ("Solaria Kelapa Gading",    "Solaria",         "Kelapa Gading",  "Indonesian",  4.2, 20),
    ("Burger King Pluit",        "Burger King",     "Pluit",          "Fast Food",   4.0, 12),
    ("Sushi Tei SCBD",           "Sushi Tei",       "SCBD",           "Japanese",    4.5, 25),
    ("Hokben Kelapa Gading",     "Hoka Hoka Bento", "Kelapa Gading",  "Japanese",    4.3, 15),
    ("Es Teler 77 Kemang",       "Es Teler 77",     "Kemang",         "Indonesian",  4.4, 10),
    ("Domino's Pizza Senayan",   "Domino's",        "Senayan",        "Pizza",       4.1, 22),
    ("A&W Cempaka Putih",        "A&W",             "Cempaka Putih",  "Fast Food",   3.9, 10),
    ("Nasi Goreng Kambing Kebon Sirih", None,       "Menteng",        "Indonesian",  4.9, 25),
    ("Pho 24 SCBD",              "Pho 24",          "SCBD",           "Vietnamese",  4.2, 18),
    ("Kopi Kenangan Kelapa Gading","Kopi Kenangan", "Kelapa Gading",  "Café",        4.5,  7),
    ("Geprek Bensu Pluit",       "Geprek Bensu",    "Pluit",          "Indonesian",  4.3, 12),
    ("Fore Coffee Senayan",      "Fore Coffee",     "Senayan",        "Café",        4.4,  8),
    ("Gokana Ramen Kemang",      "Gokana",          "Kemang",         "Japanese",    4.1, 20),
    ("Mie Gacoan Depok",         "Mie Gacoan",      "Depok",          "Indonesian",  4.6, 15),
    ("Warung Seafood Pluit",     None,              "Pluit",          "Seafood",     4.7, 30),
    ("CFC Tangerang",            "CFC",             "Tangerang",      "Fast Food",   3.8, 10),
    ("Bakso Malang Cak Man",     None,              "Bekasi",         "Indonesian",  4.6, 15),
    ("Indomie Abang Adek",       None,              "Kemang",         "Indonesian",  4.8, 10),
    ("J.CO Donuts Kelapa Gading","J.CO",            "Kelapa Gading",  "Bakery/Café", 4.3,  8),
    ("Thai Express SCBD",        "Thai Express",    "SCBD",           "Thai",        4.2, 18),
]

# ── Menu items pool (per cuisine) ────────────────────────────
MENU_BY_CUISINE = {
    "Fast Food":    ["Burger Kombo", "Ayam Goreng", "French Fries", "Chicken Sandwich",
                     "Soft Drink", "Ice Cream", "Nuggets", "Twister"],
    "Indonesian":   ["Nasi Goreng", "Ayam Geprek", "Sate Ayam", "Gado-Gado",
                     "Rendang", "Soto Ayam", "Mie Goreng", "Nasi Padang"],
    "Japanese":     ["Ramen", "Gyudon", "Chicken Katsu", "Sushi Set", "Takoyaki",
                     "Edamame", "Teriyaki Chicken"],
    "Pizza":        ["Pizza Reguler", "Pizza Family", "Pasta", "Garlic Bread", "Chicken Wings"],
    "Chinese":      ["Bakmi Goreng", "Bakmi Kuah", "Nasi Tim Ayam", "Cap Cay", "Pangsit"],
    "Café":         ["Kopi Susu", "Americano", "Latte", "Croissant", "Sandwich", "Matcha Latte"],
    "Bubble Tea":   ["Brown Sugar Boba", "Taro Milk Tea", "Matcha Latte", "Fruit Tea"],
    "Vietnamese":   ["Pho Sapi", "Pho Ayam", "Spring Roll", "Bánh mì"],
    "Seafood":      ["Udang Bakar", "Ikan Bakar", "Cumi Goreng", "Kepiting Saus Tiram"],
    "Bakery/Café":  ["Donut Original", "Donut Coklat", "Kopi", "Cheese Cake"],
    "Thai":         ["Pad Thai", "Tom Yum", "Green Curry", "Mango Sticky Rice"],
    None:           ["Menu Spesial", "Paket Hemat", "Combo Reguler"],
}

PAYMENT_METHODS = ['GrabPay', 'Cash', 'GrabFood Credits']
PAYMENT_WEIGHTS = [0.60, 0.25, 0.15]

CANCEL_REASONS = [
    "Restoran tutup", "Stok habis", "DP membatalkan", "Pelanggan membatalkan",
    "Pesanan terlalu jauh", "Cuaca buruk",
]

# ── Helpers ──────────────────────────────────────────────────
def jitter(lat, lng, km=2.0):
    """Add random km-level noise to a coordinate."""
    dlat = random.uniform(-km, km) / 111.0
    dlng = random.uniform(-km, km) / (111.0 * abs(lat) / 6.0 + 1)
    return round(lat + dlat, 5), round(lng + dlng, 5)

def rand_distance(min_km=0.5, max_km=8.0):
    return round(random.uniform(min_km, max_km), 2)

def payout(order_value, pickup_km, drop_km):
    """Estimate expected payout: base 5000 + per-km rate + 8% of order value."""
    base     = 5_000
    per_km   = 2_200
    fraction = 0.08
    raw = base + per_km * (pickup_km + drop_km) + fraction * order_value
    # Round to nearest 500
    return int(round(raw / 500) * 500)

def order_id(dt, seq):
    return f"GFD-{dt.strftime('%Y%m%d')}-{seq:06d}"

def fmt_dt(dt):
    return dt.strftime('%Y-%m-%dT%H:%M:%S')

def random_items(cuisine):
    items = MENU_BY_CUISINE.get(cuisine, MENU_BY_CUISINE[None])
    count = random.randint(1, 4)
    chosen = random.sample(items, min(count, len(items)))
    qtys   = [random.randint(1, 3) for _ in chosen]
    summary = ", ".join(f"{q}x {name}" for q, name in zip(qtys, chosen))
    total_count = sum(qtys)
    return summary, total_count

# ── Build DB ─────────────────────────────────────────────────
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)
    print(f"Removed existing {DB_PATH}")

con = sqlite3.connect(DB_PATH)
cur = con.cursor()

with open(SCHEMA) as f:
    con.executescript(f.read())
print("Schema created.")

# ── 1. Delivery Partners ─────────────────────────────────────
partners = []
for i in range(1, 51):
    pid       = f"DP-{i:06d}"
    joined    = fake.date_between(start_date='-2y', end_date='today')
    is_new    = 1 if i <= 10 else 0
    starter_d = random.randint(0, 4) if is_new else 0
    total_d   = starter_d if is_new else random.randint(10, 2000)
    rating    = round(random.uniform(3.8, 5.0), 1)
    zone      = random.choice(ZONE_NAMES)
    vehicle   = random.choices(['motorcycle', 'car', 'bicycle'], weights=[0.75, 0.20, 0.05])[0]
    status    = random.choices(['online', 'offline', 'on_delivery'], weights=[0.3, 0.5, 0.2])[0]
    partners.append((
        pid, fake.name(), fake.phone_number(), vehicle,
        rating, status, zone, str(joined), total_d, is_new, starter_d,
    ))

cur.executemany("""
    INSERT INTO delivery_partners
    (partner_id,name,phone,vehicle_type,rating,status,home_area,joined_date,
     total_deliveries,is_new_dp,starter_deliveries)
    VALUES (?,?,?,?,?,?,?,?,?,?,?)
""", partners)
print(f"Inserted {len(partners)} delivery partners.")

# ── 2. Restaurants ────────────────────────────────────────────
restaurants = []
for i, (name, brand, area, cuisine, rating, prep) in enumerate(RESTAURANTS_DATA, 1):
    rid = f"REST-{i:06d}"
    lat, lng = ZONES[area]
    lat, lng = jitter(lat, lng, 0.5)
    addr = f"Jl. {fake.street_name()} No. {random.randint(1,200)}, {area}, Jakarta"
    restaurants.append((rid, name, brand, addr, area, cuisine, rating, prep, 1))

cur.executemany("""
    INSERT INTO restaurants
    (restaurant_id,name,brand,address,area,cuisine_type,rating,avg_prep_minutes,is_active)
    VALUES (?,?,?,?,?,?,?,?,?)
""", restaurants)
print(f"Inserted {len(restaurants)} restaurants.")

# ── 3. Customers ─────────────────────────────────────────────
customers = []
for i in range(1, 201):
    cid   = f"CUST-{i:06d}"
    zone  = random.choice(ZONE_NAMES)
    lat0, lng0 = ZONES[zone]
    lat, lng   = jitter(lat0, lng0, 1.5)
    joined     = fake.date_between(start_date='-3y', end_date='today')
    customers.append((
        cid, fake.name(), fake.phone_number(),
        f"Jl. {fake.street_name()} No. {random.randint(1,100)}, {zone}",
        zone, lat, lng, random.randint(0, 150), str(joined),
    ))

cur.executemany("""
    INSERT INTO customers
    (customer_id,name,phone,address,area,latitude,longitude,total_orders,joined_date)
    VALUES (?,?,?,?,?,?,?,?,?)
""", customers)
print(f"Inserted {len(customers)} customers.")

# ── 4. Orders ─────────────────────────────────────────────────
rest_lookup = {r[0]: r for r in restaurants}   # rid → row
rest_ids    = [r[0] for r in restaurants]
cust_ids    = [c[0] for c in customers]
partner_ids = [p[0] for p in partners]

STATUS_WEIGHTS = {
    'delivered':  0.72,
    'cancelled':  0.08,
    'accepted':   0.10,
    'picked_up':  0.05,
    'pending':    0.05,
}

orders = []
base_date = datetime(2025, 1, 1, 7, 0, 0)

for seq in range(1, 501):
    # Random timestamp within last 90 days
    order_time = base_date + timedelta(
        days=random.randint(0, 89),
        hours=random.randint(0, 16),
        minutes=random.randint(0, 59),
    )
    oid = order_id(order_time, seq)

    rid  = random.choice(rest_ids)
    cid  = random.choice(cust_ids)
    pid  = random.choice(partner_ids) if random.random() > 0.05 else None  # 5% unassigned

    rest_row    = rest_lookup[rid]
    cuisine     = rest_row[5]           # cuisine_type column
    prep_mins   = rest_row[7]           # avg_prep_minutes column

    items_summary, item_count = random_items(cuisine)
    order_value = random.randint(20_000, 250_000)
    pickup_km   = rand_distance(0.3, 5.0)
    drop_km     = rand_distance(0.5, 8.0)
    expected    = payout(order_value, pickup_km, drop_km)
    tip         = random.choices([0, 2_000, 5_000, 10_000], weights=[0.60, 0.20, 0.15, 0.05])[0]
    platform_fee= int(expected * 0.05)
    payment     = random.choices(PAYMENT_METHODS, weights=PAYMENT_WEIGHTS)[0]

    status = random.choices(
        list(STATUS_WEIGHTS.keys()), weights=list(STATUS_WEIGHTS.values())
    )[0]

    # Derive timestamps
    accepted_time  = None
    pickup_time_v  = None
    delivery_time  = None
    final_payout   = None
    cancel_reason  = None

    if status in ('accepted', 'picked_up', 'delivered', 'cancelled') and pid:
        accepted_time = fmt_dt(order_time + timedelta(minutes=random.randint(1, 4)))
    if status in ('picked_up', 'delivered'):
        pickup_time_v = fmt_dt(
            order_time + timedelta(minutes=prep_mins + random.randint(2, 10))
        )
    if status == 'delivered':
        delivery_time = fmt_dt(
            order_time + timedelta(
                minutes=prep_mins + random.randint(5, 15) + int(drop_km * 4)
            )
        )
        final_payout = expected + tip + random.choice([0, 0, 0, 1_000, -1_000])
    if status == 'cancelled':
        cancel_reason = random.choice(CANCEL_REASONS)
        final_payout  = 0

    orders.append((
        oid, pid, rid, cid, status,
        fmt_dt(order_time), accepted_time, pickup_time_v, delivery_time, cancel_reason,
        item_count, items_summary, order_value,
        expected, final_payout, tip, platform_fee,
        pickup_km, drop_km, payment, None,
    ))

cur.executemany("""
    INSERT INTO orders (
        order_id, partner_id, restaurant_id, customer_id, status,
        order_time, accepted_time, pickup_time, delivery_time, cancellation_reason,
        item_count, items_summary, order_value_idr,
        expected_payout_idr, final_payout_idr, tip_idr, platform_fee_idr,
        pickup_distance_km, drop_distance_km, payment_method, notes
    ) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)
""", orders)

con.commit()
con.close()

print(f"Inserted {len(orders)} orders.")
print(f"\nDatabase created at: {DB_PATH}")
print("\nSample order IDs:")
for o in orders[:5]:
    print(f"  {o[0]}  status={o[4]}  payout_expected=IDR {o[13]:,}  total_km={round(o[17]+o[18],2)}")
