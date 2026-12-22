import streamlit as st
import sqlite3
import hashlib
import secrets
import json
import random
from datetime import datetime, timedelta

# ------------------------------------------------------------
# SHOPSMART - beginner-friendly single-file Streamlit prototype
# ------------------------------------------------------------
st.set_page_config(page_title="ShopSmart", page_icon="🛍️", layout="wide")

DB_FILE = "shopsmart.db"
CATEGORIES = {
    "Fashion": {
        "emoji": "👗",
        "image": "https://images.unsplash.com/photo-1483985988355-763728e1935b?w=900",
        "sub": ["Clothing", "Footwear", "Bags", "Accessories"]
    },
    "Electronics": {
        "emoji": "🎧",
        "image": "https://images.unsplash.com/photo-1498049794561-f3c2f2f7f2f2?w=900",
        "sub": ["Mobiles", "Audio", "Computer Accessories", "Smart Devices"]
    },
    "Beauty & Personal Care": {
        "emoji": "🧴",
        "image": "https://images.unsplash.com/photo-1596462502278-27bfdc403348?w=900",
        "sub": ["Skincare", "Haircare", "Personal Care"]
    },
    "Home & Decor": {
        "emoji": "🏡",
        "image": "https://images.unsplash.com/photo-1616486338812-3dadae4b4ace?w=900",
        "sub": ["Kitchen", "Home Decor", "Lighting", "Storage"]
    },
    "Books & Stationery": {
        "emoji": "📚",
        "image": "https://images.unsplash.com/photo-1507842217343-583bb7270b66?w=900",
        "sub": ["Books", "Notebooks", "Study Supplies"]
    },
    "Sports & Fitness": {
        "emoji": "🏸",
        "image": "https://images.unsplash.com/photo-1518611012118-696072aa579a?w=900",
        "sub": ["Fitness", "Outdoor", "Sports Accessories"]
    },
    "Puja & Spiritual": {
        "emoji": "🪔",
        "image": "https://images.unsplash.com/photo-1604608672516-8c9f7f3e4c1d?w=900",
        "sub": ["Puja Essentials", "Prayer Decor", "Festive Items"]
    },
    "Gifts & Accessories": {
        "emoji": "🎁",
        "image": "https://images.unsplash.com/photo-1513201099705-a9746e1e201f?w=900",
        "sub": ["Gift Sets", "Jewellery", "Accessories"]
    },
}

FESTIVALS = {
    "Diwali": ["diyas", "rangoli", "lights", "puja", "festive decor", "gifts"],
    "Pongal": ["pongal pot", "sugarcane decor", "kolam", "puja", "traditional decor"],
    "Christmas": ["christmas tree", "ornaments", "wreath", "lights", "stockings", "gift hamper"],
    "Sankranti": ["kite", "traditional decor", "kolam", "festive clothing"],
    "Ugadi": ["puja", "traditional decor", "gift hamper", "festive clothing"],
    "Eid": ["festive clothing", "gifts", "home decor", "accessories"],
    "Weddings": ["jewellery", "clothing", "gifts", "home decor"],
    "Birthdays": ["gift hamper", "decorations", "accessories", "toys"],
}
SEASONS = {
    "Summer": ["water bottle", "sunglasses", "cotton clothing", "sun care", "travel"],
    "Winter": ["warm clothing", "blanket", "skincare", "heater", "mug"],
    "Monsoon": ["umbrella", "raincoat", "waterproof bag", "footwear", "rain care"],
}
PRICE_RANGES = ["Any budget", "Under ₹500", "₹500–₹1,000", "₹1,000–₹2,500", "₹2,500–₹5,000", "Above ₹5,000"]

