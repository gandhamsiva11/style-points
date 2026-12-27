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
    # Replaced copy-type duplicate clothes removed in v2.7
    "sp-emerald-maxi-dress",
    "manyavar-cotton-kurta",
    "raymond-slim-trousers",
    "allen-solly-chevron-shirt",
    "allen-solly-mercerized-polo",
    "sp-slim-casual-trouser",
    "levis-trucker-jacket",
    "nike-dri-track-pants",
    "sp-thermal-camisole-set",
    "nike-heritage-cap",
    "raymond-acetate-frames",
    "zara-belted-trench",
    "zara-satin-wrap-dress",
    "zara-sculpted-tote",
    "hm-oversized-hoodie",
    "hm-linen-resort-shirt",
    "hm-wide-cargo-jeans",
    "pe-checked-work-shirt",
    "biba-anarkali-suit",
    "biba-cotton-coord-kurta",
    "puma-track-jacket",
    "puma-training-cap",
    "fk-genz-barrel-wash-jeans",
    "fk-genz-worldwide-jersey",
    "fk-genz-dusty-sage-korean-pants",
    "fk-genz-terracotta-knit-polo",
    "fk-genz-teal-camp-shirt",
    "fk-genz-indie-jacquard-kurta",
    "fk-genz-doomsday-graphic-hoodie",
    "fk-genz-cobalt-utility-bomber",
    "fk-winter-espresso-overcoat",
    "fk-winter-check-muffler",
    "wildcraft-fullsleeve-sweatshirt",
    "bata-token-black-laceup",
    "rockfield-buckle-loafer",
)

