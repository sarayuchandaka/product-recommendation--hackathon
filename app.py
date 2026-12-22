import streamlit as st
import sqlite3, hashlib, secrets, json, re, math, html
from datetime import datetime
from urllib.parse import quote

st.set_page_config(page_title="ShopSmart", page_icon="🛍️", layout="wide")
DB = "shopsmart.db"

# Product-specific photo URLs are illustrative demo images. If an external image fails,
# the card displays a clean category fallback rather than a broken image.
CATEGORIES = {
    "Fashion": ["Women", "Men", "Ethnic wear", "Footwear", "Bags", "Accessories"],
    "Electronics": ["Mobiles", "Laptops", "Headphones", "Computer accessories", "Smart devices"],
    "Beauty & Personal Care": ["Skincare", "Haircare", "Makeup", "Personal care"],
    "Home & Decor": ["Kitchen", "Furniture", "Home decor", "Lighting", "Storage"],
    "Books & Stationery": ["Academic books", "Fiction", "Competitive exam books", "Notebooks", "Study supplies"],
    "Sports & Fitness": ["Fitness", "Outdoor", "Sports accessories"],
    "Puja & Spiritual": ["Puja essentials", "Diyas and lights", "Prayer decor", "Festive items"],
    "Gifts & Accessories": ["Gift sets", "Jewellery", "Personalised gifts", "Accessories"],
}
EMOJI = {"Fashion":"👗", "Electronics":"🎧", "Beauty & Personal Care":"🧴", "Home & Decor":"🏡", "Books & Stationery":"📚", "Sports & Fitness":"🏸", "Puja & Spiritual":"🪔", "Gifts & Accessories":"🎁"}