# Image URLs are illustrative product photos. If a photo fails, the card still works.
PRODUCT_SEEDS = [
    ("Fashion", "Everyday cotton kurta", 799, "Clothing", "cotton, kurta, everyday, comfortable", "https://images.unsplash.com/photo-1583391733956-6c78276477e7?w=700"),
    ("Fashion", "Casual denim jacket", 1499, "Clothing", "denim, jacket, casual, outerwear", "https://images.unsplash.com/photo-1543076447-215ad9ba6923?w=700"),
    ("Fashion", "Classic running shoes", 1899, "Footwear", "shoes, running, sports, comfort", "https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=700"),
    ("Fashion", "Everyday tote bag", 499, "Bags", "bag, tote, everyday, college", "https://images.unsplash.com/photo-1590874103328-eac38a683ce7?w=700"),
    ("Fashion", "Minimal wrist watch", 1299, "Accessories", "watch, accessory, everyday", "https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=700"),
    ("Fashion", "Printed summer dress", 999, "Clothing", "dress, summer, printed, cotton", "https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=700"),
    ("Fashion", "Comfortable sandals", 699, "Footwear", "sandals, footwear, summer", "https://images.unsplash.com/photo-1543163521-1bf539c55dd2?w=700"),
    ("Fashion", "Travel backpack", 1199, "Bags", "backpack, travel, college, bag", "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=700"),
    ("Electronics", "Wireless headphones", 1799, "Audio", "audio, wireless, headphones, bluetooth", "https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=700"),
    ("Electronics", "Portable bluetooth speaker", 1299, "Audio", "audio, speaker, bluetooth, portable", "https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=700"),
    ("Electronics", "Wireless mouse", 599, "Computer Accessories", "computer, mouse, wireless, study", "https://images.unsplash.com/photo-1527814050087-3793815479db?w=700"),
    ("Electronics", "Mechanical keyboard", 2499, "Computer Accessories", "computer, keyboard, typing, gaming", "https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=700"),
    ("Electronics", "Smart fitness band", 1999, "Smart Devices", "fitness, smart, watch, health", "https://images.unsplash.com/photo-1575311373937-040b8e1fd5b6?w=700"),
    ("Electronics", "Desk study lamp", 899, "Smart Devices", "lamp, desk, study, lighting", "https://images.unsplash.com/photo-1507473885765-e6ed057f782c?w=700"),
    ("Electronics", "USB-C charging cable", 299, "Computer Accessories", "charging, cable, mobile, accessory", "https://images.unsplash.com/photo-1583863788434-e58a36330cf0?w=700"),
    ("Electronics", "Power bank 10000mAh", 1499, "Mobiles", "mobile, power bank, charging, travel", "https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?w=700"),
    ("Beauty & Personal Care", "Gentle face cleanser", 349, "Skincare", "skincare, cleanser, face, gentle", "https://images.unsplash.com/photo-1556229010-6c3f2c9ca5f8?w=700"),
    ("Beauty & Personal Care", "Daily moisturising cream", 499, "Skincare", "skincare, moisturiser, hydration", "https://images.unsplash.com/photo-1608248543803-ba4f8c70ae0b?w=700"),
    ("Beauty & Personal Care", "Sunscreen lotion", 599, "Skincare", "skincare, sunscreen, summer, sun care", "https://images.unsplash.com/photo-1556228720-195a672e8a03?w=700"),
    ("Beauty & Personal Care", "Hair care shampoo", 399, "Haircare", "haircare, shampoo, daily care", "https://images.unsplash.com/photo-1608248543803-ba4f8c70ae0b?w=700"),
    ("Beauty & Personal Care", "Comb and brush set", 249, "Personal Care", "personal care, hair, brush", "https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?w=700"),
    ("Beauty & Personal Care", "Lip care balm set", 299, "Personal Care", "personal care, lip care, skincare", "https://images.unsplash.com/photo-1586495777744-4413f21062fa?w=700"),
    ("Home & Decor", "Ceramic coffee mug set", 599, "Kitchen", "kitchen, mug, ceramic, home", "https://images.unsplash.com/photo-1514228742587-6b1558f 하?auto=format&w=700"),
    ("Home & Decor", "Decorative table vase", 799, "Home Decor", "home decor, vase, decorative", "https://images.unsplash.com/photo-1578500494198-246f612d3b3d?w=700"),
    ("Home & Decor", "Warm LED string lights", 399, "Lighting", "lights, home decor, festive, led", "https://images.unsplash.com/photo-1519608487953-e999c86e7455?w=700"),
    ("Home & Decor", "Storage organiser set", 699, "Storage", "storage, organiser, home, utility", "https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=700"),
    ("Home & Decor", "Cushion cover pair", 499, "Home Decor", "home decor, cushion, fabric", "https://images.unsplash.com/photo-1584100936595-c0654b55a2e2?w=700"),
    ("Home & Decor", "Kitchen lunch box", 449, "Kitchen", "kitchen, lunch, college, food", "https://images.unsplash.com/photo-1494390248081-4e521a5940db?w=700"),
    ("Books & Stationery", "Hardcover notebook set", 299, "Notebooks", "stationery, notebook, study, college", "https://images.unsplash.com/photo-1531346878377-a5be20888e57?w=700"),
    ("Books & Stationery", "Study planner", 249, "Study Supplies", "stationery, planner, study, productivity", "https://images.unsplash.com/photo-1455390582262-044cdead277a?w=700"),
    ("Books & Stationery", "Fiction novel", 399, "Books", "book, fiction, reading, novel", "https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=700"),
    ("Books & Stationery", "Colour marker set", 199, "Study Supplies", "stationery, art, markers, creative", "https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=700"),
    ("Books & Stationery", "Desk stationery kit", 349, "Study Supplies", "stationery, desk, study, college", "https://images.unsplash.com/photo-1455390582262-044cdead277a?w=700"),
    ("Sports & Fitness", "Yoga mat", 699, "Fitness", "fitness, yoga, exercise, mat", "https://images.unsplash.com/photo-1592432678016-e910b452f9a2?w=700"),
    ("Sports & Fitness", "Reusable water bottle", 399, "Sports Accessories", "sports, bottle, travel, summer", "https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=700"),
    ("Sports & Fitness", "Skipping rope", 249, "Fitness", "fitness, cardio, skipping, exercise", "https://images.unsplash.com/photo-1517836357463-d25dfeac3438?w=700"),
    ("Sports & Fitness", "Badminton racket", 999, "Outdoor", "sports, badminton, outdoor", "https://images.unsplash.com/photo-1626224583764-f87db24ac4ea?w=700"),
    ("Sports & Fitness", "Resistance bands", 499, "Fitness", "fitness, exercise, resistance, workout", "https://images.unsplash.com/photo-1598289431512-b97b0917affc?w=700"),
    ("Puja & Spiritual", "Brass diya pair", 399, "Puja Essentials", "diya, puja, brass, diwali, festival", "https://images.unsplash.com/photo-1604608672516-8c9f7f3e4c1d?w=700"),
    ("Puja & Spiritual", "Decorative puja thali", 699, "Puja Essentials", "puja, thali, festive, prayer", "https://images.unsplash.com/photo-1606293926075-69a00db37334?w=700"),
    ("Puja & Spiritual", "Kolam and rangoli stencil", 199, "Festive Items", "kolam, rangoli, pongal, sankranti, diwali", "https://images.unsplash.com/photo-1604608672516-8c9f7f3e4c1d?w=700"),
    ("Puja & Spiritual", "Pongal clay pot", 499, "Festive Items", "pongal, pot, festival, traditional", "https://images.unsplash.com/photo-1603006905003-be475563bc59?w=700"),
    ("Puja & Spiritual", "Prayer bell", 299, "Prayer Decor", "prayer, bell, puja, spiritual", "https://images.unsplash.com/photo-1606293926075-69a00db37334?w=700"),
    ("Puja & Spiritual", "Festive toran", 349, "Prayer Decor", "toran, festive, decor, diwali", "https://images.unsplash.com/photo-1604608672516-8c9f7f3e4c1d?w=700"),
    ("Gifts & Accessories", "Gift hamper box", 899, "Gift Sets", "gift, hamper, birthday, celebration", "https://images.unsplash.com/photo-1513201099705-a9746e1e201f?w=700"),
    ("Gifts & Accessories", "Minimal pendant necklace", 599, "Jewellery", "jewellery, necklace, accessory, gift", "https://images.unsplash.com/photo-1611652022419-a9419f74343d?w=700"),
    ("Gifts & Accessories", "Greeting card set", 149, "Gift Sets", "gift, greeting, birthday, celebration", "https://images.unsplash.com/photo-1513883049090-d0b7439799bf?w=700"),
    ("Gifts & Accessories", "Decorative photo frame", 499, "Accessories", "gift, photo frame, home decor", "https://images.unsplash.com/photo-1513519245088-0e12902e5a38?w=700"),
]