SEED_CATEGORIES: list[tuple[Any, ...]] = [
    ("women-ethnic", "Women Ethnic", "Sarees & Kurtis", "saree", "/assets/products/chanderi_silk_saree.jpg", 1),
    ("women-western", "Women Western", "Maxi & Midi Dresses", "dress", "/assets/products/white_floral_maxi.jpg", 2),
    ("men-formal-casual", "Men Formal & Casual", "Blazers & Shirts", "blazer", "/assets/products/beige_formal_blazer.jpg", 3),
    ("men-traditional", "Men Traditional", "Kurtas & Sherwanis", "kurta", "/assets/products/royal_silk_sherwani.jpg", 4),
    ("denim-bottoms", "Denim & Bottoms", "Jeans & Trousers", "denim", "/assets/products/selvedge_denim_outfit.jpg", 5),
    ("active-inners", "Active & Inners", "Sport & Thermals", "hoodie", "/assets/products/tech_fleece_activewear.jpg", 6),
    ("accessories", "Accessories", "Totes, Caps & Frames", "tote", "/assets/products/accessories_collection.jpg", 7),
    ("watches", "Watches", "Chronograph & Analog", "watch", "/assets/products/mens_watches.jpg", 8),
    ("winter-store", "Winter Store", "Sweaters, Coats & Knits", "sweater", "/assets/products/winter_store_knitwear.jpg", 9),
    ("jackets-sweatshirts", "Jackets & Sweatshirts", "Bombers & Fleece Crews", "jacket", "/assets/products/winter_jackets_sweatshirts.jpg", 10),
    ("formal-shoes", "Formal Shoes", "Oxfords, Derbies & Loafers", "shoe", "/assets/products/mens_formal_shoes.jpg", 11),
    ("sports-shoes", "Sports Shoes", "Running & Training Kicks", "shoe", "/assets/products/nike_revolution_sports_shoes.jpg", 12),
    ("college-travel-bags", "College & Travel Bags", "Backpacks & Duffels", "tote", "/assets/products/skybags_college_backpack.jpg", 13),
    ("tshirts-streetwear", "T-Shirts & Streetwear", "Doomsday & Oversized Tees", "tee", "/assets/products/doomsday_oversized_drop_tee.jpg", 14),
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
    ("curren-watches", "CURREN & LOUIS DEVIN", "Men's Watches · Flipkart Popularity Pick", "Chronograph quartz watches, two-tone emerald straps, and dress analog dials by Curren, Louis Devin, SKMEI, Fogg & Daniel Radcliffe.", "https://www.flipkart.com/watches/pr?sid=r18%2Cf13&sort=popularity&p%5B%5D=facets.ideal_for%255B%255D%3DMen&param=4579", "flipkart.com/watches"),
    ("flipkart-winter-store", "FLIPKART WINTER STORE", "Winter Store · Knitwear, Overcoats & Warm Sets", "Ribbed pullovers, wool-blend winter overcoats, cozy mufflers, and cold-weather essentials curated from Flipkart Winter Store.", "https://www.flipkart.com/ls-bf-winter-at-store?param=89876567", "flipkart.com/winter-store"),
    ("wrogn-metronaut", "WROGN & METRONAUT", "Jackets & Sweatshirts · Flipkart Winter Wear", "Solid casual bomber jackets, colorblock zip layers, and heavyweight fleece sweatshirts from Wrogn, Metronaut, Wildcraft & Force NXT.", "https://www.flipkart.com/clothing-and-accessories/winter-wear/~cs-63f0r16b4e/pr?sid=clo%2Cqvw&collection-tab-name=Jackets%2C+Swearshirts&param=2435", "flipkart.com/jackets-sweatshirts"),
    ("bata-liberty", "BATA & LIBERTY", "Men's Formal Shoes · Flipkart Footwear Collection", "Tan PU-sole Oxfords, black leather token Derbies, and metal-buckle slip-on formal loafers from Bata, Liberty Fortune & Rockfield.", "https://www.flipkart.com/mens-footwear/mens-formal-shoes/pr?sid=osp%2Ccil%2Cssb&param=wj432w", "flipkart.com/formal-shoes"),
    ("ap-royale", "AP ROYALE", "Octagonal Steel & Statement Horology", "Architectural octagonal bezels and brushed steel chronographs curated under Rs.2,000.", "https://www.flipkart.com/watches/pr?sid=r18%2Cf13&sort=popularity", "flipkart.com/watches"),
    ("fastrack", "FASTRACK", "Youth Sport Chronographs & Analog Dials", "Bold Fastrack silicon-strap chronographs, matte dials, and everyday campus watches.", "https://www.fastrack.in/", "fastrack.in"),
    ("campus-sparx", "CAMPUS & SPARX", "Performance Sports Shoes & Court Sneakers", "Cushioned foam-sole runners and breathable mesh court trainers built for all-day movement.", "https://www.campusshoes.com/", "campusshoes.com"),
    ("skybags", "SKYBAGS", "College Backpacks & Laptop Campus Packs", "Ergonomic 32L college laptop backpacks with water-resistant zippers and organizer pockets.", "https://skybags.co.in/", "skybags.co.in"),
    ("american-tourister", "AMERICAN TOURISTER", "Cabin Travel Duffels & Weekend Carry-Ons", "Lightweight 45L cabin duffel bags and travel carry-ons engineered for road trips and flights.", "https://www.americantourister.in/", "americantourister.in"),
    ("wildcraft", "WILDCRAFT", "Rugged Campus Rucksacks & Trek Travel Gear", "Weather-resistant multi-pocket rucksacks for college trips, hostel travel, and weekend treks.", "https://wildcraft.com/", "wildcraft.com"),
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
        "zara-sage-linen-trench",
        "Sage Double-Breasted Belted Linen Trench Coat",
        "ZARA STUDIO",
        "Women Western",
        "Tailored European linen-cotton",
        "Longline sage-olive belted trench silhouette with storm lapel, horn buttons, and fluid tailored drape.",
        189900,
        299900,
        "Runway",
        "featured",
        "Olive Sage",
        "#556b5d",
        "#473020",
        "coat",
        "/assets/products/zara_sage_linen_trench.jpg",
        48,
        840,
        json.dumps(["XS", "S", "M", "L"]),
        14,
        1,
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
        "biba-mustard-banarasi-suit",
        "Mustard Banarasi Silk Organza Kurta Suit",
        "BIBA",
        "Women Ethnic",
        "Woven zari organza dupatta set",
        "Radiant mustard Banarasi silk-organza straight kurta suit paired with tailored trousers and zari dupatta.",
        174900,
        289900,
        "New Style",
        "recent",
        "Marigold Mustard",
        "#d49b27",
        "#473020",
        "kurta",
        "/assets/products/biba_mustard_banarasi_suit.jpg",
        48,
        1140,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        18,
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
        "pe-nehru-jacket",
        "Charcoal Jacquard Bandhgala Nehru Jacket",
        "PETER ENGLAND",
        "Men Traditional",
        "Woven silk-blend jacquard",
        "Sleeveless tailored charcoal Bandhgala vest with antique metallic buttons and structured welt pocket.",
        164900,
        249900,
        "Festive",
        "featured",
        "Charcoal Slate",
        "#36393f",
        "#bd8863",
        "vest",
        "/assets/products/charcoal_nehru_jacket.jpg",
        47,
        920,
        json.dumps(["38", "40", "42", "44"]),
        18,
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
        "trending",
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
        "hm-sand-linen-shirt",
        "Sand Relaxed-Fit European Linen Resort Shirt",
        "H&M ESSENTIALS",
        "Men Formal & Casual",
        "Breathable washed European flax",
        "Easy camp-collar summer shirt crafted in sand-beige flax linen for travel and relaxed layering.",
        139900,
        219900,
        "New Drop",
        "recent",
        "Warm Sand",
        "#c7b2a1",
        "#473020",
        "shirt",
        "/assets/products/hm_sand_linen_shirt.jpg",
        45,
        930,
        json.dumps(["S", "M", "L", "XL"]),
        26,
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
        "/assets/products/oxblood_leather_shacket.jpg",
        47,
        1420,
        json.dumps(["S", "M", "L", "XL"]),
        22,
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
        "sp-khaki-cargo-joggers",
        "Olive Sand Tapered Utility Cargo Trousers",
        "STYLE POINTS",
        "Denim & Bottoms",
        "Stretch organic cotton twill",
        "Multi-pocket tapered olive cargo trousers engineered for comfort, structure, and clean urban silhouette.",
        119900,
        199900,
        "Trending",
        "trending",
        "Olive Khaki",
        "#5b6149",
        "#473020",
        "trouser",
        "/assets/products/olive_utility_cargos.jpg",
        46,
        1540,
        json.dumps(["30", "32", "34", "36", "38"]),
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
        "fk-genz-raglan-varsity-tee",
        "Contrast Raglan Sleeve Varsity Oversized Tee",
        "FLIPKART GEN-Z MEN",
        "T-Shirts & Streetwear",
        "Heavyweight combed cotton streetwear tee",
        "Retro athletic raglan sleeve oversized t-shirt in cream and espresso brown built for everyday layering.",
        49900,
        129900,
        "Price Steal",
        "recent",
        "Cream Espresso",
        "#473020",
        "#e6ccb2",
        "tee",
        "/assets/products/raglan_varsity_tee.jpg",
        45,
        2340,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        48,
        0,
    ),
    (
        "puma-olive-track-jacket",
        "Forest Olive Motorsport Ripstop Track Jacket",
        "PUMA SPORT",
        "Active & Inners",
        "Lightweight wind-resistant ripstop",
        "Athletic olive & cream zip track jacket with contrast shoulder panels and zippered pockets.",
        164900,
        269900,
        "Sport",
        "trending",
        "Forest Olive",
        "#384b3a",
        "#e6ccb2",
        "bomber",
        "/assets/products/olive_track_jacket.jpg",
        47,
        1210,
        json.dumps(["S", "M", "L", "XL"]),
        22,
        1,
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
        "curren-emerald-chrono-watch",
        "Curren Emerald Dial Chronograph Men Watch",
        "CURREN & LOUIS DEVIN",
        "Watches",
        "Two-tone brushed gold & steel bracelet",
        "Multi-subdial quartz chronograph watch with emerald-charcoal dial and water-resistant steel strap.",
        149900,
        349900,
        "57% Off",
        "featured",
        "Emerald Gold",
        "#1f4d3b",
        "#bd8863",
        "watch",
        "/assets/products/mens_watches.jpg",
        46,
        3840,
        json.dumps(["ONE SIZE"]),
        28,
        1,
    ),
    (
        "louis-devin-analog-watch",
        "Louis Devin Rose-Espresso Analog Dress Watch",
        "CURREN & LOUIS DEVIN",
        "Watches",
        "Slim minimalist formal analog dial",
        "Rose-gold case men's watch with clean ivory dial and stitched espresso leather strap.",
        79900,
        259900,
        "69% Off",
        "trending",
        "Espresso Rose",
        "#473020",
        "#d4a373",
        "watch",
        "/assets/products/rosegold_espresso_watch.jpg",
        46,
        2910,
        json.dumps(["ONE SIZE"]),
        35,
        0,
    ),
    (
        "skmei-daniel-men-watch",
        "SKMEI Dual-Time Matte Gunmetal Watch",
        "CURREN & LOUIS DEVIN",
        "Watches",
        "Popular budget sporty analog watch",
        "Brushed gunmetal steel chronograph quartz timepiece with luminous hands under Rs.550.",
        54900,
        199900,
        "73% Off",
        "recent",
        "Gunmetal Steel",
        "#2f3237",
        "#bd8863",
        "watch",
        "/assets/products/gunmetal_quartz_watch.jpg",
        45,
        5120,
        json.dumps(["ONE SIZE"]),
        42,
        0,
    ),
    (
        "fk-winter-camel-knit",
        "Camel Ribbed Merino-Blend Winter Pullover",
        "FLIPKART WINTER STORE",
        "Winter Store",
        "Cozy fisherman ribbed crew sweater",
        "Soft oatmeal-camel winter knit pullover engineered for warm cold-weather layering without bulk.",
        119900,
        249900,
        "52% Off",
        "featured",
        "Oatmeal Camel",
        "#c7b2a1",
        "#473020",
        "sweater",
        "/assets/products/winter_store_knitwear.jpg",
        47,
        1780,
        json.dumps(["S", "M", "L", "XL"]),
        24,
        1,
    ),
    (
        "wrogn-espresso-bomber",
        "Wrogn Espresso Solid Casual Winter Jacket",
        "WROGN & METRONAUT",
        "Jackets & Sweatshirts",
        "Zip-front wind-resistant winter bomber",
        "Tailored espresso-brown full-zip casual winter jacket with rib-knit collar, cuffs, and side pockets.",
        179900,
        399900,
        "55% Off",
        "featured",
        "Espresso Brown",
        "#473020",
        "#bd8863",
        "jacket",
        "/assets/products/winter_jackets_sweatshirts.jpg",
        46,
        2650,
        json.dumps(["S", "M", "L", "XL"]),
        20,
        1,
    ),
    (
        "metronaut-fleece-sweatshirt",
        "Metronaut Stone Heavyweight Crew Sweatshirt",
        "WROGN & METRONAUT",
        "Jackets & Sweatshirts",
        "360gsm brushed winter fleece pullover",
        "Warm stone-beige fleece crewneck sweatshirt designed for crisp daily wear and layered street outfits.",
        47800,
        149900,
        "68% Off",
        "trending",
        "Stone Beige",
        "#d4c3b3",
        "#473020",
        "hoodie",
        "/assets/products/stone_crew_sweatshirt.jpg",
        45,
        3420,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        45,
        1,
    ),
    (
        "liberty-fortune-tan-oxford",
        "Liberty Fortune Tan PU-Sole Formal Oxford Shoes",
        "BATA & LIBERTY",
        "Formal Shoes",
        "Lightweight tan brogue-cap lace-ups",
        "Burnished cognac-tan leatherette formal Oxford dress shoes with cushioned insole and lightweight PU sole.",
        110900,
        219900,
        "49% Off",
        "featured",
        "Burnished Tan",
        "#9c5a2d",
        "#473020",
        "shoe",
        "/assets/products/mens_formal_shoes.jpg",
        46,
        3180,
        json.dumps(["7", "8", "9", "10", "11"]),
        25,
        1,
    ),
    (
        "nike-revolution-running-shoes",
        "Nike Revolution Air-Cushion Sports Shoes",
        "NIKE ACTIVE",
        "Sports Shoes",
        "Breathable knit air-cushion running sneakers",
        "Plush foam midsole running sports shoes with espresso-sand mesh upper and responsive heel cushion.",
        179900,
        299900,
        "Bestseller",
        "featured",
        "Espresso Sand",
        "#272422",
        "#bd8863",
        "shoe",
        "/assets/products/nike_revolution_sports_shoes.jpg",
        48,
        3920,
        json.dumps(["7", "8", "9", "10", "11"]),
        26,
        1,
    ),
    (
        "puma-nitro-sprint-sneakers",
        "Puma Nitro Knit Training Sports Shoes",
        "PUMA SPORT",
        "Sports Shoes",
        "Lightweight agility gym & track trainers",
        "Engineered olive-knit upper paired with high-traction amber gum sole for running and gym sessions.",
        169900,
        279900,
        "Sport",
        "trending",
        "Olive Mocha",
        "#384b3a",
        "#bd8863",
        "shoe",
        "/assets/products/puma_nitro_sports_shoes.jpg",
        47,
        2450,
        json.dumps(["7", "8", "9", "10", "11"]),
        24,
        1,
    ),
    (
        "campus-orbit-court-shoes",
        "Campus Orbit Cloud Running Sneakers",
        "CAMPUS & SPARX",
        "Sports Shoes",
        "Cloud-foam memory insole sports sneakers",
        "Everyday lightweight court and running sneakers with shock-absorbing heel pad under Rs.1,200.",
        119900,
        229900,
        "48% Off",
        "recent",
        "Sand Caramel",
        "#ebe1d6",
        "#9c5a2d",
        "shoe",
        "/assets/products/campus_orbit_sports_shoes.jpg",
        46,
        4210,
        json.dumps(["6", "7", "8", "9", "10", "11"]),
        35,
        0,
    ),
    (
        "ap-royal-oak-chrono-watch",
        "AP Royale Octagon Brushed Steel Watch",
        "AP ROYALE",
        "Watches",
        "Iconic 8-screw brushed steel octagon bezel",
        "Luxury-inspired AP Royale brushed stainless steel chronograph watch with emerald tapisserie dial.",
        194900,
        499900,
        "61% Off",
        "featured",
        "Emerald Steel",
        "#1e3229",
        "#d4a373",
        "watch",
        "/assets/products/ap_royal_oak_watch.jpg",
        48,
        3680,
        json.dumps(["ONE SIZE"]),
        20,
        1,
    ),
    (
        "fastrack-styler-chrono-watch",
        "Fastrack Styler Slate Silicone Chrono Watch",
        "FASTRACK",
        "Watches",
        "Youth sport water-resistant quartz dial",
        "Fastrack signature matte gunmetal chronograph dial paired with soft comfort silicone strap.",
        139900,
        249900,
        "44% Off",
        "trending",
        "Slate Red",
        "#252525",
        "#c43b31",
        "watch",
        "/assets/products/fastrack_styler_watch.jpg",
        47,
        4890,
        json.dumps(["ONE SIZE"]),
        32,
        1,
    ),
    (
        "allen-solly-chrono-dress-watch",
        "Allen Solly Heritage Roman Steel Dress Watch",
        "ALLEN SOLLY",
        "Watches",
        "Rose-gold bezel & stitched espresso strap",
        "Refined Allen Solly work-to-evening dress watch featuring mineral glass and crocodile-grain leather band.",
        124900,
        279900,
        "55% Off",
        "recent",
        "Espresso Gold",
        "#5c3621",
        "#bd8863",
        "watch",
        "/assets/products/allen_solly_dress_watch.jpg",
        46,
        2140,
        json.dumps(["ONE SIZE"]),
        28,
        0,
    ),
    (
        "skybags-campus-laptop-backpack",
        "Skybags Brat 32L College Laptop Backpack",
        "SKYBAGS",
        "College & Travel Bags",
        "Padded 16-inch laptop sleeve & 3 compartments",
        "Durable water-resistant navy & camel college backpack with ergonomic shoulder straps and front organizer.",
        109900,
        229900,
        "52% Off",
        "featured",
        "Navy Camel",
        "#263c5a",
        "#bd8863",
        "tote",
        "/assets/products/skybags_college_backpack.jpg",
        47,
        5420,
        json.dumps(["32L FREE"]),
        38,
        1,
    ),
    (
        "american-tourister-duffel-bag",
        "American Tourister Crest Cabin Travel Duffel Bag",
        "AMERICAN TOURISTER",
        "College & Travel Bags",
        "45L weekend cabin & gym travel duffel",
        "Structured espresso-and-camel travel duffel with detachable padded strap and quick-access passport pocket.",
        169900,
        349900,
        "51% Off",
        "trending",
        "Espresso Tan",
        "#473020",
        "#bd8863",
        "tote",
        "/assets/products/american_tourister_travel_duffel.jpg",
        48,
        3190,
        json.dumps(["45L CABIN"]),
        22,
        1,
    ),
    (
        "wildcraft-rucksack-travel-pack",
        "Wildcraft Wiki 45L Travel & Campus Rucksack",
        "WILDCRAFT",
        "College & Travel Bags",
        "All-weather trek & college travel pack",
        "Spacious olive green top-hood travel rucksack with twin compression buckles and ventilated back panel.",
        149900,
        289900,
        "48% Off",
        "recent",
        "Forest Olive",
        "#3a5a40",
        "#c7b2a1",
        "tote",
        "/assets/products/wildcraft_travel_rucksack.jpg",
        46,
        2870,
        json.dumps(["45L PACK"]),
        24,
        0,
    ),
    (
        "doomsday-oversized-drop-tee",
        "Doomsday 26 Oversized Street Drop T-Shirt",
        "FLIPKART GEN-Z MEN",
        "T-Shirts & Streetwear",
        "280gsm Doomsday glitch print boxy tee",
        "Heavyweight drop-shoulder charcoal black street t-shirt from the Doomsday & Street Drop collection.",
        64900,
        149900,
        "Street Drop",
        "trending",
        "Charcoal Glitch",
        "#231f1d",
        "#bd8863",
        "tee",
        "/assets/products/doomsday_oversized_drop_tee.jpg",
        48,
        3650,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        40,
        1,
    ),
    (
        "wrogn-acidwash-street-tee",
        "Wrogn Acid-Wash Espresso Street T-Shirt",
        "WROGN & METRONAUT",
        "T-Shirts & Streetwear",
        "Vintage enzyme-washed oversized street tee",
        "Relaxed boxy fit Wrogn street drop t-shirt in washed espresso cotton with crisp high-density back print.",
        59900,
        139900,
        "57% Off",
        "recent",
        "Washed Espresso",
        "#5c4438",
        "#f7f4ef",
        "tee",
        "/assets/products/wrogn_acidwash_street_tee.jpg",
        46,
        2280,
        json.dumps(["S", "M", "L", "XL"]),
        36,
        0,
    ),
    (
        "hm-heavyweight-rib-tee",
        "H&M Essentials 260gsm Boxy Mocha T-Shirt",
        "H&M ESSENTIALS",
        "T-Shirts & Streetwear",
        "Dense organic cotton wide-neck street tee",
        "Clean minimalist sand-mocha boxy t-shirt crafted from 260gsm combed cotton for effortless street layering.",
        69900,
        129900,
        "New Drop",
        "recent",
        "Sand Mocha",
        "#d6c3b1",
        "#473020",
        "tee",
        "/assets/products/hm_heavyweight_box_tee.jpg",
        45,
        1920,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        44,
        0,
    ),
    (
        "doomsday-quilted-puffer-jacket",
        "Doomsday Matte Espresso Quilted Puffer Jacket",
        "FLIPKART GEN-Z MEN",
        "Jackets & Sweatshirts",
        "High-neck baffled winter street puffer jacket",
        "Insulated matte espresso-black Doomsday street puffer jacket built for bold winter layering under Rs.1,800.",
        179900,
        399900,
        "55% Off",
        "featured",
        "Matte Espresso",
        "#2b2421",
        "#bd8863",
        "jacket",
        "/assets/products/doomsday_quilted_puffer.jpg",
        48,
        2940,
        json.dumps(["S", "M", "L", "XL"]),
        20,
        1,
    ),
    (
        "puma-varsity-street-bomber",
        "Puma Varsity Olive & Cream Street Jacket",
        "PUMA SPORT",
        "Jackets & Sweatshirts",
        "Contrast sleeve snap-front varsity bomber",
        "Retro college varsity bomber jacket with cream sleeves, olive Melton wool body, and ribbed striped cuffs.",
        164900,
        349900,
        "Street Edit",
        "trending",
        "Olive Cream",
        "#3a4b3d",
        "#bd8863",
        "bomber",
        "/assets/products/puma_varsity_street_bomber.jpg",
        47,
        2410,
        json.dumps(["S", "M", "L", "XL"]),
        25,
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
                self._sync_catalog(tx)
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
            self._sync_catalog(tx)

    def _sync_catalog(self, tx: Transaction) -> None:
        """Remove copy-type legacy slugs and keep categories, brands, and unique clothes synced."""
        ignore_clause = "IGNORE" if self.engine == "mysql" else "OR IGNORE"

        # Deactivate or remove legacy / duplicate sample rows cleanly without breaking orders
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
                f"""
                INSERT {ignore_clause} INTO categories (
                  slug, name, subtitle, garment_type, image_url, display_order
                ) VALUES (%s, %s, %s, %s, %s, %s)
                """,
                cat,
            )
            tx.execute(
                "UPDATE categories SET subtitle = %s, image_url = %s WHERE slug = %s",
                (cat[2], cat[4], cat[0]),
            )

        for br in SEED_BRANDS:
            tx.execute(
                f"""
                INSERT {ignore_clause} INTO brands (
                  slug, name, tagline, description, official_url, site_label
                ) VALUES (%s, %s, %s, %s, %s, %s)
                """,
                br,
            )

        for item in SEED_PRODUCTS:
            tx.execute(
                f"""
                INSERT {ignore_clause} INTO products (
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
                SET name = %s, brand_line = %s, category = %s, tagline = %s,
                    description = %s, price_cents = %s, mrp_cents = %s, badge = %s,
                    section_tag = %s, color_name = %s, color_hex = %s, accent_hex = %s,
                    garment_type = %s, image_url = %s, rating_tenths = %s,
                    reviews_count = %s, sizes_json = %s, featured = %s, is_active = 1
                WHERE slug = %s
                """,
                (
                    item[1],
                    item[2],
                    item[3],
                    item[4],
                    item[5],
                    item[6],
                    item[7],
                    item[8],
                    item[9],
                    item[10],
                    item[11],
                    item[12],
                    item[13],
                    item[14],
                    item[15],
                    item[16],
                    item[17],
                    item[19],
                    item[0],
                ),
            )