# name | category | subcategory | price | tags | image
RAW = [
("Cotton kurta","Fashion","Ethnic wear",799,"women cotton kurta ethnic everyday","https://images.unsplash.com/photo-1583391733956-6c78276477e7?w=700"),
("Printed summer dress","Fashion","Women",999,"women dress summer cotton","https://images.unsplash.com/photo-1490481651871-ab68de25d43d?w=700"),
("Casual denim jacket","Fashion","Men",1499,"men denim jacket casual","https://images.unsplash.com/photo-1543076447-215ad9ba6923?w=700"),
("Classic running shoes","Fashion","Footwear",1899,"shoes running sports comfort","https://images.unsplash.com/photo-1542291026-7eec264c27ff?w=700"),
("Everyday tote bag","Fashion","Bags",499,"tote bag college everyday","https://images.unsplash.com/photo-1590874103328-eac38a683ce7?w=700"),
("Minimal wrist watch","Fashion","Accessories",1299,"watch accessory everyday","https://images.unsplash.com/photo-1524592094714-0f0654e20314?w=700"),
("Wireless headphones","Electronics","Headphones",1799,"headphones bluetooth online classes audio","https://images.unsplash.com/photo-1505740420928-5e560c06d30e?w=700"),
("Portable bluetooth speaker","Electronics","Headphones",1299,"speaker bluetooth audio portable","https://images.unsplash.com/photo-1608043152269-423dbba4e7e1?w=700"),
("Wireless mouse","Electronics","Computer accessories",599,"computer mouse wireless laptop","https://images.unsplash.com/photo-1527814050087-3793815479db?w=700"),
("Mechanical keyboard","Electronics","Computer accessories",2499,"keyboard computer typing gaming","https://images.unsplash.com/photo-1587829741301-dc798b83add3?w=700"),
("Power bank 10000mAh","Electronics","Mobiles",1499,"mobile charging travel power bank","https://images.unsplash.com/photo-1609091839311-d5365f9ff1c5?w=700"),
("Smart fitness band","Electronics","Smart devices",1999,"smart fitness watch activity","https://images.unsplash.com/photo-1575311373937-040b8e1fd5b6?w=700"),
("Gentle face cleanser","Beauty & Personal Care","Skincare",349,"skincare cleanser face gentle","https://images.unsplash.com/photo-1556229010-6c3f2c9ca5f8?w=700"),
("Daily moisturising cream","Beauty & Personal Care","Skincare",499,"skincare moisturiser hydration","https://images.unsplash.com/photo-1608248543803-ba4f8c70ae0b?w=700"),
("Sunscreen lotion","Beauty & Personal Care","Skincare",599,"skincare sunscreen summer sun care","https://images.unsplash.com/photo-1556228720-195a672e8a03?w=700"),
("Hair care shampoo","Beauty & Personal Care","Haircare",399,"haircare shampoo daily care","https://images.unsplash.com/photo-1608248543803-ba4f8c70ae0b?w=700"),
("Lip care balm","Beauty & Personal Care","Personal care",199,"lip care personal care","https://images.unsplash.com/photo-1586495777744-4413f21062fa?w=700"),
("Ceramic coffee mug","Home & Decor","Kitchen",399,"kitchen mug ceramic coffee","https://images.unsplash.com/photo-1514228742587-6b1558f?auto=format&w=700"),
("Decorative table vase","Home & Decor","Home decor",799,"home decor vase decorative","https://images.unsplash.com/photo-1578500494198-246f612d3b3d?w=700"),
("Warm LED string lights","Home & Decor","Lighting",399,"lights home decor festive led","https://images.unsplash.com/photo-1519608487953-e999c86e7455?w=700"),
("Storage organiser set","Home & Decor","Storage",699,"storage organiser home utility","https://images.unsplash.com/photo-1586023492125-27b2c045efd7?w=700"),
("Cushion cover pair","Home & Decor","Home decor",499,"home decor cushion fabric","https://images.unsplash.com/photo-1584100936595-c0654b55a2e2?w=700"),
("Hardcover notebook set","Books & Stationery","Notebooks",299,"stationery notebook study college","https://images.unsplash.com/photo-1531346878377-a5be20888e57?w=700"),
("Study planner","Books & Stationery","Study supplies",249,"stationery planner study productivity","https://images.unsplash.com/photo-1455390582262-044cdead277a?w=700"),
("Fiction novel","Books & Stationery","Fiction",399,"book fiction reading novel","https://images.unsplash.com/photo-1544947950-fa07a98d237f?w=700"),
("Competitive exam practice book","Books & Stationery","Competitive exam books",499,"competitive exam study book practice","https://images.unsplash.com/photo-1507842217343-583bb7270b66?w=700"),
("Colour marker set","Books & Stationery","Study supplies",199,"stationery art markers creative","https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=700"),
("Yoga mat","Sports & Fitness","Fitness",699,"fitness yoga exercise mat","https://images.unsplash.com/photo-1592432678016-e910b452f9a2?w=700"),
("Reusable water bottle","Sports & Fitness","Sports accessories",399,"sports bottle travel summer","https://images.unsplash.com/photo-1602143407151-7111542de6e8?w=700"),
("Skipping rope","Sports & Fitness","Fitness",249,"fitness cardio skipping exercise","https://images.unsplash.com/photo-1517836357463-d25dfeac3438?w=700"),
("Badminton racket","Sports & Fitness","Outdoor",999,"sports badminton outdoor","https://images.unsplash.com/photo-1626224583764-f87db24ac4ea?w=700"),
("Resistance bands","Sports & Fitness","Fitness",499,"fitness exercise resistance workout","https://images.unsplash.com/photo-1598289431512-b97b0917affc?w=700"),
("Brass diya pair","Puja & Spiritual","Diyas and lights",399,"diya puja brass diwali festival","https://images.unsplash.com/photo-1604608672516-8c9f7f3e4c1d?w=700"),
("Decorative puja thali","Puja & Spiritual","Puja essentials",699,"puja thali festive prayer","https://images.unsplash.com/photo-1606293926075-69a00db37334?w=700"),
("Kolam and rangoli kit","Puja & Spiritual","Festive items",199,"kolam rangoli pongal sankranti diwali","https://images.unsplash.com/photo-1604608672516-8c9f7f3e4c1d?w=700"),
("Pongal clay pot","Puja & Spiritual","Festive items",499,"pongal pot festival traditional","https://images.unsplash.com/photo-1603006905003-be475563bc59?w=700"),
("Prayer bell","Puja & Spiritual","Prayer decor",299,"prayer bell puja spiritual","https://images.unsplash.com/photo-1606293926075-69a00db37334?w=700"),
("Festive toran","Puja & Spiritual","Prayer decor",349,"toran festive decor diwali","https://images.unsplash.com/photo-1604608672516-8c9f7f3e4c1d?w=700"),
("Gift hamper box","Gifts & Accessories","Gift sets",899,"gift hamper birthday celebration","https://images.unsplash.com/photo-1513201099705-a9746e1e201f?w=700"),
("Pendant necklace","Gifts & Accessories","Jewellery",599,"jewellery necklace accessory gift","https://images.unsplash.com/photo-1611652022419-a9419f74343d?w=700"),
("Greeting card set","Gifts & Accessories","Gift sets",149,"gift greeting birthday celebration","https://images.unsplash.com/photo-1513883049090-d0b7439799bf?w=700"),
("Decorative photo frame","Gifts & Accessories","Accessories",499,"gift photo frame home decor","https://images.unsplash.com/photo-1513519245088-0e12902e5a38?w=700"),
("Mini Christmas tree","Home & Decor","Home decor",899,"christmas tree christmas decor festive","https://images.unsplash.com/photo-1512389142860-9c449e58a543?w=700"),
("Christmas ornament set","Gifts & Accessories","Gift sets",399,"ornaments christmas decor festive","https://images.unsplash.com/photo-1543589077-47d81606c1bf?w=700"),
("Christmas wreath","Home & Decor","Home decor",599,"wreath christmas door decor","https://images.unsplash.com/photo-1512389142860-9c449e58a543?w=700"),
("Foldable umbrella","Fashion","Accessories",399,"monsoon umbrella rain","https://images.unsplash.com/photo-1534274988757-a28bf1a57c17?w=700"),
("Soft fleece blanket","Home & Decor","Furniture",1299,"winter blanket home warm","https://images.unsplash.com/photo-1600210492486-724fe5c67fb0?w=700"),
("Knitted winter scarf","Fashion","Accessories",499,"winter scarf clothing warm","https://images.unsplash.com/photo-1520903920243-00d872a2d1c9?w=700"),
("UV protection sunglasses","Fashion","Accessories",699,"summer sunglasses accessories","https://images.unsplash.com/photo-1511499767150-a48a237f0083?w=700"),
]

PRODUCTS = []
for i, (name, cat, sub, price, tags, img) in enumerate(RAW, 1):
    PRODUCTS.append({
        "id":i,"name":name,"category":cat,"subcategory":sub,
        "price":price,"tags":tags,"image":img,
        "description":f"{name} from our {sub.lower()} collection. Review the product details and compare options before choosing.",
        "rating":round(3.8 + ((i*7)%12)/10,1),
        "reviews":18+(i*13)%430,
        "brand":["Everyday","Nova","UrbanNest","BrightLeaf"][i%4],
        "season":"Summer" if any(x in tags for x in ["summer","sun care"]) else ("Monsoon" if "monsoon" in tags or "umbrella" in tags else ("Winter" if "winter" in tags else "")),
        "festival":"Diwali" if any(x in tags for x in ["diwali","rangoli","diya"]) else ("Pongal" if any(x in tags for x in ["pongal","kolam"]) else ("Christmas" if "christmas" in tags else "")),
        "orders":80+(i*47)%1600,
        "views":250+(i*91)%4000
    })