# Add festival and seasonal products so collections are not clothing-only.
SPECIAL_SEEDS = [
    ("Christmas", "Mini Christmas tree", 899, "Home & Decor", "christmas tree, christmas, decor, festive", "https://images.unsplash.com/photo-1512389142860-9c449e58a543?w=700"),
    ("Christmas", "Christmas ornament set", 399, "Gifts & Accessories", "ornaments, christmas, decor, festive", "https://images.unsplash.com/photo-1543589077-47d81606c1bf?w=700"),
    ("Christmas", "Festive wreath", 599, "Home & Decor", "wreath, christmas, door decor", "https://images.unsplash.com/photo-1512389142860-9c449e58a543?w=700"),
    ("Christmas", "Christmas stockings", 299, "Gifts & Accessories", "stockings, christmas, gifts", "https://images.unsplash.com/photo-1543589077-47d81606c1bf?w=700"),
    ("Pongal", "Decorated Pongal pot", 549, "Puja & Spiritual", "pongal pot, pongal, traditional, festival", "https://images.unsplash.com/photo-1603006905003-be475563bc59?w=700"),
    ("Pongal", "Sugarcane decor pair", 299, "Puja & Spiritual", "sugarcane decor, pongal, festival", "https://images.unsplash.com/photo-1604608672516-8c9f7f3e4c1d?w=700"),
    ("Pongal", "Traditional kolam kit", 249, "Puja & Spiritual", "kolam, pongal, rangoli, traditional", "https://images.unsplash.com/photo-1604608672516-8c9f7f3e4c1d?w=700"),
    ("Diwali", "Decorative lantern", 699, "Home & Decor", "lantern, diwali, lights, decor", "https://images.unsplash.com/photo-1519608487953-e999c86e7455?w=700"),
    ("Diwali", "Rangoli colour kit", 199, "Puja & Spiritual", "rangoli, diwali, colours, festive", "https://images.unsplash.com/photo-1604608672516-8c9f7f3e4c1d?w=700"),
    ("Diwali", "Diwali gift hamper", 999, "Gifts & Accessories", "gift hamper, diwali, celebration", "https://images.unsplash.com/photo-1513201099705-a9746e1e201f?w=700"),
    ("Summer", "Insulated water flask", 799, "Sports & Fitness", "summer, water bottle, travel", "https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=700"),
    ("Summer", "UV protection sunglasses", 699, "Fashion", "summer, sunglasses, accessories", "https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=700"),
    ("Winter", "Soft fleece blanket", 1299, "Home & Decor", "winter, blanket, home", "https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?w=700"),
    ("Winter", "Knitted winter scarf", 499, "Fashion", "winter, scarf, clothing", "https://images.unsplash.com/photo-1520903920243-00d872a2d1c9?w=700"),
    ("Monsoon", "Foldable umbrella", 399, "Fashion", "monsoon, umbrella, rain", "https://images.unsplash.com/photo-1534274988757-a28bf1a57c17?w=700"),
    ("Monsoon", "Water-resistant backpack cover", 349, "Fashion", "monsoon, waterproof, backpack", "https://images.unsplash.com/photo-1553062407-98eeb64c6a62?w=700"),
]

