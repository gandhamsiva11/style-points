"""Database abstraction supporting MySQL (primary) and SQLite (zero-setup fallback)."""

from __future__ import annotations

import json
import sqlite3
from contextlib import contextmanager
from typing import Any, Iterator

from backend.config import Settings

SQLITE_SCHEMA_STATEMENTS = [
    """
    CREATE TABLE IF NOT EXISTS categories (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      slug TEXT NOT NULL UNIQUE,
      name TEXT NOT NULL UNIQUE,
      subtitle TEXT NOT NULL,
      garment_type TEXT NOT NULL DEFAULT 'tee',
      image_url TEXT DEFAULT NULL,
      display_order INTEGER NOT NULL DEFAULT 0,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS brands (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      slug TEXT NOT NULL UNIQUE,
      name TEXT NOT NULL UNIQUE,
      tagline TEXT NOT NULL,
      description TEXT NOT NULL,
      official_url TEXT NOT NULL,
      site_label TEXT NOT NULL,
      is_active INTEGER NOT NULL DEFAULT 1,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS users (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      full_name TEXT NOT NULL,
      email TEXT NOT NULL UNIQUE,
      phone TEXT DEFAULT NULL,
      accepted_terms_at TEXT DEFAULT NULL,
      password_hash TEXT NOT NULL,
      role TEXT NOT NULL DEFAULT 'customer' CHECK (role IN ('customer', 'admin')),
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS sessions (
      id TEXT PRIMARY KEY,
      user_id INTEGER NOT NULL,
      csrf_token TEXT NOT NULL,
      expires_at TEXT NOT NULL,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_sessions_expires ON sessions(expires_at)",
    """
    CREATE TABLE IF NOT EXISTS products (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      slug TEXT NOT NULL UNIQUE,
      name TEXT NOT NULL,
      brand_line TEXT NOT NULL DEFAULT 'STYLE POINTS',
      category TEXT NOT NULL,
      tagline TEXT NOT NULL,
      description TEXT NOT NULL,
      price_cents INTEGER NOT NULL CHECK (price_cents >= 0),
      mrp_cents INTEGER DEFAULT NULL,
      badge TEXT DEFAULT NULL,
      section_tag TEXT NOT NULL DEFAULT 'featured',
      color_name TEXT NOT NULL,
      color_hex TEXT NOT NULL,
      accent_hex TEXT NOT NULL,
      garment_type TEXT NOT NULL,
      image_url TEXT DEFAULT NULL,
      rating_tenths INTEGER NOT NULL DEFAULT 45,
      reviews_count INTEGER NOT NULL DEFAULT 120,
      sizes_json TEXT NOT NULL,
      stock INTEGER NOT NULL DEFAULT 0 CHECK (stock >= 0),
      featured INTEGER NOT NULL DEFAULT 0,
      is_active INTEGER NOT NULL DEFAULT 1,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_products_category ON products(category)",
    "CREATE INDEX IF NOT EXISTS idx_products_featured ON products(featured)",
    """
    CREATE TABLE IF NOT EXISTS cart_items (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      cart_token TEXT NOT NULL,
      user_id INTEGER DEFAULT NULL,
      product_id INTEGER NOT NULL,
      size TEXT NOT NULL,
      quantity INTEGER NOT NULL DEFAULT 1 CHECK (quantity >= 1),
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
      FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
      UNIQUE (cart_token, product_id, size)
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_cart_token ON cart_items(cart_token)",
    "CREATE INDEX IF NOT EXISTS idx_cart_user ON cart_items(user_id)",
    """
    CREATE TABLE IF NOT EXISTS orders (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      order_number TEXT NOT NULL UNIQUE,
      user_id INTEGER DEFAULT NULL,
      customer_name TEXT NOT NULL,
      customer_email TEXT NOT NULL,
      shipping_address TEXT NOT NULL,
      city TEXT NOT NULL,
      postal_code TEXT NOT NULL,
      subtotal_cents INTEGER NOT NULL,
      shipping_cents INTEGER NOT NULL,
      tax_cents INTEGER NOT NULL,
      total_cents INTEGER NOT NULL,
      status TEXT NOT NULL DEFAULT 'confirmed'
        CHECK (status IN ('confirmed', 'processing', 'shipped', 'delivered', 'cancelled')),
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
      FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
    )
    """,
    "CREATE INDEX IF NOT EXISTS idx_orders_user ON orders(user_id)",
    """
    CREATE TABLE IF NOT EXISTS order_items (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      order_id INTEGER NOT NULL,
      product_id INTEGER NOT NULL,
      product_name TEXT NOT NULL,
      size TEXT NOT NULL,
      quantity INTEGER NOT NULL,
      unit_price_cents INTEGER NOT NULL,
      FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
      FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS newsletter_subscribers (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      email TEXT NOT NULL UNIQUE,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
    """
    CREATE TABLE IF NOT EXISTS contact_messages (
      id INTEGER PRIMARY KEY AUTOINCREMENT,
      full_name TEXT NOT NULL,
      email TEXT NOT NULL,
      subject TEXT NOT NULL,
      message TEXT NOT NULL,
      created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
    )
    """,
]

LEGACY_SLUGS = (
    "aura-technical-trench",
    "solstice-cropped-puffer",
    "merino-rib-crewneck",
    "atelier-cashmere-cardigan",
    "selvedge-wide-denim",
    "sculpt-cargo-trouser",
    "heavyweight-box-tee",
    "silk-poplin-overshirt",
    "prism-crossbody-bag",
    "monolith-wool-scarf",
    "noir-wool-overcoat",
    "apex-shell-bomber",
    "prism-quilted-vest",
    "prism-box-hoodie",
    "noir-mockneck-sweater",
    "vanguard-selvedge-jacket",
    "apex-pleated-track-pant",
    "noir-studio-blazer",
    "prism-knit-polo",
    "apex-ripstop-cap",
    "prism-frosted-tote",
    "noir-acetate-sunglasses",
)

SEED_CATEGORIES: list[tuple[Any, ...]] = [
    ("women-ethnic", "Women Ethnic", "Sarees & Kurtis", "saree", "/assets/products/chanderi_silk_saree.jpg", 1),
    ("women-western", "Women Western", "Maxi & Midi Dresses", "dress", "/assets/products/white_floral_maxi.jpg", 2),
    ("men-formal-casual", "Men Formal & Casual", "Blazers & Shirts", "blazer", "/assets/products/beige_formal_blazer.jpg", 3),
    ("men-traditional", "Men Traditional", "Kurtas & Sherwanis", "kurta", "/assets/products/royal_silk_sherwani.jpg", 4),
    ("denim-bottoms", "Denim & Bottoms", "Jeans & Trousers", "denim", "/assets/products/selvedge_denim_outfit.jpg", 5),
    ("active-inners", "Active & Inners", "Sport & Thermals", "hoodie", "/assets/products/tech_fleece_activewear.jpg", 6),
    ("accessories", "Accessories", "Totes, Caps & Frames", "tote", "/assets/products/accessories_collection.jpg", 7),
]

SEED_BRANDS: list[tuple[Any, ...]] = [
    ("style-points", "STYLE POINTS", "House Atelier · Everyday Comfort", "Signature georgette dresses, slim everyday chinos, modal thermals, and frosted canvas carryalls.", "https://stylepoints.in/", "stylepoints.in"),
    ("raymond", "RAYMOND", "The Complete Man · Suiting & Blazers", "Fine-spun Italian stretch wool blazers, tailored formal trousers, Egyptian cotton shirts, and eyewear.", "https://myraymond.com/", "myraymond.com"),
    ("manyavar", "MANYAVAR", "Celebration & Heritage Ethnic Wear", "Banarasi brocade sherwanis, handloom linen kurtas, dhotis, and zardozi festive lehengas.", "https://www.manyavar.com/", "manyavar.com"),
    ("fabindia", "FABINDIA", "Artisanal Handloom & Natural Fibers", "Handwoven Chanderi silk sarees, pure mulmul Chikankari kurta sets, and hand-block printed dresses.", "https://www.fabindia.com/", "fabindia.com"),
    ("allen-solly", "ALLEN SOLLY", "Smart-Casual & Workwear Silhouettes", "Mercerized cotton shirts, studio knit polos, and fluid A-line work-to-weekend dresses.", "https://www.allensolly.com/", "allensolly.com"),
    ("levis", "LEVI'S", "Original Selvedge Denim Heritage", "13.5oz-14oz Japanese selvedge tapered jeans and classic Type-III trucker denim jackets.", "https://www.levi.in/", "levi.in"),
    ("nike-active", "NIKE ACTIVE", "Performance Fleece & Athletic Wear", "Moisture-wicking Dri-Fit tapered track pants, thermal tech fleece hoodies, and 6-panel twill caps.", "https://www.nike.com/in/", "nike.com/in"),
    ("zara-studio", "ZARA STUDIO", "Editorial Tailoring & Modern Silhouettes", "Double-breasted belted linen trench coats, bias-cut satin wrap dresses, and minimalist buckle totes.", "https://www.zara.com/in/", "zara.com/in"),
    ("hm-essentials", "H&M ESSENTIALS", "Contemporary Streetwear & Relaxed Linens", "Drop-shoulder organic French terry hoodies, relaxed resort linen shirts, and utility carpenter denim.", "https://www2.hm.com/en_in/index.html", "hm.com/in"),
    ("peter-england", "PETER ENGLAND", "Classic Executive Shirts & Bandhgalas", "Textured jacquard Nehru jackets and wrinkle-free Giza cotton micro-check formal shirts.", "https://www.peterengland.com/", "peterengland.com"),
    ("biba", "BIBA", "Festive Anarkali Suits & Ethnic Co-ords", "Floor-grazing gota-patti Anarkali suit sets and hand-printed cambric cotton kurta co-ords.", "https://www.biba.in/", "biba.in"),
    ("puma-sport", "PUMA SPORT", "Motorsport Trackwear & Running Essentials", "Wind-resistant ripstop track jackets and breathable DryCell mesh-panel running caps.", "https://in.puma.com/", "in.puma.com"),
    ("flipkart-genz-men", "FLIPKART GEN-Z MEN", "Gen-Z AW '26 Urban Drop · Flipkart Store", "Oversized streetwear tees, oxblood leather shackets, washed barrel-fit denim, Korean pleated trousers, and Indie-Core kurtas — all under Rs.2,000.", "https://www.flipkart.com/ls-aw-gen-z-men-ub-at-store?pageUID=1798267035802", "flipkart.com/gen-z-men"),
]

SEED_PRODUCTS: list[tuple[Any, ...]] = [
    (
        "sp-floral-georgette-maxi",
        "White Floral Georgette Maternity Maxi Dress",
        "STYLE POINTS",
        "Women Western",
        "Flowy layered georgette silhouette",
        "Breathable ivory georgette maxi dress tailored with subtle empire gathers for all-day comfort and effortless elegance.",
        181900,
        259900,
        "30% Off",
        "recent",
        "Ivory Bloom",
        "#f3ede7",
        "#bd8863",
        "dress",
        "/assets/products/white_floral_maxi.jpg",
        46,
        1240,
        json.dumps(["S", "M", "L", "XL"]),
        18,
        1,
    ),
    (
        "sp-navy-aline-midi",
        "Navy Blue A-Line Maternity Midi Dress",
        "ALLEN SOLLY",
        "Women Western",
        "Soft viscose-crepe drape",
        "Flattering A-line midi with concealed side nursing zip, scalloped sleeve detail, and wrinkle-resistant travel fabric.",
        72400,
        249900,
        "Hot",
        "recent",
        "Midnight Navy",
        "#1e3a5f",
        "#d4a373",
        "dress",
        "/assets/products/navy_aline_midi.jpg",
        44,
        980,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        22,
        1,
    ),
    (
        "sp-pink-floral-midi",
        "Rose Floral Pleated Midi Dress",
        "STYLE POINTS",
        "Women Western",
        "Hand-drawn botanical print",
        "Lightweight crepe midi dress featuring cinched waist tie, puff cuffs, and soft modal lining.",
        99900,
        289900,
        "New",
        "recent",
        "Blush Rose",
        "#b56576",
        "#f4a261",
        "dress",
        "/assets/products/rose_floral_midi.jpg",
        45,
        612,
        json.dumps(["S", "M", "L", "XL"]),
        16,
        0,
    ),
    (
        "sp-emerald-maxi-dress",
        "Emerald & Ivory Floral Maxi Dress",
        "FABINDIA",
        "Women Western",
        "Hand-block printed cotton-silk",
        "Airy ankle-length maxi crafted in breathable cotton-silk with pintuck bodice and side pockets.",
        93700,
        435000,
        "Deal",
        "recent",
        "Forest Sage",
        "#3a5a40",
        "#dda15e",
        "dress",
        "/assets/products/white_floral_maxi.jpg",
        43,
        418,
        json.dumps(["XS", "S", "M", "L"]),
        14,
        0,
    ),
    (
        "fabindia-chanderi-saree",
        "Chanderi Woven Zari Silk Saree",
        "FABINDIA",
        "Women Ethnic",
        "Handloom Chanderi silk-cotton",
        "Lustrous taupe-gold Chanderi saree with delicate zari pallu border and matching unstitched blouse piece.",
        179900,
        279900,
        "Signature",
        "featured",
        "Warm Camel",
        "#bd8863",
        "#473020",
        "saree",
        "/assets/products/chanderi_silk_saree.jpg",
        48,
        1840,
        json.dumps(["FREE SIZE"]),
        12,
        1,
    ),
    (
        "sp-anarkali-kurta-set",
        "Embroidered Chikankari Kurta & Palazzo Set",
        "FABINDIA",
        "Women Ethnic",
        "Pure mulmul cotton weave",
        "Intricate tonal Chikankari embroidery along the yoke paired with wide-leg flared palazzo trousers.",
        139900,
        229900,
        "Bestseller",
        "trending",
        "Almond Cream",
        "#e8dfd5",
        "#8c5a3c",
        "kurta",
        "/assets/products/chikankari_kurta_set.jpg",
        47,
        2190,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        24,
        1,
    ),
    (
        "manyavar-festive-lehenga",
        "Velvet Zardozi Festive Lehenga Choli",
        "MANYAVAR",
        "Women Ethnic",
        "Artisanal festive embroidery",
        "Rich espresso-plum lehenga skirt with mirror-accented choli and sheer organza dupatta.",
        194900,
        349900,
        "Festive",
        "featured",
        "Plum Espresso",
        "#4a2c3a",
        "#d4a373",
        "saree",
        "/assets/products/velvet_festive_lehenga.jpg",
        49,
        530,
        json.dumps(["S", "M", "L", "XL"]),
        8,
        1,
    ),
    (
        "manyavar-ivory-sherwani",
        "Royal Jacquard Silk Kurta & Sherwani",
        "MANYAVAR",
        "Men Traditional",
        "Woven Banarasi brocade collar",
        "Tailored straight-cut festive kurta set with antique brass buttons and crisp churidar trousers.",
        184900,
        299900,
        "Wedding Edit",
        "featured",
        "Sandstone Gold",
        "#c7b2a1",
        "#473020",
        "kurta",
        "/assets/products/royal_silk_sherwani.jpg",
        48,
        745,
        json.dumps(["S", "M", "L", "XL", "XXL"]),
        15,
        1,
    ),
    (
        "manyavar-cotton-kurta",
        "Classic Handloom Linen Kurta & Dhoti",
        "MANYAVAR",
        "Men Traditional",
        "Breathable pure linen-cotton",
        "Relaxed mandarin-collar kurta paired with traditional bordered vesti dhoti for effortless festive dressing.",
        179900,
        249900,
        "New",
        "trending",
        "Warm Ivory",
        "#efe8df",
        "#bd8863",
        "kurta",
        "/assets/products/royal_silk_sherwani.jpg",
        45,
        620,
        json.dumps(["S", "M", "L", "XL"]),
        26,
        0,
    ),
    (
        "raymond-slim-trousers",
        "Men Slim Fit Tailored Formal Trousers",
        "RAYMOND",
        "Men Formal & Casual",
        "Fine-spun wool-poly suiting",
        "Sharp crease-resistant formal trousers with concealed hook closure and breathable satin waistband.",
        129900,
        199900,
        "Trending",
        "trending",
        "Espresso Brown",
        "#473020",
        "#bd8863",
        "trouser",
        "/assets/products/black_formal_shirt.jpg",
        44,
        1520,
        json.dumps(["30", "32", "34", "36", "38"]),
        32,
        1,
    ),
    (
        "raymond-beige-blazer",
        "Men Self-Design Single-Breasted Formal Blazer",
        "RAYMOND",
        "Men Formal & Casual",
        "Italian stretch wool blend",
        "Structured two-button slim blazer with notch lapel, double back vents, and brushed horn buttons.",
        189900,
        299900,
        "Runway",
        "featured",
        "Sandstone Beige",
        "#c7b2a1",
        "#473020",
        "blazer",
        "/assets/products/beige_formal_blazer.jpg",
        47,
        490,
        json.dumps(["38", "40", "42", "44"]),
        10,
        1,
    ),
    (
        "raymond-black-formal-shirt",
        "Men Black Comfy Slim Fit Formal Shirt",
        "RAYMOND",
        "Men Formal & Casual",
        "100% Egyptian two-ply cotton",
        "Subtle micro-check weave with crisp spread collar, mitered cuffs, and zero-iron finish.",
        134900,
        199900,
        "Featured",
        "featured",
        "Obsidian Black",
        "#252525",
        "#bd8863",
        "shirt",
        "/assets/products/black_formal_shirt.jpg",
        46,
        1110,
        json.dumps(["S", "M", "L", "XL"]),
        25,
        1,
    ),
    (
        "allen-solly-maroon-shirt",
        "Men Maroon Solid Slim Pure Cotton Shirt",
        "ALLEN SOLLY",
        "Men Formal & Casual",
        "Mercerized long-staple cotton",
        "Rich burgundy formal-to-evening shirt with tonal embroidered crest and curved hem.",
        99900,
        179900,
        "44% Off",
        "featured",
        "Deep Maroon",
        "#5c242b",
        "#e6ccb2",
        "shirt",
        "/assets/products/maroon_shirt_chinos.jpg",
        43,
        890,
        json.dumps(["S", "M", "L", "XL"]),
        28,
        0,
    ),
    (
        "allen-solly-chevron-shirt",
        "Men Blue Classic Chevron Printed Cotton Shirt",
        "ALLEN SOLLY",
        "Men Formal & Casual",
        "Soft-washed breathable poplin",
        "Refined micro-chevron pattern designed for modern desk-to-dinner versatility.",
        159900,
        229900,
        "New",
        "featured",
        "Slate Blue",
        "#335c81",
        "#bd8863",
        "shirt",
        "/assets/products/black_formal_shirt.jpg",
        44,
        410,
        json.dumps(["S", "M", "L", "XL"]),
        21,
        0,
    ),
    (
        "allen-solly-mercerized-polo",
        "Signature Knit Collar Studio Polo",
        "ALLEN SOLLY",
        "Men Formal & Casual",
        "240gsm combed cotton pique",
        "Minimalist buttonless Johnny collar polo with ribbed cuffs and silky mercerized handfeel.",
        119900,
        169900,
        "Core",
        "trending",
        "Camel Olive",
        "#6b5b45",
        "#d4a373",
        "polo",
        "/assets/products/maroon_shirt_chinos.jpg",
        45,
        730,
        json.dumps(["S", "M", "L", "XL"]),
        34,
        0,
    ),
    (
        "sp-slim-casual-trouser",
        "Men Everyday Slim Chino Trouser",
        "STYLE POINTS",
        "Denim & Bottoms",
        "Stretch organic cotton twill",
        "Soft-peached slim casual trousers engineered for daily work and weekend travel.",
        80000,
        149900,
        "Value",
        "trending",
        "Warm Taupe",
        "#8d7b68",
        "#473020",
        "trouser",
        "/assets/products/maroon_shirt_chinos.jpg",
        42,
        1640,
        json.dumps(["30", "32", "34", "36", "38"]),
        40,
        1,
    ),
    (
        "levis-512-selvedge-jeans",
        "Selvedge Tapered Stretch Denim Jeans",
        "LEVI'S",
        "Denim & Bottoms",
        "13.5oz Japanese comfort denim",
        "Classic mid-rise tapered denim with vintage indigo rinse and reinforced copper rivets.",
        159900,
        249900,
        "Iconic",
        "trending",
        "Indigo Rinse",
        "#1e3a5f",
        "#bd8863",
        "denim",
        "/assets/products/selvedge_denim_outfit.jpg",
        47,
        2310,
        json.dumps(["30", "32", "34", "36"]),
        27,
        1,
    ),
    (
        "levis-trucker-jacket",
        "Heritage Type-III Selvedge Denim Jacket",
        "LEVI'S",
        "Denim & Bottoms",
        "14oz heavyweight organic denim",
        "Boxy cropped trucker jacket with pleated front placket and antique brass shank buttons.",
        179900,
        279900,
        "Branded",
        "featured",
        "Deep Indigo",
        "#172554",
        "#d4a373",
        "jacket",
        "/assets/products/selvedge_denim_outfit.jpg",
        48,
        880,
        json.dumps(["S", "M", "L", "XL"]),
        15,
        1,
    ),
    (
        "nike-dri-track-pants",
        "Dri-Fit Tapered Training Track Pants",
        "NIKE ACTIVE",
        "Active & Inners",
        "4-way stretch moisture-wicking",
        "Lightweight articulated track pants with zippered ankle cuffs and secure phone pocket.",
        189900,
        249900,
        "Sport",
        "trending",
        "Charcoal Slate",
        "#2b2d42",
        "#bd8863",
        "trouser",
        "/assets/products/tech_fleece_activewear.jpg",
        46,
        1920,
        json.dumps(["S", "M", "L", "XL"]),
        30,
        1,
    ),
    (
        "nike-tech-fleece-hoodie",
        "Tech Fleece Pullover Studio Hoodie",
        "NIKE ACTIVE",
        "Active & Inners",
        "420gsm double-knit thermal fleece",
        "Structured scuba hood, bonded sleeve zip pocket, and ultra-soft brushed interior.",
        169900,
        259900,
        "New Drop",
        "featured",
        "Mocha Slate",
        "#5c4b43",
        "#e6ccb2",
        "hoodie",
        "/assets/products/tech_fleece_activewear.jpg",
        48,
        1430,
        json.dumps(["S", "M", "L", "XL"]),
        19,
        1,
    ),
    (
        "sp-thermal-camisole-set",
        "Modal Ribbed Thermal & Lounge Set",
        "STYLE POINTS",
        "Active & Inners",
        "Ultra-soft beechwood modal blend",
        "Breathable second-skin thermal camisole and sleepwear essentials for year-round layering.",
        64900,
        99900,
        "Essential",
        "recent",
        "Soft Sand",
        "#d8c7b8",
        "#473020",
        "tee",
        "/assets/products/chikankari_kurta_set.jpg",
        44,
        960,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        45,
        0,
    ),
    (
        "sp-frosted-glass-tote",
        "Atelier Frosted Canvas & Leather Tote",
        "STYLE POINTS",
        "Accessories",
        "Coated translucent canvas & calfskin",
        "Spacious everyday carryall featuring 16-inch laptop sleeve, magnetic clasp, and brass hardware.",
        169900,
        239900,
        "Signature",
        "recent",
        "Espresso Glass",
        "#473020",
        "#c7b2a1",
        "tote",
        "/assets/products/accessories_collection.jpg",
        46,
        540,
        json.dumps(["ONE SIZE"]),
        17,
        1,
    ),
    (
        "nike-heritage-cap",
        "Structured Twill 6-Panel Heritage Cap",
        "NIKE ACTIVE",
        "Accessories",
        "Washed organic cotton twill",
        "Curved brim cap with laser-vented eyelets and tonal embroidered Style Points emblem.",
        79900,
        119900,
        "Drop",
        "trending",
        "Warm Espresso",
        "#473020",
        "#bd8863",
        "cap",
        "/assets/products/accessories_collection.jpg",
        45,
        1190,
        json.dumps(["ONE SIZE"]),
        38,
        0,
    ),
    (
        "raymond-acetate-frames",
        "Sculpted Tortoiseshell Acetate Sunglasses",
        "RAYMOND",
        "Accessories",
        "Hand-finished bio-acetate & UV400",
        "Warm amber-tortoise frames with polarized espresso lenses and brushed titanium hinges.",
        129900,
        199900,
        "Limited",
        "featured",
        "Tortoise Amber",
        "#5c3a21",
        "#d4a373",
        "sunglasses",
        "/assets/products/accessories_collection.jpg",
        47,
        380,
        json.dumps(["ONE SIZE"]),
        14,
        0,
    ),
    (
        "zara-belted-trench",
        "Double-Breasted Belted Linen Trench Coat",
        "ZARA STUDIO",
        "Women Western",
        "Tailored European linen-cotton",
        "Longline belted trench silhouette with storm lapel, horn buttons, and fluid drape.",
        189900,
        299900,
        "Runway",
        "featured",
        "Sandstone Oat",
        "#c7b2a1",
        "#473020",
        "coat",
        "/assets/products/beige_formal_blazer.jpg",
        47,
        640,
        json.dumps(["XS", "S", "M", "L"]),
        14,
        1,
    ),
    (
        "zara-satin-wrap-dress",
        "Draped Satin Wrap Midi Dress",
        "ZARA STUDIO",
        "Women Western",
        "Lustrous bias-cut satin weave",
        "Flattering V-neck wrap dress with tie waist and softly flared flutter cuffs.",
        154900,
        239900,
        "New Style",
        "recent",
        "Blush Rose",
        "#b56576",
        "#f4a261",
        "dress",
        "/assets/products/rose_floral_midi.jpg",
        46,
        815,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        19,
        1,
    ),
    (
        "zara-sculpted-tote",
        "Minimalist Architectural Buckle Tote",
        "ZARA STUDIO",
        "Accessories",
        "Pebbled vegan leather & brass trim",
        "Structured daily tote with detachable crossbody strap and interior zip organizer.",
        139900,
        219900,
        "Trending",
        "trending",
        "Espresso Tan",
        "#473020",
        "#bd8863",
        "tote",
        "/assets/products/accessories_collection.jpg",
        45,
        520,
        json.dumps(["ONE SIZE"]),
        22,
        0,
    ),
    (
        "hm-oversized-hoodie",
        "Relaxed Drop-Shoulder French Terry Hoodie",
        "H&M ESSENTIALS",
        "Active & Inners",
        "400gsm organic brushed cotton",
        "Boxy streetwear hoodie featuring double-lined hood and rib-knit cuffs.",
        179900,
        249900,
        "Bestseller",
        "trending",
        "Mocha Slate",
        "#5c4b43",
        "#e6ccb2",
        "hoodie",
        "/assets/products/tech_fleece_activewear.jpg",
        45,
        1490,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        36,
        1,
    ),
    (
        "hm-linen-resort-shirt",
        "Relaxed-Fit Pure Linen Resort Shirt",
        "H&M ESSENTIALS",
        "Men Formal & Casual",
        "Breathable washed European flax",
        "Easy camp-collar summer shirt crafted for coastal travel and weekend layering.",
        149900,
        219900,
        "New Drop",
        "recent",
        "Warm Taupe",
        "#8d7b68",
        "#473020",
        "shirt",
        "/assets/products/maroon_shirt_chinos.jpg",
        44,
        930,
        json.dumps(["S", "M", "L", "XL"]),
        29,
        0,
    ),
    (
        "hm-wide-cargo-jeans",
        "Loose Utility Carpenter Denim Jeans",
        "H&M ESSENTIALS",
        "Denim & Bottoms",
        "13oz rigid organic cotton denim",
        "Wide-leg carpenter cut with utility side pockets and reinforced triple stitching.",
        144900,
        219900,
        "Street",
        "trending",
        "Indigo Rinse",
        "#1e3a5f",
        "#bd8863",
        "denim",
        "/assets/products/selvedge_denim_outfit.jpg",
        46,
        1120,
        json.dumps(["30", "32", "34", "36"]),
        24,
        1,
    ),
    (
        "pe-nehru-jacket",
        "Textured Jacquard Bandhgala Nehru Jacket",
        "PETER ENGLAND",
        "Men Traditional",
        "Woven silk-blend jacquard",
        "Sleeveless tailored Bandhgala vest with antique metallic buttons and welt pocket.",
        164900,
        249900,
        "Festive",
        "featured",
        "Sandstone Gold",
        "#c7b2a1",
        "#473020",
        "vest",
        "/assets/products/royal_silk_sherwani.jpg",
        47,
        780,
        json.dumps(["38", "40", "42", "44"]),
        18,
        1,
    ),
    (
        "pe-checked-work-shirt",
        "Wrinkle-Free Micro-Check Executive Shirt",
        "PETER ENGLAND",
        "Men Formal & Casual",
        "Easy-care Giza cotton blend",
        "Crisp spread-collar formal shirt engineered for all-day crease resistance.",
        139900,
        199900,
        "30% Off",
        "trending",
        "Obsidian Slate",
        "#252525",
        "#bd8863",
        "shirt",
        "/assets/products/black_formal_shirt.jpg",
        45,
        1650,
        json.dumps(["S", "M", "L", "XL"]),
        42,
        0,
    ),
    (
        "biba-anarkali-suit",
        "Gota-Patti Festive Anarkali Suit Set",
        "BIBA",
        "Women Ethnic",
        "Flared Chanderi & organza dupatta",
        "Floor-grazing Anarkali kurta with gold gota-patti border, churidar, and printed dupatta.",
        184900,
        289900,
        "Festive",
        "featured",
        "Plum Espresso",
        "#4a2c3a",
        "#d4a373",
        "kurta",
        "/assets/products/velvet_festive_lehenga.jpg",
        48,
        1340,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        16,
        1,
    ),
    (
        "biba-cotton-coord-kurta",
        "Hand-Printed Festive Kurta & Dupatta Co-ord",
        "BIBA",
        "Women Ethnic",
        "100% breathable Cambric cotton",
        "Straight calf-length embroidered kurta paired with relaxed straight pants and airy dupatta.",
        139900,
        219900,
        "New Style",
        "recent",
        "Almond Cream",
        "#e8dfd5",
        "#8c5a3c",
        "kurta",
        "/assets/products/chikankari_kurta_set.jpg",
        46,
        1080,
        json.dumps(["S", "M", "L", "XL"]),
        25,
        0,
    ),
    (
        "puma-track-jacket",
        "Motorsport Woven Zip Track Jacket",
        "PUMA SPORT",
        "Active & Inners",
        "Lightweight wind-resistant ripstop",
        "Athletic full-zip track jacket with contrast piping and zippered side pockets.",
        174900,
        269900,
        "Sport",
        "featured",
        "Charcoal Slate",
        "#2b2d42",
        "#bd8863",
        "bomber",
        "/assets/products/tech_fleece_activewear.jpg",
        47,
        1210,
        json.dumps(["S", "M", "L", "XL"]),
        21,
        1,
    ),
    (
        "puma-training-cap",
        "DryCell Mesh-Panel Running Cap",
        "PUMA SPORT",
        "Accessories",
        "Moisture-wicking performance mesh",
        "Featherlight curved visor cap with reflective piping and adjustable hook-and-loop back.",
        89900,
        129900,
        "Active",
        "trending",
        "Warm Espresso",
        "#473020",
        "#bd8863",
        "cap",
        "/assets/products/accessories_collection.jpg",
        45,
        840,
        json.dumps(["ONE SIZE"]),
        45,
        0,
    ),
    (
        "fk-genz-oxblood-leather-shirt",
        "Oxblood Cropped Leather Zip Shacket",
        "FLIPKART GEN-Z MEN",
        "Men Formal & Casual",
        "AW '26 Gen-Z structured zip overshirt",
        "Deep burgundy-oxblood boxy cropped leatherette zip shacket styled for layered Gen-Z autumn-winter street fits.",
        149900,
        299900,
        "50% Off",
        "trending",
        "Oxblood Wine",
        "#5c242b",
        "#bd8863",
        "jacket",
        "/assets/products/black_formal_shirt.jpg",
        47,
        1420,
        json.dumps(["S", "M", "L", "XL"]),
        22,
        1,
    ),
    (
        "fk-genz-barrel-wash-jeans",
        "Washed Indigo Barrel-Fit Wide Jeans",
        "FLIPKART GEN-Z MEN",
        "Denim & Bottoms",
        "Relaxed barrel silhouette washed denim",
        "Mid-light vintage faded blue barrel-leg denim engineered with wide architectural drape and contrast seams.",
        119900,
        249900,
        "Min. 50% Off",
        "trending",
        "Vintage Indigo",
        "#2e4a70",
        "#d4a373",
        "denim",
        "/assets/products/selvedge_denim_outfit.jpg",
        46,
        1890,
        json.dumps(["30", "32", "34", "36"]),
        28,
        1,
    ),
    (
        "fk-genz-worldwide-jersey",
        "Worldwide 88 Oversized Mesh V-Neck Jersey",
        "FLIPKART GEN-Z MEN",
        "Active & Inners",
        "Mood Board Street Style relaxed jersey",
        "Forest green breathable mesh sports jersey with cream contrast V-collar trim and drop-shoulder relaxed fit.",
        89900,
        189900,
        "Street Style",
        "recent",
        "Forest Green",
        "#264635",
        "#f3ede7",
        "tee",
        "/assets/products/tech_fleece_activewear.jpg",
        47,
        1160,
        json.dumps(["S", "M", "L", "XL"]),
        34,
        1,
    ),
    (
        "fk-genz-raglan-varsity-tee",
        "Contrast Raglan Sleeve Varsity Oversized Tee",
        "FLIPKART GEN-Z MEN",
        "Active & Inners",
        "Heavyweight combed cotton streetwear tee",
        "Retro athletic raglan sleeve oversized t-shirt in crimson and warm ivory built for effortless everyday layering.",
        49900,
        129900,
        "Price Steal",
        "recent",
        "Crimson Ivory",
        "#8f2d38",
        "#e6ccb2",
        "tee",
        "/assets/products/maroon_shirt_chinos.jpg",
        45,
        2340,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        48,
        0,
    ),
    (
        "fk-genz-dusty-sage-korean-pants",
        "Dusty Sage Pleated Korean Relaxed Trousers",
        "FLIPKART GEN-Z MEN",
        "Denim & Bottoms",
        "Wide pleated Korean trouser cut",
        "Dusty sage double-pleated wide trousers inspired by AW '26 film-strip palettes with crisp tailored crease.",
        109900,
        229900,
        "Film Drop",
        "featured",
        "Dusty Sage",
        "#556b5d",
        "#c7b2a1",
        "trouser",
        "/assets/products/maroon_shirt_chinos.jpg",
        47,
        980,
        json.dumps(["30", "32", "34", "36"]),
        26,
        1,
    ),
    (
        "fk-genz-terracotta-knit-polo",
        "Red-Earth Textured Open-Collar Knit Polo",
        "FLIPKART GEN-Z MEN",
        "Men Formal & Casual",
        "Waffle-knit autumn resort polo",
        "Warm rust terracotta textured knit polo with open Johnny collar and breathable cotton-blend drape.",
        94900,
        199900,
        "Aura Fit",
        "recent",
        "Red Earth",
        "#a84a32",
        "#f3ede7",
        "polo",
        "/assets/products/maroon_shirt_chinos.jpg",
        46,
        790,
        json.dumps(["S", "M", "L", "XL"]),
        30,
        0,
    ),
    (
        "fk-genz-teal-camp-shirt",
        "Teal Cloud-Dancer Camp-Collar Linen Shirt",
        "FLIPKART GEN-Z MEN",
        "Men Formal & Casual",
        "Boxy cropped resort & winter-layer shirt",
        "Muted ocean-teal relaxed boxy shirt designed to pair effortlessly with cream Korean pleated trousers.",
        84900,
        179900,
        "Trending",
        "trending",
        "Ocean Teal",
        "#2b6777",
        "#f3ede7",
        "shirt",
        "/assets/products/black_formal_shirt.jpg",
        45,
        865,
        json.dumps(["S", "M", "L", "XL"]),
        32,
        0,
    ),
    (
        "fk-genz-indie-jacquard-kurta",
        "Indie-Core Jacquard Straight Men Kurta",
        "FLIPKART GEN-Z MEN",
        "Men Traditional",
        "Self-design textured festive kurta",
        "Contemporary straight-cut woven jacquard kurta crafted for Indie-Core wedding & festive layering under Rs.400.",
        39900,
        129900,
        "69% Off",
        "featured",
        "Sandstone Cream",
        "#c7b2a1",
        "#473020",
        "kurta",
        "/assets/products/royal_silk_sherwani.jpg",
        46,
        3120,
        json.dumps(["S", "M", "L", "XL", "XXL"]),
        50,
        1,
    ),
    (
        "fk-genz-doomsday-graphic-hoodie",
        "Doomsday Drop Heavyweight Graphic Hoodie",
        "FLIPKART GEN-Z MEN",
        "Active & Inners",
        "440gsm brushed urban fleece drop",
        "Boxy drop-shoulder graphic streetwear hoodie with double-layer hood and bold winter contrast chest print.",
        134900,
        279900,
        "New Drop",
        "featured",
        "Charcoal Espresso",
        "#2b2421",
        "#bd8863",
        "hoodie",
        "/assets/products/tech_fleece_activewear.jpg",
        48,
        1670,
        json.dumps(["S", "M", "L", "XL"]),
        24,
        1,
    ),
    (
        "fk-genz-cobalt-utility-bomber",
        "Electric Indigo Relaxed Utility Bomber Jacket",
        "FLIPKART GEN-Z MEN",
        "Men Formal & Casual",
        "Structured AW '26 urban outer layer",
        "Relaxed indigo-cobalt winter bomber jacket with metal zip hardware, utility sleeve pocket, and warm quilted lining.",
        164900,
        349900,
        "AW '26",
        "featured",
        "Electric Indigo",
        "#263c7a",
        "#d4a373",
        "bomber",
        "/assets/products/beige_formal_blazer.jpg",
        47,
        1040,
        json.dumps(["S", "M", "L", "XL"]),
        18,
        1,
    ),
]


class Transaction:
    """Unified parameterized query cursor across MySQL and SQLite."""

    def __init__(self, conn: Any, engine: str) -> None:
        self._conn = conn
        self._engine = engine
        if engine == "mysql":
            self._cursor = conn.cursor(dictionary=True)
        else:
            self._cursor = conn.cursor()

    def _adapt_sql(self, sql: str) -> str:
        if self._engine == "sqlite":
            return sql.replace("%s", "?")
        return sql

    def execute(self, sql: str, params: tuple[Any, ...] = ()) -> int:
        self._cursor.execute(self._adapt_sql(sql), params)
        return self._cursor.rowcount

    def fetchone(self, sql: str, params: tuple[Any, ...] = ()) -> dict[str, Any] | None:
        self._cursor.execute(self._adapt_sql(sql), params)
        row = self._cursor.fetchone()
        if row is None:
            return None
        return dict(row)

    def fetchall(self, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        self._cursor.execute(self._adapt_sql(sql), params)
        rows = self._cursor.fetchall()
        return [dict(row) for row in rows]

    @property
    def lastrowid(self) -> int:
        return int(self._cursor.lastrowid)

    def close(self) -> None:
        self._cursor.close()


class Database:
    """Database manager supporting MySQL and SQLite backends."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.engine = settings.db_engine

    def _connect(self) -> Any:
        if self.engine == "mysql":
            try:
                import mysql.connector  # type: ignore[import-not-found]
            except ImportError as exc:
                raise RuntimeError(
                    "DB_ENGINE=mysql requires 'mysql-connector-python'. "
                    "Install requirements.txt or use DB_ENGINE=sqlite."
                ) from exc

            return mysql.connector.connect(
                host=self.settings.mysql_host,
                port=self.settings.mysql_port,
                user=self.settings.mysql_user,
                password=self.settings.mysql_password,
                database=self.settings.mysql_database,
                autocommit=False,
                charset="utf8mb4",
                use_unicode=True,
            )

        self.settings.sqlite_path.parent.mkdir(parents=True, exist_ok=True)
        conn = sqlite3.connect(self.settings.sqlite_path, timeout=15.0)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON")
        conn.execute("PRAGMA journal_mode = WAL")
        return conn

    @contextmanager
    def transaction(self) -> Iterator[Transaction]:
        conn = self._connect()
        tx = Transaction(conn, self.engine)
        try:
            yield tx
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            tx.close()
            conn.close()

    def init_schema(self) -> None:
        if self.engine == "mysql":
            with self.transaction() as tx:
                tx.fetchone("SELECT 1 AS ok")
            return

        with self.transaction() as tx:
            for stmt in SQLITE_SCHEMA_STATEMENTS:
                tx.execute(stmt)

            user_cols = {
                row["name"] for row in tx.fetchall("PRAGMA table_info(users)")
            }
            if "phone" not in user_cols:
                tx.execute(
                    "ALTER TABLE users ADD COLUMN phone TEXT DEFAULT NULL"
                )
            if "accepted_terms_at" not in user_cols:
                tx.execute(
                    "ALTER TABLE users ADD COLUMN accepted_terms_at TEXT DEFAULT NULL"
                )

            cols = {
                row["name"] for row in tx.fetchall("PRAGMA table_info(products)")
            }
            if "brand_line" not in cols:
                tx.execute(
                    "ALTER TABLE products ADD COLUMN brand_line TEXT NOT NULL DEFAULT 'STYLE POINTS'"
                )
            if "mrp_cents" not in cols:
                tx.execute(
                    "ALTER TABLE products ADD COLUMN mrp_cents INTEGER DEFAULT NULL"
                )
            if "section_tag" not in cols:
                tx.execute(
                    "ALTER TABLE products ADD COLUMN section_tag TEXT NOT NULL DEFAULT 'featured'"
                )
            if "is_active" not in cols:
                tx.execute(
                    "ALTER TABLE products ADD COLUMN is_active INTEGER NOT NULL DEFAULT 1"
                )
            if "image_url" not in cols:
                tx.execute(
                    "ALTER TABLE products ADD COLUMN image_url TEXT DEFAULT NULL"
                )
            if "rating_tenths" not in cols:
                tx.execute(
                    "ALTER TABLE products ADD COLUMN rating_tenths INTEGER NOT NULL DEFAULT 45"
                )
            if "reviews_count" not in cols:
                tx.execute(
                    "ALTER TABLE products ADD COLUMN reviews_count INTEGER NOT NULL DEFAULT 120"
                )
            tx.execute(
                "CREATE INDEX IF NOT EXISTS idx_products_brand ON products(brand_line)"
            )

            # Deactivate or remove legacy sample rows when upgrading to the Style Points catalog
            for legacy_slug in LEGACY_SLUGS:
                row = tx.fetchone(
                    "SELECT id FROM products WHERE slug = %s", (legacy_slug,)
                )
                if row:
                    used = tx.fetchone(
                        "SELECT 1 AS found FROM order_items WHERE product_id = %s LIMIT 1",
                        (row["id"],),
                    )
                    if not used:
                        tx.execute(
                            "DELETE FROM products WHERE id = %s", (row["id"],)
                        )
                    else:
                        tx.execute(
                            "UPDATE products SET is_active = 0, featured = 0 WHERE id = %s",
                            (row["id"],),
                        )

            for cat in SEED_CATEGORIES:
                tx.execute(
                    """
                    INSERT OR IGNORE INTO categories (
                      slug, name, subtitle, garment_type, image_url, display_order
                    ) VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    cat,
                )

            for br in SEED_BRANDS:
                tx.execute(
                    """
                    INSERT OR IGNORE INTO brands (
                      slug, name, tagline, description, official_url, site_label
                    ) VALUES (%s, %s, %s, %s, %s, %s)
                    """,
                    br,
                )

            for item in SEED_PRODUCTS:
                tx.execute(
                    """
                    INSERT OR IGNORE INTO products (
                      slug, name, brand_line, category, tagline, description,
                      price_cents, mrp_cents, badge, section_tag, color_name,
                      color_hex, accent_hex, garment_type, image_url,
                      rating_tenths, reviews_count, sizes_json, stock, featured
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    item,
                )
                tx.execute(
                    """
                    UPDATE products
                    SET price_cents = %s, mrp_cents = %s, badge = %s,
                        image_url = %s, rating_tenths = %s, reviews_count = %s
                    WHERE slug = %s
                    """,
                    (item[6], item[7], item[8], item[14], item[15], item[16], item[0]),
                )