FESTIVAL_TERMS = {
 "Diwali":["diya","rangoli","diwali","puja","toran","festive","lights","gift"],
 "Sankranti & Pongal":["pongal","kolam","sugarcane","traditional","puja","rangoli"],
 "Christmas":["christmas","ornament","wreath","gift","festive"],
 "Eid":["ethnic","gift","jewellery","decor"],
 "Ugadi":["puja","traditional","festive","gift"],
 "Weddings & Birthdays":["gift","jewellery","accessory","celebration","decor"]
}
SEASON_TERMS={
    "Summer":["summer","sunglasses","water bottle","sun care"],
    "Monsoon":["monsoon","umbrella","rain"],
    "Winter":["winter","blanket","scarf"]
}

def db():
    return sqlite3.connect(DB, timeout=15)

def columns(con, table):
    return {r[1] for r in con.execute(f"PRAGMA table_info({table})")}

def init_db():
    with db() as con:
        con.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT UNIQUE,
            password_hash TEXT,
            location TEXT DEFAULT '',
            language TEXT DEFAULT 'English',
            interests TEXT DEFAULT '[]',
            budget TEXT DEFAULT 'Any budget',
            created_at TEXT
        )
        """)
        cols=columns(con,"users")
        for col, definition in [
            ("password_hash","TEXT"),
            ("location","TEXT DEFAULT ''"),
            ("language","TEXT DEFAULT 'English'"),
            ("interests","TEXT DEFAULT '[]'"),
            ("budget","TEXT DEFAULT 'Any budget'"),
            ("created_at","TEXT")
        ]:
            if col not in cols:
                con.execute(f"ALTER TABLE users ADD COLUMN {col} {definition}")

        con.executescript("""
        CREATE TABLE IF NOT EXISTS wishlist(
            user_id INTEGER, product_id INTEGER, created_at TEXT,
            PRIMARY KEY(user_id,product_id)
        );
        CREATE TABLE IF NOT EXISTS cart(
            user_id INTEGER, product_id INTEGER,
            quantity INTEGER NOT NULL DEFAULT 1,
            PRIMARY KEY(user_id,product_id)
        );
        CREATE TABLE IF NOT EXISTS activity(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,product_id INTEGER,action TEXT,created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS reviews(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,product_id INTEGER,rating INTEGER,review TEXT,created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS addresses(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,label TEXT,address TEXT,phone TEXT
        );
        CREATE TABLE IF NOT EXISTS orders(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,total REAL,status TEXT,
            payment_method TEXT,address TEXT,created_at TEXT
        );
        CREATE TABLE IF NOT EXISTS order_items(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            order_id INTEGER,product_id INTEGER,name TEXT,
            price REAL,quantity INTEGER
        );
        """)
        con.commit()

def hash_pw(p,salt=None):
    salt=salt or secrets.token_hex(16)
    return salt+"$"+hashlib.pbkdf2_hmac(
        "sha256",p.encode(),salt.encode(),180000
    ).hex()

def check_pw(p,stored):
    try:
        salt,_=stored.split("$",1)
        return secrets.compare_digest(hash_pw(p,salt),stored)
    except Exception:
        return False

def current_user():
    return st.session_state.get("user")

def log(uid,pid,action):
    if uid:
        with db() as con:
            con.execute(
                "INSERT INTO activity(user_id,product_id,action,created_at) VALUES(?,?,?,?)",
                (uid,pid,action,datetime.now().isoformat())
            )

def price_match(price,budget):
    limits={
        "Under ₹500":(0,499),
        "₹500–₹1,000":(500,1000),
        "₹1,000–₹2,500":(1000,2500),
        "₹2,500–₹5,000":(2500,5000),
        "Above ₹5,000":(5001,10**9)
    }
    return budget=="Any budget" or (
        limits[budget][0] <= price <= limits[budget][1]
    )

def get_products():
    return PRODUCTS

def user_activity(uid):
    if not uid:
        return []
    with db() as con:
        rows=con.execute(
            "SELECT product_id,action FROM activity WHERE user_id=? ORDER BY id DESC LIMIT 100",
            (uid,)
        ).fetchall()
    return rows

def recommend(user, limit=12, exclude=None):
    exclude=set(exclude or [])
    uid=user.get("id")
    interests=user.get("interests",[])
    acts=user_activity(uid)

    liked_ids={pid for pid,a in acts if a in ("wishlist","view","purchase","search")}
    liked_tags=[]
    for p in PRODUCTS:
        if p["id"] in liked_ids:
            liked_tags += p["tags"].split()

    scored=[]
    for p in PRODUCTS:
        if p["id"] in exclude:
            continue

        category_score=3 if p["category"] in interests else 0
        feature_score=sum(
            0.45 for t in set(p["tags"].split()) if t in liked_tags
        )
        budget_score=1 if price_match(
            p["price"],user.get("budget","Any budget")
        ) else -2
        popularity=math.log1p(p["orders"])/10 + math.log1p(p["views"])/20
        rating=p["rating"]/5
        score=category_score+feature_score+budget_score+popularity+rating

        reason="Matches your selected interests" if category_score else (
            "Similar product features to your activity" if feature_score
            else "Popular and well-rated demo catalogue item"
        )
        scored.append((score,p,reason))

    scored.sort(key=lambda x:x[0],reverse=True)
    return scored[:limit]

def render_product_image(p, height=190):
    # Remote demo photo with a labelled fallback if the image host is unavailable.
    url = html.escape(p["image"], quote=True)
    label = html.escape(p["name"], quote=True).replace("'", "&#39;")
    fallback = html.escape(
        EMOJI.get(p["category"], "🛍️") + "  " + p["name"],
        quote=True
    ).replace("'", "&#39;")

    handler = (
        "this.style.display='none';"
        "this.parentElement.style.display='flex';"
        "this.parentElement.style.alignItems='center';"
        "this.parentElement.style.justifyContent='center';"
        "this.parentElement.style.color='#6846a5';"
        "this.parentElement.textContent='" + fallback + "'"
    )

    st.markdown(
        f"<div style=\"height:{height}px;border-radius:13px;overflow:hidden;"
        f"background:linear-gradient(135deg,#eee6ff,#ffeaf3)\">"
        f"<img src=\"{url}\" alt=\"{label}\" loading=\"lazy\" "
        f"style=\"width:100%;height:100%;object-fit:cover\" "
        f"onerror=\"{handler}\"></div>",
        unsafe_allow_html=True
    )

def product_grid(items, uid, keyprefix="p"):
    if not items:
        st.info("No matching products found. Try another category, keyword or budget.")
        return

    for start in range(0,len(items),4):
        cols=st.columns(4)
        for col,p in zip(cols,items[start:start+4]):
            with col:
                render_product_image(p)
                st.markdown(f"**{p['name']}**")
                st.caption(f"{p['category']} · {p['subcategory']}")
                st.markdown(f"**₹{p['price']:,}**  · ⭐ {p['rating']}/5")
                st.caption(f"{p['brand']} · {p['reviews']} demo reviews")

                a,b=st.columns(2)
                if a.button("View",key=f"{keyprefix}_view_{p['id']}",use_container_width=True):
                    st.session_state.selected_product=p["id"]
                    st.session_state.page="Product details"
                    log(uid,p["id"],"view")
                    st.rerun()

                if uid and b.button("♡ Wishlist",key=f"{keyprefix}_wish_{p['id']}",use_container_width=True):
                    with db() as con:
                        con.execute(
                            "INSERT OR IGNORE INTO wishlist VALUES(?,?,?)",
                            (uid,p["id"],datetime.now().isoformat())
                        )
                    log(uid,p["id"],"wishlist")
                    st.toast("Added to wishlist")

                if st.button("Add to cart",key=f"{keyprefix}_cart_{p['id']}",use_container_width=True):
                    if not uid:
                        st.info("Create an account to save your cart.")
                    else:
                        with db() as con:
                            con.execute(
                                "INSERT INTO cart(user_id,product_id,quantity) "
                                "VALUES(?,?,1) ON CONFLICT(user_id,product_id) "
                                "DO UPDATE SET quantity=quantity+1",
                                (uid,p["id"])
                            )
                        log(uid,p["id"],"cart")
                        st.toast("Added to cart")

                st.divider()

def get_user(uid):
    with db() as con:
        row=con.execute(
            "SELECT id,email,location,language,interests,budget FROM users WHERE id=?",
            (uid,)
        ).fetchone()

    if not row:
        return None

    return {
        "id":row[0],
        "email":row[1],
        "location":row[2] or "",
        "language":row[3] or "English",
        "interests":json.loads(row[4] or "[]"),
        "budget":row[5] or "Any budget"
    }

def account_page():
    st.markdown(
        "<div class='hero'><h1>ShopSmart 🛍️</h1>"
        "<p>Don't just find products. Find what you need.</p></div>",
        unsafe_allow_html=True
    )

    login,signup=st.tabs(["Login","Create account"])

    with login:
        with st.form("login_form"):
            email=st.text_input("Email / username").strip().lower()
            pw=st.text_input("Password",type="password")
            go=st.form_submit_button(
                "Login",type="primary",use_container_width=True
            )

        if go:
            with db() as con:
                row=con.execute(
                    "SELECT id,password_hash FROM users WHERE lower(email)=?",
                    (email,)
                ).fetchone()

            if row and row[1] and check_pw(pw,row[1]):
                st.session_state.user=get_user(row[0])
                st.session_state.new_user=False
                st.rerun()
            else:
                st.error(
                    "Login details not recognised. Check them or create a demo account."
                )

    with signup:
        with st.form("signup_form"):
            email=st.text_input(
                "Email / username",key="signup_email"
            ).strip().lower()
            pw=st.text_input(
                "Create password",type="password",key="signup_pw"
            )
            location=st.text_input("City / location",key="signup_loc")
            go=st.form_submit_button(
                "Create account",type="primary",use_container_width=True
            )

        if go:
            if not email or len(pw)<4:
                st.warning(
                    "Enter a username and a password of at least 4 characters."
                )
            else:
                try:
                    with db() as con:
                        cur=con.execute(
                            "INSERT INTO users(email,password_hash,location,created_at) "
                            "VALUES(?,?,?,?)",
                            (email,hash_pw(pw),location,datetime.now().isoformat())
                        )
                        uid=cur.lastrowid

                    st.session_state.user=get_user(uid)
                    st.session_state.new_user=True
                    st.session_state.page="Home"
                    st.session_state.onboarding=True
                    st.rerun()

                except sqlite3.IntegrityError:
                    st.error("That username already exists. Please log in.")

    if st.button("Continue as guest",use_container_width=True):
        st.session_state.user={
            "id":None,
            "email":"Guest",
            "location":"",
            "language":"English",
            "interests":[],
            "budget":"Any budget"
        }
        st.session_state.new_user=True
        st.session_state.page="Home"
        st.rerun()

def onboarding(user):
    st.title("Personalise your shopping ✨")
    st.write(
        "Choose at least three categories, your budget and interests "
        "to help ShopSmart make better suggestions."
    )

    with st.form("onboard"):
        interests=st.multiselect(
            "Shopping categories",list(CATEGORIES),
            default=user.get("interests",[])
        )
        budget=st.selectbox(
            "Preferred budget",
            ["Any budget","Under ₹500","₹500–₹1,000",
             "₹1,000–₹2,500","₹2,500–₹5,000","Above ₹5,000"]
        )
        purpose=st.multiselect(
            "What are you shopping for?",
            ["College / work","Everyday essentials","Personal care",
             "Home requirements","Gifts","Festival shopping"]
        )
        ok=st.form_submit_button("Save preferences",type="primary")

    if ok:
        if len(interests)<3:
            st.warning(
                "Select at least three categories, or use Skip for now."
            )
        else:
            user.update(interests=interests,budget=budget)

            if user["id"]:
                with db() as con:
                    con.execute(
                        "UPDATE users SET interests=?,budget=? WHERE id=?",
                        (json.dumps(interests),budget,user["id"])
                    )

            st.session_state.user=user
            st.session_state.onboarding=False
            st.session_state.new_user=False
            st.rerun()

    if st.button("Skip for now"):
        st.session_state.onboarding=False
        st.rerun()

def assistant_page(user):
    st.title("ShopSmart Need-to-Product Assistant 🤖")
    st.caption(
        "Prototype assistant: matches your request to the real ShopSmart "
        "demo catalogue using product names, categories, tags, purpose and budget. "
        "It does not call an external AI service."
    )

    with st.form("assistant_form"):
        need=st.text_input(
            "What do you need?",
            placeholder="e.g. headphones for online classes under ₹2,000"
        )
        budget=st.selectbox(
            "Budget",
            ["Use my profile budget","Any budget","Under ₹500",
             "₹500–₹1,000","₹1,000–₹2,500","₹2,500–₹5,000","Above ₹5,000"]
        )
        purpose=st.selectbox(
            "Main purpose",
            ["Choose automatically","College / online classes","Travel",
             "Fitness","Festival / gifting","Home use","Personal care"]
        )
        priority=st.selectbox(
            "What matters most?",
            ["Overall balance","Comfort","Quality","Everyday use","Value for money"]
        )
        go=st.form_submit_button("Find matching products",type="primary")

    if go:
        if not need.strip():
            st.warning("Describe what you are looking for first.")
            return

        budget=user.get("budget","Any budget") if budget=="Use my profile budget" else budget
        words=set(re.findall(r"[a-z0-9]+",need.lower()))

        purpose_map={
            "College / online classes":{"headphones","notebook","keyboard","mouse","planner","laptop","book"},
            "Travel":{"bag","backpack","bottle","power","umbrella"},
            "Fitness":{"fitness","yoga","sports","exercise","racket"},
            "Festival / gifting":{"gift","diya","rangoli","christmas","puja","jewellery"},
            "Home use":{"home","kitchen","decor","storage","mug"},
            "Personal care":{"skincare","haircare","cleanser","sunscreen","moisturiser"}
        }

        matches=[]
        for p in PRODUCTS:
            if not price_match(p["price"],budget):
                continue

            hay=set(re.findall(
                r"[a-z0-9]+",
                (p["name"]+" "+p["category"]+" "+p["subcategory"]+" "+p["tags"]).lower()
            ))
            overlap=len(words & hay)
            purpose_score=sum(
                1 for t in purpose_map.get(purpose,set()) if t in hay
            )

            if overlap==0 and purpose_score==0 and purpose!="Choose automatically":
                continue
            if overlap==0 and purpose_score==0:
                continue

            score=(
                overlap*3+purpose_score*2+p["rating"]/5+
                (1 if p["category"] in user.get("interests",[]) else 0)
            )
            why="Matches words in your request" if overlap else (
                "Matches your selected shopping purpose"
            )
            matches.append((score,p,why))

        matches.sort(key=lambda x:x[0],reverse=True)
        st.subheader("Matching products")

        if not matches:
            st.info(
                "No exact catalogue match found. Try a broader description or a higher budget."
            )
        else:
            for _,p,why in matches[:8]:
                st.caption(f"Why this match: {why} · {p['name']}")
            product_grid([x[1] for x in matches[:8]],user.get("id"),"assistant")

def cart_page(user):
    st.title("Shopping cart 🛒")

    if not user["id"]:
        st.info("Log in to save your cart.")
        return

    with db() as con:
        rows=con.execute(
            "SELECT product_id,quantity FROM cart WHERE user_id=?",
            (user["id"],)
        ).fetchall()

    if not rows:
        st.info("Your cart is empty. Explore products and add items.")
        return

    subtotal=0
    for pid,q in rows:
        p=next((x for x in PRODUCTS if x["id"]==pid),None)
        if not p:
            continue

        c1,c2,c3,c4=st.columns([3,1,1,1])
        c1.write(f"**{p['name']}** · ₹{p['price']:,}")
        newq=c2.number_input("Qty",1,20,int(q),key=f"qty_{pid}")
        c3.write(f"₹{p['price']*newq:,}")

        if c4.button("Remove",key=f"remove_cart_{pid}"):
            with db() as con:
                con.execute(
                    "DELETE FROM cart WHERE user_id=? AND product_id=?",
                    (user["id"],pid)
                )
            st.rerun()

        if newq!=q:
            with db() as con:
                con.execute(
                    "UPDATE cart SET quantity=? WHERE user_id=? AND product_id=?",
                    (newq,user["id"],pid)
                )

        subtotal+=p["price"]*newq

    delivery=0 if subtotal>=999 else (49 if subtotal else 0)
    total=subtotal+delivery

    st.divider()
    st.metric("Subtotal",f"₹{subtotal:,}")
    st.write(f"Delivery: ₹{delivery}")
    st.subheader(f"Total: ₹{total:,}")

    if st.button("Proceed to checkout",type="primary",use_container_width=True):
        st.session_state.page="Checkout"
        st.rerun()

def wishlist_page(user):
    st.title("Your wishlist ♡")

    if not user["id"]:
        st.info("Log in to save wishlist items.")
        return

    with db() as con:
        rows=con.execute(
            "SELECT product_id FROM wishlist WHERE user_id=? ORDER BY created_at DESC",
            (user["id"],)
        ).fetchall()

    ids=[r[0] for r in rows]
    items=[p for p in PRODUCTS if p["id"] in ids]

    if not items:
        st.info("No saved products yet.")
        return

    product_grid(items,user["id"],"wish")

    for p in items:
        if st.button(
            f"Remove {p['name']} from wishlist",
            key=f"unwish_{p['id']}"
        ):
            with db() as con:
                con.execute(
                    "DELETE FROM wishlist WHERE user_id=? AND product_id=?",
                    (user["id"],p["id"])
                )
            st.rerun()

def checkout_page(user):
    st.title("Checkout")

    if not user["id"]:
        st.info("Please log in to place a demo order.")
        return

    with db() as con:
        rows=con.execute(
            "SELECT product_id,quantity FROM cart WHERE user_id=?",
            (user["id"],)
        ).fetchall()

    items=[
        (next((p for p in PRODUCTS if p["id"]==pid),None),q)
        for pid,q in rows
    ]
    items=[(p,q) for p,q in items if p]

    if not items:
        st.info("Your cart is empty.")
        return

    subtotal=sum(p["price"]*q for p,q in items)
    delivery=0 if subtotal>=999 else 49
    total=subtotal+delivery

    with st.form("checkout"):
        st.write("**Order summary**")
        for p,q in items:
            st.write(f"{p['name']} × {q} — ₹{p['price']*q:,}")

        st.write(
            f"Subtotal ₹{subtotal:,} · Delivery ₹{delivery} · **Total ₹{total:,}**"
        )
        address=st.text_area(
            "Delivery address",
            value=user.get("location",""),
            placeholder="Enter a demo delivery address"
        )
        payment=st.radio(
            "Simulated payment method",
            ["Cash on delivery (demo)","UPI (simulation only)","Card (simulation only)"]
        )
        confirm=st.form_submit_button("Place demo order",type="primary")

    if confirm:
        if not address.strip():
            st.warning("Enter a delivery address.")
        else:
            with db() as con:
                cur=con.execute(
                    "INSERT INTO orders(user_id,total,status,payment_method,address,created_at) "
                    "VALUES(?,?,?,?,?,?)",
                    (
                        user["id"],total,"Order confirmed (demo)",payment,
                        address,datetime.now().isoformat()
                    )
                )
                oid=cur.lastrowid

                for p,q in items:
                    con.execute(
                        "INSERT INTO order_items(order_id,product_id,name,price,quantity) "
                        "VALUES(?,?,?,?,?)",
                        (oid,p["id"],p["name"],p["price"],q)
                    )
                    con.execute(
                        "INSERT INTO activity(user_id,product_id,action,created_at) "
                        "VALUES(?,?,?,?)",
                        (user["id"],p["id"],"purchase",datetime.now().isoformat())
                    )

                con.execute(
                    "DELETE FROM cart WHERE user_id=?",
                    (user["id"],)
                )

            st.success(
                f"Demo order #{oid} placed successfully. No real payment was collected."
            )
            st.session_state.page="Orders"
            st.rerun()

def main():
    init_db()

    st.markdown("""
    <style>
    .stApp{
        background:linear-gradient(145deg,#faf7ff 0%,#fff 55%,#fff6fb 100%)
    }
    .block-container{
        max-width:1450px;
        padding-top:1.2rem
    }
    .hero{
        background:linear-gradient(115deg,#6241b5,#9364d8,#e58dbb);
        padding:2rem 2.2rem;
        border-radius:22px;
        color:white;
        margin-bottom:1rem
    }
    .hero h1{
        color:white;
        font-size:2.6rem;
        margin:0
    }
    .hero p{
        color:white;
        font-size:1.05rem;
        margin:.35rem 0 0
    }
    div.stButton>button{
        border-radius:12px;
        border:1px solid #e7d9fb
    }
    [data-testid="stMetric"]{
        background:white;
        border:1px solid #eee1fa;
        border-radius:14px;
        padding:12px
    }
    </style>
    """,unsafe_allow_html=True)

    user=current_user()

    if not user:
        account_page()
        return

    if st.session_state.get("onboarding"):
        onboarding(user)
        return

    if user.get("id"):
        user=get_user(user["id"])
        st.session_state.user=user

    st.markdown(
        "<div class='hero'><h1>ShopSmart 🛍️</h1>"
        "<p>Don't just find products. Find what you need.</p></div>",
        unsafe_allow_html=True
    )

    a,b,c,d=st.columns([4,1,1,1])
    a.caption(
        f"Welcome, {user['email']} · {user.get('location') or 'Location not set'}"
    )

    if b.button("♡ Wishlist",use_container_width=True):
        st.session_state.page="Wishlist"
        st.rerun()

    if c.button("🛒 Cart",use_container_width=True):
        st.session_state.page="Cart"
        st.rerun()

    if d.button("Logout",use_container_width=True):
        st.session_state.clear()
        st.rerun()

    pages=[
        "Home","Categories","Discover More","For You",
        "Trending & Best Sellers","Seasonal & Festivals",
        "AI Assistant","Wishlist","Cart","Checkout","Orders",
        "My Profile","Product details"
    ]

    if user["id"] is None:
        pages=[
            "Home","Categories","Discover More",
            "Trending & Best Sellers","Seasonal & Festivals",
            "AI Assistant","Product details"
        ]

    page=st.radio(
        "Navigation",
        pages,
        horizontal=True,
        index=pages.index(st.session_state.get("page","Home"))
        if st.session_state.get("page","Home") in pages else 0
    )
    st.session_state.page=page

    if page=="Home":
        if st.session_state.get("new_user",False):
            st.subheader("Choose how you want to explore")
            x,y,z=st.columns(3)

            if x.button("🧭 Explore products",use_container_width=True):
                st.session_state.page="Discover More"
                st.rerun()

            if y.button("🔥 Trending & best sellers",use_container_width=True):
                st.session_state.page="Trending & Best Sellers"
                st.rerun()

            if z.button("🎯 Select my interests",use_container_width=True):
                st.session_state.onboarding=True
                st.rerun()

        st.subheader("Recommended for you")
        rec=recommend(user,8)
        product_grid([x[1] for x in rec],user.get("id"),"home")

        st.subheader("Popular products")
        product_grid(
            sorted(PRODUCTS,key=lambda p:p["orders"],reverse=True)[:8],
            user.get("id"),"popular"
        )

        st.subheader("Discover more")
        product_grid(PRODUCTS[20:28],user.get("id"),"home_more")

    elif page=="Categories":
        st.title("Shop by category")
        cat=st.selectbox("Choose category",list(CATEGORIES))
        sub=st.selectbox("Subcategory",["All"]+CATEGORIES[cat])

        items=[
            p for p in PRODUCTS
            if p["category"]==cat and
            (sub=="All" or p["subcategory"]==sub)
        ]

        st.caption(f"{len(items)} products in {cat}")
        product_grid(items,user.get("id"),"category")

    elif page=="Discover More":
        st.title("Discover more products")

        q=st.text_input(
            "Search products",
            placeholder="Search product, category, feature or brand"
        )

        c1,c2,c3=st.columns(3)
        cat=c1.selectbox("Category",["All"]+list(CATEGORIES))
        budget=c2.selectbox(
            "Budget",
            ["Any budget","Under ₹500","₹500–₹1,000",
             "₹1,000–₹2,500","₹2,500–₹5,000","Above ₹5,000"]
        )
        sort=c3.selectbox(
            "Sort by",
            ["Recommended","Price: low to high",
             "Price: high to low","Rating"]
        )

        items=[
            p for p in PRODUCTS
            if (cat=="All" or p["category"]==cat)
            and price_match(p["price"],budget)
            and (
                not q or all(
                    w in (
                        p["name"]+" "+p["category"]+" "+p["subcategory"]+
                        " "+p["tags"]+" "+p["brand"]
                    ).lower()
                    for w in q.lower().split()
                )
            )
        ]

        if sort=="Price: low to high":
            items.sort(key=lambda p:p["price"])
        elif sort=="Price: high to low":
            items.sort(key=lambda p:p["price"],reverse=True)
        elif sort=="Rating":
            items.sort(key=lambda p:p["rating"],reverse=True)

        if q and user.get("id") and items:
            log(user["id"],items[0]["id"],"search")

        product_grid(items,user.get("id"),"discover")

    elif page=="For You":
        st.title("Personalised recommendations")
        rec=recommend(user,20)

        tabs=st.tabs([
            "Hybrid recommendations",
            "Content & features",
            "Popular fallback"
        ])

        with tabs[0]:
            for _,p,why in rec:
                st.caption(f"{p['name']} — {why}")
            product_grid([x[1] for x in rec],user.get("id"),"hybrid")

        with tabs[1]:
            product_grid(
                [p for p in PRODUCTS if p["category"] in user.get("interests",[])],
                user.get("id"),"content"
            )

        with tabs[2]:
            product_grid(
                sorted(PRODUCTS,key=lambda p:p["orders"],reverse=True)[:12],
                user.get("id"),"fallback"
            )

        st.info(
            "This prototype uses content/interest matching and demo popularity "
            "signals. Collaborative filtering is limited until multiple real "
            "user interactions are collected."
        )

    elif page=="Trending & Best Sellers":
        st.title("Trending & best sellers")
        st.caption(
            "Order, view and rating values are simulated demonstration data, "
            "not live marketplace statistics."
        )

        t1,t2,t3=st.tabs(["Most ordered","Trending","Top rated"])

        with t1:
            product_grid(
                sorted(PRODUCTS,key=lambda p:p["orders"],reverse=True)[:16],
                user.get("id"),"orders"
            )

        with t2:
            product_grid(
                sorted(PRODUCTS,key=lambda p:p["views"],reverse=True)[:16],
                user.get("id"),"trend"
            )

        with t3:
            product_grid(
                sorted(PRODUCTS,key=lambda p:p["rating"],reverse=True)[:16],
                user.get("id"),"rated"
            )

    elif page=="Seasonal & Festivals":
        st.title("Seasonal & festival collections")
        t1,t2=st.tabs(["Seasons","Festivals & occasions"])

        with t1:
            season=st.selectbox("Select season",list(SEASON_TERMS))
            terms=SEASON_TERMS[season]
            items=[
                p for p in PRODUCTS
                if any(t in (p["tags"]+" "+p["name"].lower()) for t in terms)
            ]
            product_grid(items,user.get("id"),"season")

        with t2:
            fest=st.selectbox("Select occasion",list(FESTIVAL_TERMS))
            terms=FESTIVAL_TERMS[fest]
            items=[
                p for p in PRODUCTS
                if any(t in (p["tags"]+" "+p["name"].lower()) for t in terms)
            ]
            product_grid(items,user.get("id"),"festival")

    elif page=="AI Assistant":
        assistant_page(user)

    elif page=="Wishlist":
        wishlist_page(user)

    elif page=="Cart":
        cart_page(user)

    elif page=="Checkout":
        checkout_page(user)

    elif page=="Orders":
        st.title("My orders")

        if user.get("id"):
            with db() as con:
                orders=con.execute(
                    "SELECT id,total,status,payment_method,address,created_at "
                    "FROM orders WHERE user_id=? ORDER BY id DESC",
                    (user["id"],)
                ).fetchall()

            if not orders:
                st.info("No orders yet.")

            for oid,total,status,pay,address,created in orders:
                with st.expander(
                    f"Order #{oid} · ₹{total:,.0f} · {status}"
                ):
                    st.write(
                        f"Payment: {pay} · Date: {created[:10]} · Address: {address}"
                    )

                    with db() as con:
                        its=con.execute(
                            "SELECT name,price,quantity FROM order_items WHERE order_id=?",
                            (oid,)
                        ).fetchall()

                    for name,price,q in its:
                        st.write(f"{name} × {q} — ₹{price*q:,.0f}")

                    st.caption(
                        "Tracking status is simulated for this prototype."
                    )
        else:
            st.info("Log in to view orders.")

    elif page=="My Profile":
        st.title("My profile")

        with st.form("profile"):
            location=st.text_input("Location",user.get("location",""))
            language=st.selectbox(
                "Language",
                ["English","తెలుగు","हिन्दी","தமிழ்","ಕನ್ನಡ"],
                index=[
                    "English","తెలుగు","हिन्दी","தமிழ்","ಕನ್ನಡ"
                ].index(user.get("language","English"))
                if user.get("language") in [
                    "English","తెలుగు","हिन्दी","தமிழ்","ಕನ್ನಡ"
                ] else 0
            )
            interests=st.multiselect(
                "Interests",list(CATEGORIES),
                default=user.get("interests",[])
            )
            budget=st.selectbox(
                "Budget",
                ["Any budget","Under ₹500","₹500–₹1,000",
                 "₹1,000–₹2,500","₹2,500–₹5,000","Above ₹5,000"]
            )
            save=st.form_submit_button("Save profile")

        if save and user.get("id"):
            with db() as con:
                con.execute(
                    "UPDATE users SET location=?,language=?,interests=?,budget=? WHERE id=?",
                    (
                        location,language,json.dumps(interests),
                        budget,user["id"]
                    )
                )

            st.session_state.user=get_user(user["id"])
            st.success("Profile updated.")

        if user.get("id"):
            with db() as con:
                acts=con.execute(
                    "SELECT action,product_id,created_at FROM activity "
                    "WHERE user_id=? ORDER BY id DESC LIMIT 20",
                    (user["id"],)
                ).fetchall()

            st.subheader("Recent activity")
            for action,pid,when in acts:
                p=next((x for x in PRODUCTS if x["id"]==pid),None)
                if p:
                    st.write(
                        f"{action.title()} · {p['name']} · {when[:10]}"
                    )

    elif page=="Product details":
        p=next(
            (x for x in PRODUCTS
             if x["id"]==st.session_state.get("selected_product")),
            None
        )

        if p:
            a,b=st.columns([1,1.2])
            a.markdown("",unsafe_allow_html=True)

            with a:
                render_product_image(p,360)

            b.title(p["name"])
            b.subheader(f"₹{p['price']:,}")
            b.write(f"{p['category']} / {p['subcategory']}")
            b.write(p["description"])
            b.write(
                f"⭐ {p['rating']}/5 · {p['reviews']} demo reviews · Brand: {p['brand']}"
            )
            b.caption(
                "Ratings and review counts are simulated demonstration data."
            )

            if b.button("Add to cart",type="primary") and user.get("id"):
                with db() as con:
                    con.execute(
                        "INSERT INTO cart(user_id,product_id,quantity) "
                        "VALUES(?,?,1) ON CONFLICT(user_id,product_id) "
                        "DO UPDATE SET quantity=quantity+1",
                        (user["id"],p["id"])
                    )
                st.success("Added to cart")

            if b.button("Add to wishlist") and user.get("id"):
                with db() as con:
                    con.execute(
                        "INSERT OR IGNORE INTO wishlist VALUES(?,?,?)",
                        (user["id"],p["id"],datetime.now().isoformat())
                    )
                st.success("Added to wishlist")

            st.subheader("Customer reviews")

            if user.get("id"):
                with st.form("review_form"):
                    rating=st.slider("Your rating",1,5,5)
                    review=st.text_area("Write a review")
                    send=st.form_submit_button("Submit review")

                if send and review.strip():
                    with db() as con:
                        con.execute(
                            "INSERT INTO reviews(user_id,product_id,rating,review,created_at) "
                            "VALUES(?,?,?,?,?)",
                            (
                                user["id"],p["id"],rating,review.strip(),
                                datetime.now().isoformat()
                            )
                        )
                    st.success("Review saved")

            with db() as con:
                reviews=con.execute(
                    "SELECT rating,review FROM reviews WHERE product_id=? "
                    "ORDER BY id DESC LIMIT 10",
                    (p["id"],)
                ).fetchall()

            for rating,review in reviews:
                st.write(f"⭐ {rating}/5 — {review}")

        else:
            st.info("Select a product from a product list first.")

if __name__=="__main__":
    main()