def make_products():
    products = []
    pid = 1
    for cat, name, price, sub, tags, img in PRODUCT_SEEDS:
        products.append({
            "id": pid, "name": name, "category": cat, "subcategory": sub,
            "price": price, "rating": round(random.uniform(3.8, 4.9), 1),
            "reviews": random.randint(12, 850), "orders": random.randint(30, 1800),
            "views": random.randint(100, 5000), "likes": random.randint(10, 700),
            "description": f"{name} selected for everyday use. Explore its features, compare prices and read customer feedback before choosing.",
            "tags": tags.lower(), "image": img, "festival": "", "season": ""
        })
        pid += 1
    for occasion, name, price, cat, tags, img in SPECIAL_SEEDS:
        season = occasion if occasion in SEASONS else ""
        festival = occasion if occasion in FESTIVALS else ""
        products.append({
            "id": pid, "name": name, "category": cat, "subcategory": occasion,
            "price": price, "rating": round(random.uniform(3.9, 4.9), 1),
            "reviews": random.randint(8, 500), "orders": random.randint(20, 1300),
            "views": random.randint(100, 4000), "likes": random.randint(10, 500),
            "description": f"{name} for {occasion.lower()} shopping. A useful option for decorating, gifting or seasonal needs.",
            "tags": tags.lower(), "image": img, "festival": festival, "season": season
        })
        pid += 1
    # Create more catalogue entries from category templates to reach 80+ products.
    extras = [
        ("Fashion", "Everyday scarf", 299, "Accessories", "scarf, fashion, everyday"),
        ("Fashion", "Classic wallet", 399, "Accessories", "wallet, accessory, gift"),
        ("Electronics", "Laptop stand", 799, "Computer Accessories", "computer, laptop, desk, study"),
        ("Electronics", "Phone stand", 249, "Mobiles", "mobile, stand, desk"),
        ("Electronics", "Webcam cover set", 149, "Computer Accessories", "computer, privacy, accessory"),
        ("Beauty & Personal Care", "Hand care lotion", 299, "Personal Care", "personal care, lotion"),
        ("Beauty & Personal Care", "Hair oil", 349, "Haircare", "haircare, oil"),
        ("Home & Decor", "Ceramic planter", 499, "Home Decor", "home decor, planter, plant"),
        ("Home & Decor", "Wall art print", 599, "Home Decor", "home decor, wall art"),
        ("Home & Decor", "Cotton bedsheet", 1199, "Home Decor", "home, bedsheet, cotton"),
        ("Books & Stationery", "Sticky notes pack", 99, "Study Supplies", "stationery, study, notes"),
        ("Books & Stationery", "Pen set", 149, "Study Supplies", "stationery, pen, study"),
        ("Sports & Fitness", "Gym gloves", 399, "Fitness", "fitness, gym, gloves"),
        ("Sports & Fitness", "Sports duffel bag", 899, "Sports Accessories", "sports, bag, travel"),
        ("Puja & Spiritual", "Incense holder", 249, "Puja Essentials", "puja, incense, prayer"),
        ("Puja & Spiritual", "Decorative pooja mat", 399, "Prayer Decor", "puja, mat, decor"),
        ("Gifts & Accessories", "Personalised-style journal", 349, "Gift Sets", "gift, journal, stationery"),
        ("Gifts & Accessories", "Gift wrapping set", 199, "Gift Sets", "gift, wrapping, celebration"),
        ("Fashion", "Cotton t-shirt", 499, "Clothing", "cotton, t-shirt, casual"),
        ("Electronics", "Bluetooth keyboard", 999, "Computer Accessories", "computer, keyboard, bluetooth"),
        ("Home & Decor", "LED night lamp", 499, "Lighting", "home, light, lamp"),
        ("Books & Stationery", "Exam revision cards", 199, "Study Supplies", "study, exam, stationery"),
    ]
    base_images = [x[5] for x in PRODUCT_SEEDS]
    for j, item in enumerate(extras):
        cat, name, price, sub, tags = item
        products.append({
            "id": pid, "name": name, "category": cat, "subcategory": sub,
            "price": price, "rating": round(random.uniform(3.8, 4.9), 1),
            "reviews": random.randint(10, 600), "orders": random.randint(25, 1500),
            "views": random.randint(100, 3500), "likes": random.randint(5, 400),
            "description": f"{name} designed for practical everyday use. Check its product details and customer feedback.",
            "tags": tags.lower(), "image": base_images[j % len(base_images)],
            "festival": "", "season": ""
        })
        pid += 1
    return products

PRODUCTS = make_products()

def connect():
    return sqlite3.connect(DB_FILE, check_same_thread=False)

def init_db():
    with connect() as con:
        con.execute("""CREATE TABLE IF NOT EXISTS users(
            id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT UNIQUE, password_hash TEXT,
            location TEXT, language TEXT, interests TEXT DEFAULT '[]',
            budget TEXT DEFAULT 'Any budget', created_at TEXT)""")
        con.execute("""CREATE TABLE IF NOT EXISTS activity(
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, product_id INTEGER,
            action TEXT, created_at TEXT)""")
        con.execute("""CREATE TABLE IF NOT EXISTS reviews(
            id INTEGER PRIMARY KEY AUTOINCREMENT, user_id INTEGER, product_id INTEGER,
            rating INTEGER, review TEXT, created_at TEXT)""")
        con.execute("""CREATE TABLE IF NOT EXISTS sessions(
            token_hash TEXT PRIMARY KEY, user_id INTEGER, expires_at TEXT)""")
        # Upgrade an older ShopSmart database without deleting existing accounts.
        columns = {row[1] for row in con.execute("PRAGMA table_info(users)").fetchall()}
        migrations = {
            "location": "TEXT DEFAULT ''",
            "language": "TEXT DEFAULT 'English'",
            "interests": "TEXT DEFAULT '[]'",
            "budget": "TEXT DEFAULT 'Any budget'",
            "created_at": "TEXT"
        }
        for column, definition in migrations.items():
            if column not in columns:
                con.execute(f"ALTER TABLE users ADD COLUMN {column} {definition}")
        con.commit()

def hash_password(password):
    salt = secrets.token_hex(16)
    digest = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120000).hex()
    return salt + "$" + digest

def verify_password(password, stored):
    try:
        salt, digest = stored.split("$", 1)
        check = hashlib.pbkdf2_hmac("sha256", password.encode(), salt.encode(), 120000).hex()
        return secrets.compare_digest(check, digest)
    except Exception:
        return False

def log_action(user_id, product_id, action):
    if not user_id:
        return
    with connect() as con:
        con.execute("INSERT INTO activity(user_id, product_id, action, created_at) VALUES(?,?,?,?)",
                    (user_id, product_id, action, datetime.now().isoformat()))
        con.commit()

def get_user(user_id):
    with connect() as con:
        row = con.execute("SELECT id,email,location,language,interests,budget FROM users WHERE id=?",
                          (user_id,)).fetchone()
    if not row:
        return None
    return {"id": row[0], "email": row[1], "location": row[2], "language": row[3],
            "interests": json.loads(row[4] or "[]"), "budget": row[5] or "Any budget"}

def create_session(user_id):
    token = secrets.token_urlsafe(32)
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    expiry = (datetime.now() + timedelta(days=30)).isoformat()
    with connect() as con:
        con.execute("INSERT OR REPLACE INTO sessions(token_hash,user_id,expires_at) VALUES(?,?,?)",
                    (token_hash, user_id, expiry))
        con.commit()
    st.query_params["session"] = token

def restore_session():
    token = st.query_params.get("session")
    if not token:
        return None
    token_hash = hashlib.sha256(token.encode()).hexdigest()
    with connect() as con:
        row = con.execute("SELECT user_id,expires_at FROM sessions WHERE token_hash=?", (token_hash,)).fetchone()
    if row and datetime.fromisoformat(row[1]) > datetime.now():
        return get_user(row[0])
    return None

def logout():
    token = st.query_params.get("session")
    if token:
        token_hash = hashlib.sha256(token.encode()).hexdigest()
        with connect() as con:
            con.execute("DELETE FROM sessions WHERE token_hash=?", (token_hash,))
            con.commit()
    st.query_params.clear()
    for key in ["user", "guest", "page"]:
        st.session_state.pop(key, None)
    st.rerun()

def price_ok(price, budget):
    if not budget or budget == "Any budget":
        return True
    if budget == "Under ₹500": return price < 500
    if budget == "₹500–₹1,000": return 500 <= price <= 1000
    if budget == "₹1,000–₹2,500": return 1000 < price <= 2500
    if budget == "₹2,500–₹5,000": return 2500 < price <= 5000
    if budget == "Above ₹5,000": return price > 5000
    return True

def product_score(p, interests=None, liked_tags=None):
    interests = interests or []
    liked_tags = liked_tags or []
    score = 0.0
    if p["category"] in interests:
        score += 5
    tags = set(p["tags"].replace(",", " ").split())
    for tag in liked_tags:
        if tag in tags:
            score += 2.5
    score += p["rating"] * 0.7
    score += min(p["reviews"], 500) / 250
    score += min(p["orders"], 1500) / 500
    return score

def get_user_activity(user_id):
    if not user_id:
        return [], [], []
    with connect() as con:
        rows = con.execute("SELECT product_id,action FROM activity WHERE user_id=? ORDER BY id DESC",
                           (user_id,)).fetchall()
        review_rows = con.execute("SELECT product_id,rating FROM reviews WHERE user_id=?", (user_id,)).fetchall()
    viewed = [r[0] for r in rows if r[1] in ("view", "search")]
    liked = [r[0] for r in rows if r[1] == "like"]
    rated = [r[0] for r in review_rows if r[1] >= 4]
    return viewed, liked, rated

def recommend(user, limit=8):
    interests = user["interests"] if user else []
    budget = user["budget"] if user else "Any budget"
    viewed, liked, rated = get_user_activity(user["id"]) if user else ([], [], [])
    interacted = set(viewed + liked + rated)
    liked_tags = []
    for p in PRODUCTS:
        if p["id"] in set(liked + rated):
            liked_tags.extend(p["tags"].replace(",", " ").split())
    # Content-based: similar categories/tags to liked or highly rated products.
    content = []
    for p in PRODUCTS:
        if p["id"] in interacted or not price_ok(p["price"], budget):
            continue
        content.append((product_score(p, interests, liked_tags), p))
    content.sort(key=lambda x: x[0], reverse=True)
    content_results = [p for _, p in content]
    # Collaborative demo: similar shoppers are represented by seeded demo profiles.
    # In a real deployment, this would be learned from actual user interactions.
    collaborative_ids = set()
    if liked or rated:
        seed = (liked + rated)[0]
        seed_product = next((p for p in PRODUCTS if p["id"] == seed), None)
        if seed_product:
            collaborative_ids = {p["id"] for p in PRODUCTS
                                 if p["category"] == seed_product["category"] and p["id"] not in interacted}
    collab = [p for p in PRODUCTS if p["id"] in collaborative_ids and price_ok(p["price"], budget)]
    # Hybrid: merge content, collaborative and popularity scores.
    combined = []
    for p in PRODUCTS:
        if p["id"] in interacted or not price_ok(p["price"], budget):
            continue
        score = product_score(p, interests, liked_tags)
        if p in collab:
            score += 3
        score += p["views"] / 1500
        combined.append((score, p))
    combined.sort(key=lambda x: x[0], reverse=True)
    hybrid = [p for _, p in combined]
    return content_results[:limit], collab[:limit], hybrid[:limit]

def product_card(p, user_id=None, key_prefix="p"):
    with st.container(border=True):
        st.image(p["image"], use_container_width=True)
        st.markdown(f"**{p['name']}**")
        st.caption(f"{p['category']} · {p['subcategory']}")
        st.markdown(f"### ₹{p['price']:,}")
        st.caption(f"⭐ {p['rating']}/5 · {p['reviews']} reviews · {p['orders']:,} demo orders")
        st.write(p["description"])
        if st.button("View product", key=f"{key_prefix}_view_{p['id']}", use_container_width=True):
            st.session_state["selected_product"] = p["id"]
            log_action(user_id, p["id"], "view")
            st.session_state["page"] = "Product details"
            st.rerun()
        c1, c2 = st.columns(2)
        if c1.button("♡ Like", key=f"{key_prefix}_like_{p['id']}", use_container_width=True):
            log_action(user_id, p["id"], "like")
            st.toast("Added to your interests!")
        if c2.button("♡ Wishlist", key=f"{key_prefix}_wish_{p['id']}", use_container_width=True):
            if user_id:
                log_action(user_id, p["id"], "wishlist")
                st.toast("Saved to your activity!")
            else:
                st.info("Create an account to save a wishlist across visits.")

def show_products(items, user_id=None, prefix="grid", columns=4):
    if not items:
        st.info("No products match those choices. Try another category or price range.")
        return
    cols = st.columns(columns)
    for i, p in enumerate(items):
        with cols[i % columns]:
            product_card(p, user_id, f"{prefix}_{i}")

def save_interests(user_id, interests, budget):
    with connect() as con:
        con.execute("UPDATE users SET interests=?,budget=? WHERE id=?",
                    (json.dumps(interests), budget, user_id))
        con.commit()

def account_screen():
    st.markdown("<div class='hero'><h1>Welcome to ShopSmart 🛍️</h1><p>Discover products in the way that works for you.</p></div>", unsafe_allow_html=True)
    tab1, tab2 = st.tabs(["Login", "Create account"])
    with tab1:
        st.subheader("Welcome back")
        email = st.text_input("Email / username", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")
        if st.button("Login", type="primary", key="login_btn"):
            with connect() as con:
                row = con.execute("SELECT id,password_hash FROM users WHERE email=?", (email.strip().lower(),)).fetchone()
            if row and verify_password(password, row[1]):
                create_session(row[0])
                st.session_state["user"] = get_user(row[0])
                st.session_state["new_user_session"] = False
                st.rerun()
            else:
                st.error("Login details not recognised. Check them or create a demo account.")
    with tab2:
        st.subheader("Create your ShopSmart account")
        new_email = st.text_input("Email / username (a demo username is fine)", key="signup_email")
        new_password = st.text_input("Create a password", type="password", key="signup_password")
        location = st.text_input("Your city / region", placeholder="e.g. Vizianagaram")
        language = st.selectbox("Preferred language", ["English", "తెలుగు", "हिन्दी", "தமிழ்", "ಕನ್ನಡ"])
        st.caption("This local prototype does not send emails or verify an email address. Use a demo username and a password you do not use elsewhere.")
        if st.button("Create account", type="primary", key="signup_btn"):
            if not new_email.strip() or len(new_password) < 4:
                st.error("Enter a username and a password with at least 4 characters.")
            else:
                try:
                    with connect() as con:
                        cur = con.execute("INSERT INTO users(email,password_hash,location,language,interests,budget,created_at) VALUES(?,?,?,?,?,?,?)",
                            (new_email.strip().lower(), hash_password(new_password), location.strip(), language, "[]", "Any budget", datetime.now().isoformat()))
                        uid = cur.lastrowid
                        con.commit()
                    create_session(uid)
                    st.session_state["user"] = get_user(uid)
                    st.session_state["needs_onboarding"] = False
                    st.session_state["new_user_session"] = True
                    st.rerun()
                except sqlite3.IntegrityError:
                    st.error("That username already exists. Please log in instead.")
    st.divider()
    if st.button("Continue as Guest", use_container_width=True):
        st.session_state["guest"] = True
        st.session_state["user"] = {"id": None, "email": "Guest", "location": "", "language": "English", "interests": [], "budget": "Any budget"}
        st.session_state["needs_onboarding"] = False
        st.session_state["new_user_session"] = True
        st.rerun()

def onboarding(user):
    st.title("Let's personalise your shopping ✨")
    st.write("Choose at least three interests. You can change them later.")
    selected = st.multiselect("Choose your shopping categories", list(CATEGORIES.keys()),
                              default=user.get("interests", []))
    purposes = st.multiselect("What are you shopping for?", [
        "Everyday essentials", "Personal care", "College / work", "Home requirements",
        "Gifts & special occasions", "Festival shopping"
    ])
    festivals = st.multiselect("Any occasions you want to explore?", list(FESTIVALS.keys()))
    budget = st.selectbox("Preferred price range", PRICE_RANGES, index=PRICE_RANGES.index(user.get("budget", "Any budget")) if user.get("budget", "Any budget") in PRICE_RANGES else 0)
    if st.button("Save my preferences", type="primary"):
        if len(selected) < 3:
            st.warning("Please select at least three categories, or choose Skip for now.")
        else:
            user["interests"] = selected
            user["budget"] = budget
            if user["id"]:
                save_interests(user["id"], selected, budget)
            st.session_state["onboarding_purposes"] = purposes
            st.session_state["onboarding_festivals"] = festivals
            st.session_state["needs_onboarding"] = False
            st.session_state["new_user_session"] = False
            st.session_state["user"] = user
            st.rerun()
    if st.button("Skip for now"):
        st.session_state["needs_onboarding"] = False
        st.rerun()

def category_page(user):
    st.title("Explore categories")
    st.write("Choose a category to browse its products.")
    for row_start in range(0, len(CATEGORIES), 4):
        cols = st.columns(4)
        names = list(CATEGORIES.keys())[row_start:row_start+4]
        for col, name in zip(cols, names):
            with col:
                st.image(CATEGORIES[name]["image"], use_container_width=True)
                if st.button(f"{CATEGORIES[name]['emoji']} {name}", key=f"cat_{name}", use_container_width=True):
                    st.session_state["chosen_category"] = name
                    st.session_state["page"] = "Category products"
                    st.rerun()

def product_detail(user):
    pid = st.session_state.get("selected_product")
    p = next((x for x in PRODUCTS if x["id"] == pid), None)
    if not p:
        st.info("Choose a product to see its details.")
        return
    left, right = st.columns([1, 1.2])
    with left:
        st.image(p["image"], use_container_width=True)
    with right:
        st.title(p["name"])
        st.subheader(f"₹{p['price']:,}")
        st.write(f"**Category:** {p['category']} / {p['subcategory']}")
        st.write(f"**Rating:** ⭐ {p['rating']}/5 from {p['reviews']} sample reviews")
        st.write(p["description"])
        st.write("**Features / tags:** " + p["tags"])
        st.caption("Ratings, order counts and reviews in this prototype are sample demonstration data, not live marketplace statistics.")
        if st.button("Add to wishlist"):
            log_action(user["id"], p["id"], "wishlist")
            st.success("Saved in your account activity.")
    st.divider()
    st.subheader("You may also like")
    similar = [x for x in PRODUCTS if x["id"] != p["id"] and (x["category"] == p["category"] or any(t in x["tags"] for t in p["tags"].split(", ")))]
    show_products(similar[:4], user["id"], "similar")

def seasonal_page(user):
    st.title("Seasonal & festival collections")
    st.write("Discover more than clothing: decor, puja essentials, gifts, accessories and practical seasonal products.")
    season_tab, festival_tab = st.tabs(["Shop by season", "Shop by festival / occasion"])
    with season_tab:
        for season, words in SEASONS.items():
            st.subheader(f"☀️ {season}")
            items = [p for p in PRODUCTS if p["season"] == season or any(w in p["tags"] for w in words)]
            show_products(items[:4], user["id"], f"season_{season}", 4)
    with festival_tab:
        for festival in FESTIVALS:
            st.subheader(f"🎉 {festival}")
            items = [p for p in PRODUCTS if p["festival"] == festival or any(w in p["tags"] for w in FESTIVALS[festival])]
            if not items:
                items = [p for p in PRODUCTS if p["category"] in ("Puja & Spiritual", "Gifts & Accessories", "Home & Decor")]
            show_products(items[:4], user["id"], f"fest_{festival}", 4)

def profile_page(user):
    st.title("My profile")
    st.write(f"**Account:** {user['email']}")
    st.write(f"**Location:** {user['location'] or 'Not added'}")
    st.write(f"**Language:** {user['language']}")
    st.write(f"**Interests:** {', '.join(user['interests']) if user['interests'] else 'Not selected'}")
    with st.form("edit_profile"):
        location = st.text_input("Update location", value=user["location"])
        language = st.selectbox("Preferred language", ["English", "తెలుగు", "हिन्दी", "தமிழ்", "ಕನ್ನಡ"],
                                index=["English", "తెలుగు", "हिन्दी", "தமிழ்", "ಕನ್ನಡ"].index(user["language"]) if user["language"] in ["English", "తెలుగు", "हिन्दी", "தமிழ்", "ಕನ್ನಡ"] else 0)
        interests = st.multiselect("Your interests", list(CATEGORIES.keys()), default=user["interests"])
        budget = st.selectbox("Price range", PRICE_RANGES, index=PRICE_RANGES.index(user["budget"]) if user["budget"] in PRICE_RANGES else 0)
        if st.form_submit_button("Save profile"):
            if user["id"]:
                with connect() as con:
                    con.execute("UPDATE users SET location=?,language=?,interests=?,budget=? WHERE id=?",
                                (location, language, json.dumps(interests), budget, user["id"]))
                    con.commit()
            user.update({"location": location, "language": language, "interests": interests, "budget": budget})
            st.session_state["user"] = user
            st.success("Profile updated.")
    st.subheader("Your recent activity")
    if user["id"]:
        with connect() as con:
            rows = con.execute("SELECT product_id,action,created_at FROM activity WHERE user_id=? ORDER BY id DESC LIMIT 12",
                               (user["id"],)).fetchall()
        if rows:
            for pid, action, when in rows:
                p = next((x for x in PRODUCTS if x["id"] == pid), None)
                if p:
                    st.write(f"• {action.title()} — {p['name']} ({when[:10]})")
        else:
            st.caption("Your browsing and wishlist activity will appear here.")
    else:
        st.caption("Guest activity is temporary and is not saved across visits.")

def assistant_page(user):
    st.title("ShopSmart shopping assistant 🤖")
    st.write("Tell the assistant what you need. This demo uses guided matching rules and does not call an external AI service.")
    need = st.text_input("What are you looking for?", placeholder="e.g. something for college, a gift, or summer")
    budget = st.selectbox("Your budget", PRICE_RANGES, key="assistant_budget")
    category = st.selectbox("Category (optional)", ["Any category"] + list(CATEGORIES.keys()))
    if st.button("Find matching products", type="primary"):
        words = need.lower().split()
        matches = []
        for p in PRODUCTS:
            if not price_ok(p["price"], budget):
                continue
            if category != "Any category" and p["category"] != category:
                continue
            haystack = (p["name"] + " " + p["description"] + " " + p["tags"] + " " + p["category"]).lower()
            word_match = sum(1 for w in words if len(w) > 2 and w in haystack)
            interest_match = 2 if user and p["category"] in user["interests"] else 0
            matches.append((word_match + interest_match + p["rating"]/5, p))
        matches.sort(key=lambda x: x[0], reverse=True)
        st.subheader("Products that may match your request")
        show_products([p for score, p in matches[:8]], user["id"], "assistant")

def main():
    init_db()
    st.markdown("""
    <style>
    .stApp {background: linear-gradient(180deg,#fbf8ff 0%,#ffffff 48%,#fff9fc 100%);}
    .block-container {padding-top:1.5rem; max-width:1450px;}
    .hero {background:linear-gradient(120deg,#6d4acb,#a46be8,#ed8ac2);padding:2.2rem;border-radius:22px;color:white;margin-bottom:1rem;}
    .hero h1 {color:white;font-size:2.5rem;margin-bottom:.25rem;}
    .hero p {color:#fff;font-size:1.1rem;}
    [data-testid="stMetric"] {background:#fff;border:1px solid #eee3ff;padding:12px;border-radius:14px;}
    </style>
    """, unsafe_allow_html=True)

    if "user" not in st.session_state:
        restored = restore_session()
        if restored:
            st.session_state["user"] = restored
        elif st.session_state.get("guest"):
            pass
    user = st.session_state.get("user")

    if not user:
        account_screen()
        return

    if st.session_state.get("needs_onboarding"):
        onboarding(user)
        return

    # Refresh account data from SQLite so saved preferences stay current.
    if user["id"]:
        user = get_user(user["id"])
        st.session_state["user"] = user

    st.markdown(f"<div class='hero'><h1>ShopSmart 🛍️</h1><p>Discover better. Explore smarter. Find what you need.</p></div>", unsafe_allow_html=True)
    top1, top2, top3 = st.columns([3, 1, 1])
    with top1:
        st.caption(f"Hello, {user['email']} · {user['location'] or 'Location not set'} · {user['language']}")
    with top2:
        if st.button("🤖 Assistant", use_container_width=True):
            st.session_state["page"] = "AI Assistant"
            st.rerun()
    with top3:
        if st.button("Log out", use_container_width=True):
            logout()

    pages = ["Home", "Categories", "Category products", "Product details", "For You", "Discover More", "Trending & Best Sellers",
             "Seasonal & Festivals", "Wishlist", "My Profile", "AI Assistant"]
    if user["id"] is None:
        pages = ["Home", "Categories", "Category products", "Product details", "For You", "Discover More", "Trending & Best Sellers",
                 "Seasonal & Festivals", "AI Assistant"]
    if "page" not in st.session_state:
        st.session_state["page"] = "Home"
    page = st.radio("Navigate", pages, horizontal=True, index=pages.index(st.session_state["page"]) if st.session_state["page"] in pages else 0)
    st.session_state["page"] = page

    if page == "Home":
        if not user["interests"]:
            st.info("Choose your interests to get more relevant recommendations.")
            if st.button("Choose my interests"):
                st.session_state["needs_onboarding"] = True
                st.rerun()
        st.subheader("Explore ShopSmart")
        if st.session_state.get("new_user_session", user["id"] is None):
            st.markdown("### Choose how you want to shop")
            a, b, c = st.columns(3)
            with a:
                st.image("https://images.unsplash.com/photo-1483985988355-763728e1935b?w=900", use_container_width=True)
                st.markdown("**01 · Explore freely**")
                if st.button("Explore random products", key="new_random", use_container_width=True):
                    st.session_state["random_discover"] = True
                    st.session_state["page"] = "Discover More"
                    st.rerun()
                if st.button("Browse categories", key="new_explore", use_container_width=True):
                    st.session_state["page"] = "Categories"
                    st.rerun()
            with b:
                st.image("https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=900", use_container_width=True)
                st.markdown("**02 · Most sold & trending**")
                if st.button("See trending products", key="new_trending", use_container_width=True):
                    st.session_state["page"] = "Trending & Best Sellers"
                    st.rerun()
            with c:
                st.image("https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=900", use_container_width=True)
                st.markdown("**03 · Shop by my interests**")
                if st.button("Select interests", key="new_interest", use_container_width=True):
                    st.session_state["needs_onboarding"] = True
                    st.rerun()
        else:
            st.markdown("### Continue exploring")
            st.caption("Your three discovery choices are available in the navigation and recommendations below.")
            a, b, c = st.columns(3)
            with a:
                if st.button("🧭 Explore categories", use_container_width=True):
                    st.session_state["page"] = "Categories"; st.rerun()
            with b:
                if st.button("🔥 Trending & best sellers", use_container_width=True):
                    st.session_state["page"] = "Trending & Best Sellers"; st.rerun()
            with c:
                if st.button("🎯 Update my interests", use_container_width=True):
                    st.session_state["needs_onboarding"] = True; st.rerun()
        st.subheader("Popular products")
        show_products(sorted(PRODUCTS, key=lambda x: x["orders"], reverse=True)[:8], user["id"], "home_popular")
        st.subheader("Recommended based on your interests")
        content, collab, hybrid = recommend(user, 8)
        show_products(hybrid[:8], user["id"], "home_recommended")
        st.subheader("Seasonal and festival picks")
        seasonal = [p for p in PRODUCTS if p["festival"] or p["season"]]
        show_products(seasonal[:4], user["id"], "home_seasonal")

    elif page == "Categories":
        category_page(user)
    elif page == "Category products":
        cat = st.session_state.get("chosen_category")
        st.title(cat)
        show_products([p for p in PRODUCTS if p["category"] == cat], user["id"], f"catproducts_{cat}")
    elif page == "Product details":
        product_detail(user)
    elif page == "For You":
        st.title("Recommendations for you")
        content, collab, hybrid = recommend(user, 10)
        t1, t2, t3 = st.tabs(["Content-based", "User-based (collaborative)", "Hybrid"])
        with t1:
            st.caption("Products matched using your selected categories and features/tags of products you liked or rated.")
            show_products(content, user["id"], "content")
        with t2:
            st.caption("Prototype collaborative suggestions use similar-category interactions as demo behaviour. A real version needs a larger real-user interaction dataset.")
            show_products(collab, user["id"], "collab")
        with t3:
            st.caption("Combines interests, product features, ratings, order counts and demo collaborative signals.")
            show_products(hybrid, user["id"], "hybrid")
        st.info("Cold-start handling: new users start with interests and popularity signals; new products can be matched from their category and tags even before they receive ratings.")
    elif page == "Discover More":
        st.title("Discover more products")
        search = st.text_input("Search products", placeholder="Search by product, category or feature")
        c1, c2 = st.columns(2)
        category = c1.selectbox("Category", ["All"] + list(CATEGORIES.keys()))
        budget = c2.selectbox("Price range", PRICE_RANGES)
        results = PRODUCTS[:]
        if st.session_state.pop("random_discover", False):
            random.shuffle(results)
        if search:
            for word in search.lower().split():
                results = [p for p in results if word in (p["name"] + " " + p["category"] + " " + p["tags"]).lower()]
            if user["id"]:
                for p in results: log_action(user["id"], p["id"], "search")
        if category != "All":
            results = [p for p in results if p["category"] == category]
        results = [p for p in results if price_ok(p["price"], budget)]
        show_products(results, user["id"], "discover")
    elif page == "Trending & Best Sellers":
        st.title("Trending & best sellers")
        st.caption("Popularity is demonstrated using sample views, likes and order counts.")
        t1, t2, t3 = st.tabs(["Most ordered", "Trending", "Top rated"])
        with t1: show_products(sorted(PRODUCTS, key=lambda x: x["orders"], reverse=True)[:12], user["id"], "orders")
        with t2: show_products(sorted(PRODUCTS, key=lambda x: x["views"] + x["likes"]*2, reverse=True)[:12], user["id"], "trending")
        with t3: show_products(sorted([p for p in PRODUCTS if p["reviews"] >= 20], key=lambda x: x["rating"], reverse=True)[:12], user["id"], "rated")
    elif page == "Seasonal & Festivals":
        seasonal_page(user)
    elif page == "Wishlist":
        st.title("My wishlist")
        if user["id"]:
            with connect() as con:
                rows = con.execute("SELECT DISTINCT product_id FROM activity WHERE user_id=? AND action='wishlist' ORDER BY id DESC",
                                   (user["id"],)).fetchall()
            ids = [r[0] for r in rows]
            show_products([p for p in PRODUCTS if p["id"] in ids], user["id"], "wishlist")
        else:
            st.info("Create an account to keep a wishlist.")
    elif page == "My Profile":
        profile_page(user)
    elif page == "AI Assistant":
        assistant_page(user)

if __name__ == "__main__":
    main()