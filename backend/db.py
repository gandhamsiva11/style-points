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
      specs_json TEXT DEFAULT NULL,
      manufacturer_json TEXT DEFAULT NULL,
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
    ("women-sarees", "Women Sarees", "Kanjeevaram, Organza & Handloom", "saree", "/assets/products/nalli_crimson_silk_saree.jpg", 15),
    ("women-shirts", "Women Shirts", "Poplin & Striped Tailored Tops", "shirt", "/assets/products/mango_white_poplin_shirt.jpg", 16),
    ("women-jeans", "Women Jeans", "High-Rise Wide-Leg & Straight Denim", "denim", "/assets/products/only_wideleg_women_jeans.jpg", 17),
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
    ("asics", "ASICS", "GEL-Cushioned Running & Track Footwear", "Breathable mesh GEL-cushion running shoes built for long-distance stability and road runs.", "https://www.asics.com/in/", "asics.com/in"),
    ("reebok", "REEBOK", "Classic Leather Retro & Court Trainers", "Clean heritage leather and suede classic runners with sculpted EVA cushioning.", "https://reebok.abfrl.in/", "reebok.abfrl.in"),
    ("new-balance", "NEW BALANCE", "Heritage Suede Runners & Street Sneakers", "574-inspired tonal suede and ripstop mesh sneakers engineered for daily comfort.", "https://www.newbalance.com/", "newbalance.com"),
    ("lotto", "LOTTO", "Italian Sport Mesh & Turf Footwear", "Lightweight knitted running shoes and cushioned EVA athletic trainers.", "https://www.lottosport.in/", "lottosport.in"),
    ("asian", "ASIAN", "High-Top Chunky Sneakers & Value Runners", "Street-ready textured chunky high-tops and dual-density memory foam sneakers under Rs.699.", "https://www.asianfootwears.com/", "asianfootwears.com"),
    ("converse", "CONVERSE", "Original Canvas Chuck Low & High-Tops", "Timeless heavy canvas sneakers with Ortholite insole and vulcanized rubber toe cap.", "https://www.converse.in/", "converse.in"),
    ("sg", "SG", "Pro Cricket Studded & Turf Sports Shoes", "Lightweight ventilated cricket and turf trainers by Sanspareils Greenlands.", "https://shop.teamsg.in/", "teamsg.in"),
    ("nivia", "NIVIA", "Badminton, Turf & Indoor Court Footwear", "High-grip non-marking mesh court shoes engineered for fast lateral agility.", "https://www.niviasports.com/", "niviasports.com"),
    ("vector-x", "VECTOR X", "Indoor Gum-Sole Court & Futsal Trainers", "Breathable synthetic court shoes with herringbone non-marking gum outsoles.", "https://www.vector-x.com/", "vector-x.com"),
    ("dsc", "DSC", "Fearless Cricket & Multi-Sport Runners", "Lightweight breathable neon-trimmed cricket and athletic field trainers by Delux Sports.", "https://www.dsc-cricket.com/", "dsc-cricket.com"),
    ("vero-moda", "VERO MODA", "European Women Western Dresses & Tailored Shirts", "Clean modern silhouettes, pleated wrap midi dresses, and oversized striped cotton shirts for women.", "https://www.veromoda.in/", "veromoda.in"),
    ("only-denim", "ONLY", "Women's Vintage Wide-Leg Denim & Casuals", "High-rise vintage wash wide-leg jeans and casual everyday women's fashion under Rs.2,000.", "https://www.only.in/", "only.in"),
    ("mango-women", "MANGO", "Mediterranean Women Tailoring, Blazers & Poplin", "Structured monochrome studio blazers and organic combed poplin shirts designed for modern women.", "https://shop.mango.com/in", "shop.mango.com/in"),
    ("and-design", "AND", "Anita Dongre Contemporary Women Eveningwear", "Sleek satin bias-cut cocktail dresses and refined city eveningwear silhouettes.", "https://www.andindia.com/", "andindia.com"),
    ("w-for-woman", "W FOR WOMAN", "Modern Indian Women Traditional Kurtas & Sets", "Crimson thread-embroidered traditional kurtas and coordinated ethnic bottoms for festive and office wear.", "https://wforwoman.com/", "wforwoman.com"),
    ("global-desi", "GLOBAL DESI", "Boho-Chic Indian Women Traditional Kurtas", "Indigo block-printed ethnic kurtis and artisanal mirror-accented dupattas.", "https://www.globaldesi.in/", "globaldesi.in"),
    ("soch-ethnic", "SOCH", "Signature Women Traditional Suits & Organza Sarees", "Teal embroidered Anarkali suits and sheer floral organza sarees for celebrations.", "https://www.soch.com/", "soch.com"),
    ("nalli-silks", "NALLI", "Heritage Kanjeevaram & Pure Silk Sarees Since 1928", "Authentic crimson temple-border Kanjeevaram sarees with heirloom zari weaving from Chennai.", "https://www.nalli.com/", "nalli.com"),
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
    (
        "asics-gel-blue-runner",
        "ASICS GEL-Venture Blue & Volt Running Shoes",
        "ASICS",
        "Sports Shoes",
        "GEL-cushion engineered mesh runners",
        "Lightweight royal-blue breathable mesh running shoes with rearfoot GEL shock attenuation and lugged rubber grip.",
        179900,
        399900,
        "Min. 55% Off",
        "featured",
        "Electric Blue Volt",
        "#1d4ed8",
        "#a3e635",
        "shoe",
        "/assets/products/asics_blue_running_shoes.jpg",
        48,
        3420,
        json.dumps(["7", "8", "9", "10", "11"]),
        24,
        1,
    ),
    (
        "reebok-classic-leather-white",
        "Reebok Classic Glide White & Navy Retro Sneakers",
        "REEBOK",
        "Sports Shoes",
        "Heritage sculpted leather low-top runners",
        "Clean chalk-white coated leather upper with classic red-navy vector trim and dual-density EVA midsole.",
        159900,
        399900,
        "Min. 60% Off",
        "featured",
        "Chalk Navy Red",
        "#f3f4f6",
        "#b91c1c",
        "shoe",
        "/assets/products/reebok_classic_white_shoes.jpg",
        47,
        2890,
        json.dumps(["7", "8", "9", "10", "11"]),
        22,
        1,
    ),
    (
        "new-balance-574-charcoal",
        "New Balance 574 Charcoal Suede Core Sneakers",
        "NEW BALANCE",
        "Sports Shoes",
        "Iconic suede-and-mesh ENCAP midsole sneakers",
        "Timeless charcoal suede and slate mesh everyday heritage trainers finished on cushioned ENCAP foam.",
        194900,
        349900,
        "Min. 40% Off",
        "featured",
        "Charcoal Slate",
        "#262626",
        "#d4d4d8",
        "shoe",
        "/assets/products/new_balance_black_574_shoes.jpg",
        48,
        4120,
        json.dumps(["7", "8", "9", "10", "11"]),
        18,
        1,
    ),
    (
        "lotto-vertigo-black-runner",
        "Lotto Vertigo Black Knit Volt Running Shoes",
        "LOTTO",
        "Sports Shoes",
        "Italian breathable knit athletic trainers",
        "Featherlight jet-black seamless knit upper accented with neon volt heel piping for daily road runs.",
        119900,
        249900,
        "Min. 50% Off",
        "trending",
        "Jet Black Volt",
        "#18181b",
        "#a3e635",
        "shoe",
        "/assets/products/lotto_black_neon_shoes.jpg",
        46,
        3180,
        json.dumps(["7", "8", "9", "10", "11"]),
        30,
        0,
    ),
    (
        "asian-everest-chunky-shoes",
        "Asian Everest Olive & Cream High-Top Sneakers",
        "ASIAN",
        "Sports Shoes",
        "Chunky high-top street sneaker under Rs.699",
        "Streetwear high-top chunky sole sneakers in sage olive and warm cream with memory-foam cushioned footbed.",
        64900,
        149900,
        "Under Rs.699",
        "trending",
        "Olive Cream",
        "#4d5d4e",
        "#e6ccb2",
        "shoe",
        "/assets/products/asian_olive_chunky_shoes.jpg",
        45,
        6410,
        json.dumps(["6", "7", "8", "9", "10", "11"]),
        48,
        1,
    ),
    (
        "converse-chuck-navy-low",
        "Converse Chuck Taylor All Star Navy Canvas Shoes",
        "CONVERSE",
        "Sports Shoes",
        "Classic canvas upper & rubber toe-cap",
        "Original indigo-navy heavy canvas low-top sneakers crafted with metal eyelets and vulcanized rubber sole.",
        169900,
        339900,
        "Up to 50% Off",
        "recent",
        "Indigo Canvas",
        "#1e3a5f",
        "#f7f4ef",
        "shoe",
        "/assets/products/converse_navy_canvas_shoes.jpg",
        48,
        5190,
        json.dumps(["6", "7", "8", "9", "10", "11"]),
        26,
        1,
    ),
    (
        "sg-scorch-cricket-shoes",
        "SG Scorch White & Sky Cricket Sports Shoes",
        "SG",
        "Sports Shoes",
        "Ventilated synthetic upper & turf traction studs",
        "Pro-grade white and sky-blue SG cricket field & running shoes featuring reinforced toe guard and cushioned EVA.",
        149900,
        249900,
        "Up to 40% Off",
        "recent",
        "White Sky Blue",
        "#f8fafc",
        "#0284c7",
        "shoe",
        "/assets/products/sg_white_blue_cricket_shoes.jpg",
        47,
        2340,
        json.dumps(["7", "8", "9", "10", "11"]),
        28,
        0,
    ),
    (
        "nivia-flash-court-shoes",
        "Nivia Flash 2.0 Royal Blue & Black Court Shoes",
        "NIVIA",
        "Sports Shoes",
        "Lightweight honeycomb mesh court trainers",
        "Agile royal-blue and black breathable mesh badminton & indoor court sports shoes with non-marking rubber sole.",
        109900,
        189900,
        "Min. 40% Off",
        "trending",
        "Royal Blue Black",
        "#1d4ed8",
        "#18181b",
        "shoe",
        "/assets/products/nivia_black_blue_court_shoes.jpg",
        46,
        3780,
        json.dumps(["7", "8", "9", "10", "11"]),
        32,
        0,
    ),
    (
        "vectorx-court-gum-shoes",
        "Vector X Blaze White & Crimson Gum-Sole Shoes",
        "VECTOR X",
        "Sports Shoes",
        "Herringbone gum-sole indoor & futsal trainers",
        "Durable white & crimson upper built with high-grip amber gum outsole for indoor badminton and court play.",
        129900,
        199900,
        "Min. 35% Off",
        "recent",
        "White Crimson Gum",
        "#f8fafc",
        "#b91c1c",
        "shoe",
        "/assets/products/vectorx_white_red_court_shoes.jpg",
        46,
        2150,
        json.dumps(["7", "8", "9", "10", "11"]),
        30,
        0,
    ),
    (
        "dsc-beanz-lime-shoes",
        "DSC Fearless Jaffa White & Volt Cricket Shoes",
        "DSC",
        "Sports Shoes",
        "High-flex lightweight multi-sport field trainers",
        "Vibrant crisp white & neon-lime DSC athletic shoes engineered with high-flex EVA cushioning for turf & track.",
        149900,
        249900,
        "Up to 40% Off",
        "recent",
        "Crisp White Lime",
        "#f8fafc",
        "#84cc16",
        "shoe",
        "/assets/products/dsc_white_lime_cricket_shoes.jpg",
        47,
        1980,
        json.dumps(["7", "8", "9", "10", "11"]),
        25,
        0,
    ),
    (
        "veromoda-emerald-wrap-dress",
        "Vero Moda Emerald Ruffle Shoulder Midi Dress",
        "VERO MODA",
        "Women Western",
        "Fluid emerald green V-neck western midi dress",
        "Flattering draped V-neck sleeveless midi dress with flutter ruffle shoulder trim in breathable emerald crepe.",
        174900,
        349900,
        "50% Off",
        "featured",
        "Emerald Green",
        "#047857",
        "#d4a373",
        "dress",
        "/assets/products/veromoda_emerald_dress.jpg",
        47,
        1840,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        24,
        1,
    ),
    (
        "and-noir-satin-dress",
        "AND Obsidian Slit Satin Evening Gown Dress",
        "AND",
        "Women Western",
        "Lustrous noir bias-drape evening gown dress",
        "Sleek midnight-black satin western evening dress with sweetheart neckline, ruched waist, and graceful side slit.",
        189900,
        379900,
        "50% Off",
        "trending",
        "Obsidian Satin",
        "#18181b",
        "#bd8863",
        "dress",
        "/assets/products/and_satin_evening_dress.jpg",
        48,
        1490,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        18,
        1,
    ),
    (
        "mango-black-studio-blazer",
        "Mango Tailored Black Peak-Lapel Women Blazer",
        "MANGO",
        "Women Western",
        "Structured Mediterranean monochrome western blazer",
        "Sharp double-welt pocket tailored black western blazer crafted in fluid viscose-twill for power dressing.",
        194900,
        399000,
        "Runway Pick",
        "featured",
        "Jet Black",
        "#202022",
        "#c7b2a1",
        "blazer",
        "/assets/products/mango_tweed_jacket_women.jpg",
        48,
        1120,
        json.dumps(["XS", "S", "M", "L"]),
        16,
        1,
    ),
    (
        "w-woman-crimson-festive-kurta",
        "W For Woman Crimson Mirror-Embroidered Traditional Kurta",
        "W FOR WOMAN",
        "Women Ethnic",
        "Silver resham & mirror-yoke festive kurta set",
        "Rich deep-crimson georgette straight kurta detailed with intricate silver thread paisley embroidery and matching bottom.",
        164900,
        329900,
        "50% Off",
        "featured",
        "Crimson Maroon",
        "#7f1d1d",
        "#d4a373",
        "kurta",
        "/assets/products/w_crimson_kurta_set.jpg",
        48,
        2860,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        26,
        1,
    ),
    (
        "global-desi-indigo-kurta",
        "Global Desi Indigo Foil-Print Traditional Kurta & Dupatta",
        "GLOBAL DESI",
        "Women Ethnic",
        "Artisanal indigo ethnic kurta with printed stole",
        "Everyday-to-festive deep indigo motif printed cotton kurta paired with embroidered neckline and contrast block-print dupatta.",
        149900,
        299900,
        "50% Off",
        "trending",
        "Deep Indigo Cream",
        "#1e3a5f",
        "#e6ccb2",
        "kurta",
        "/assets/products/globaldesi_indigo_kurta.jpg",
        47,
        2140,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        28,
        0,
    ),
    (
        "soch-teal-anarkali-suit",
        "Soch Peacock Teal Botanical Traditional Anarkali Suit",
        "SOCH",
        "Women Ethnic",
        "Three-piece floral border kurta, pant & dupatta",
        "Vibrant peacock-teal floral traditional suit crafted in soft cotton-viscose with coordinated ankle pants and flowing dupatta.",
        179900,
        359800,
        "50% Off",
        "recent",
        "Peacock Teal",
        "#0f766e",
        "#e6ccb2",
        "kurta",
        "/assets/products/soch_teal_anarkali_suit.jpg",
        48,
        1950,
        json.dumps(["S", "M", "L", "XL", "XXL"]),
        20,
        1,
    ),
    (
        "nalli-crimson-kanjeevaram-saree",
        "Nalli Crimson Gold-Zari Kanjeevaram Silk-Blend Saree",
        "NALLI",
        "Women Sarees",
        "Heirloom temple-border zari butta silk saree",
        "Lustrous crimson-vermilion Nalli Kanjeevaram silk-blend saree woven with traditional gold zari border and rich unstitched blouse.",
        194900,
        389900,
        "Heritage Silk",
        "featured",
        "Crimson Gold",
        "#b91c1c",
        "#eab308",
        "saree",
        "/assets/products/nalli_crimson_silk_saree.jpg",
        49,
        3420,
        json.dumps(["FREE SIZE"]),
        15,
        1,
    ),
    (
        "soch-rose-organza-saree",
        "Soch Lavender-Rose Botanical Print Saree with Blue Border",
        "SOCH",
        "Women Sarees",
        "Featherlight summer-festive floral drape saree",
        "Airy soft-sheen lilac-rose saree patterned with delicate ivory fern motifs, sky-blue trim, and matching blouse piece.",
        169900,
        339800,
        "50% Off",
        "recent",
        "Lilac Rose Sky",
        "#c084fc",
        "#38bdf8",
        "saree",
        "/assets/products/soch_rose_organza_saree.jpg",
        47,
        1680,
        json.dumps(["FREE SIZE"]),
        22,
        1,
    ),
    (
        "mango-white-poplin-shirt",
        "Mango Crisp Organic Poplin Classic Women Shirt",
        "MANGO",
        "Women Shirts",
        "Tailored bright-white spread-collar poplin shirt",
        "Clean minimalist white button-down shirt crafted in 100% combed organic cotton poplin for crisp office and café styling.",
        134900,
        269000,
        "50% Off",
        "trending",
        "Optical White",
        "#f8fafc",
        "#1e293b",
        "shirt",
        "/assets/products/mango_white_poplin_shirt.jpg",
        47,
        2290,
        json.dumps(["XS", "S", "M", "L", "XL"]),
        30,
        1,
    ),
    (
        "veromoda-sky-stripe-shirt",
        "Vero Moda Teal & Crimson Striped Oversized Women Shirt",
        "VERO MODA",
        "Women Shirts",
        "Relaxed boyfriend-fit yarn-dyed stripe shirt",
        "Effortless deep-teal striped collared women's shirt featuring dropped shoulders and curved hem for denim layering.",
        119900,
        249900,
        "52% Off",
        "recent",
        "Teal Crimson Stripe",
        "#0f4c5c",
        "#dc2626",
        "shirt",
        "/assets/products/veromoda_stripe_women_shirt.jpg",
        46,
        1870,
        json.dumps(["XS", "S", "M", "L"]),
        28,
        0,
    ),
    (
        "only-highrise-wide-jeans",
        "ONLY High-Rise Vintage Wash Wide-Leg Women Jeans",
        "ONLY",
        "Women Jeans",
        "Relaxed 90s wide-leg street indigo denim",
        "Flattering high-waisted wide-leg blue denim jeans with 5-pocket classic hardware and soft comfort-stretch finish.",
        159900,
        329900,
        "52% Off",
        "trending",
        "Vintage Medium Blue",
        "#2563eb",
        "#1e293b",
        "denim",
        "/assets/products/only_wideleg_women_jeans.jpg",
        48,
        3120,
        json.dumps(["26", "28", "30", "32", "34"]),
        32,
        1,
    ),
    (
        "levis-724-highrise-jeans",
        "Levi's 724 High-Rise Straight Raw-Hem Women Jeans",
        "LEVI'S",
        "Women Jeans",
        "Authentic comfort-stretch straight leg women denim",
        "Versatile Levi's 724 high-rise straight jeans in stone-washed mid-indigo cotton denim with clean raw-edge ankle cut.",
        184900,
        369900,
        "50% Off",
        "featured",
        "Stonewash Indigo",
        "#3b82f6",
        "#94a3b8",
        "denim",
        "/assets/products/levis_highrise_women_jeans.jpg",
        48,
        4290,
        json.dumps(["26", "28", "30", "32", "34"]),
        26,
        1,
    ),
]

VERIFIED_BRAND_MANUFACTURERS: dict[str, dict[str, str]] = {
    "STYLE POINTS": {
        "brand": "STYLE POINTS",
        "legalEntity": "Nextinca Solutions (Style Points Atelier)",
        "address": "Electronic City Phase 1, Bengaluru, Karnataka - 560100, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://stylepoints.in/",
    },
    "RAYMOND": {
        "brand": "RAYMOND",
        "legalEntity": "Raymond Limited",
        "address": "Plot No. 156 / H. No. 2, Village Zadgaon, Ratnagiri - 415612 · Corporate: New Hind House, Ballard Estate, Mumbai - 400001, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://myraymond.com/",
    },
    "MANYAVAR": {
        "brand": "MANYAVAR",
        "legalEntity": "Vedant Fashions Limited",
        "address": "Paridhan Garment Park, 19 Canal South Road, SDF-1, 4th Floor, Kolkata, West Bengal - 700015, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.manyavar.com/",
    },
    "FABINDIA": {
        "brand": "FABINDIA",
        "legalEntity": "Fabindia Limited",
        "address": "Plot No. 10, Local Shopping Complex, Sector B, Pocket-7, Vasant Kunj, New Delhi - 110070, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.fabindia.com/",
    },
    "ALLEN SOLLY": {
        "brand": "ALLEN SOLLY",
        "legalEntity": "Aditya Birla Fashion and Retail Limited (ABFRL)",
        "address": "Piramal Agastya Corporate Park, Building 'A', 4th & 5th Floor, L.B.S. Road, Kurla, Mumbai - 400070, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.allensolly.com/",
    },
    "PETER ENGLAND": {
        "brand": "PETER ENGLAND",
        "legalEntity": "Aditya Birla Fashion and Retail Limited (ABFRL)",
        "address": "Piramal Agastya Corporate Park, Building 'A', 4th & 5th Floor, L.B.S. Road, Kurla, Mumbai - 400070, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.peterengland.com/",
    },
    "LEVI'S": {
        "brand": "LEVI'S",
        "legalEntity": "Levi Strauss (India) Pvt. Ltd.",
        "address": "ITC Green Centre, No. 18, 4th & 5th Floor, Banaswadi Main Road, Maruthiseva Nagar, Bengaluru - 560005, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.levi.in/",
    },
    "NIKE ACTIVE": {
        "brand": "NIKE ACTIVE",
        "legalEntity": "Nike India Pvt. Ltd.",
        "address": "Ground & First Floor, Olympia Building, No. 66/1, Bagmane Tech Park, C.V. Raman Nagar, Bengaluru - 560093, India",
        "countryOfOrigin": "India / Vietnam",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.nike.com/in/",
    },
    "ZARA STUDIO": {
        "brand": "ZARA STUDIO",
        "legalEntity": "Inditex Trent Retail India Pvt. Ltd.",
        "address": "8th Floor, Ambience Corporate Tower II, Ambience Island, NH-8, Gurugram, Haryana - 122002, India",
        "countryOfOrigin": "India / Spain",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.zara.com/in/",
    },
    "H&M ESSENTIALS": {
        "brand": "H&M ESSENTIALS",
        "legalEntity": "H&M Hennes & Mauritz Retail India Pvt. Ltd.",
        "address": "A-Wing, 2nd Floor, D-3, District Centre Saket, New Delhi - 110017, India",
        "countryOfOrigin": "India / Bangladesh",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www2.hm.com/en_in/index.html",
    },
    "BIBA": {
        "brand": "BIBA",
        "legalEntity": "BIBA Fashion Limited",
        "address": "12th & 13th Floor, Capital Cyberscape, Sector-59, Golf Course Extension Road, Gurugram - 122102, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.biba.in/",
    },
    "PUMA SPORT": {
        "brand": "PUMA SPORT",
        "legalEntity": "Puma Sports India Pvt. Ltd.",
        "address": "No. 496, Ground Floor, Mahadevapura Main Road, Mahadevapura, Bengaluru - 560048, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://in.puma.com/",
    },
    "FLIPKART GEN-Z MEN": {
        "brand": "FLIPKART GEN-Z MEN",
        "legalEntity": "Flipkart Internet Pvt. Ltd. (Marketplace Partner Edition)",
        "address": "Buildings Alyssa, Begonia & Clove, Embassy Tech Village, Outer Ring Road, Bengaluru - 560103, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.flipkart.com/ls-aw-gen-z-men-ub-at-store?pageUID=1798267035802",
    },
    "CURREN & LOUIS DEVIN": {
        "brand": "CURREN & LOUIS DEVIN",
        "legalEntity": "Marketed via Flipkart Internet Pvt. Ltd. & Authorized Importers",
        "address": "Buildings Alyssa, Begonia & Clove, Embassy Tech Village, Outer Ring Road, Bengaluru - 560103, India",
        "countryOfOrigin": "India (Imported Quartz Movement)",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.flipkart.com/watches/pr?sid=r18%2Cf13&sort=popularity",
    },
    "FLIPKART WINTER STORE": {
        "brand": "FLIPKART WINTER STORE",
        "legalEntity": "Flipkart Internet Pvt. Ltd. (Winter Wear Partner Collection)",
        "address": "Buildings Alyssa, Begonia & Clove, Embassy Tech Village, Outer Ring Road, Bengaluru - 560103, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.flipkart.com/ls-bf-winter-at-store?param=89876567",
    },
    "WROGN & METRONAUT": {
        "brand": "WROGN & METRONAUT",
        "legalEntity": "Wrogn Private Limited (USPL) / Flipkart Internet Pvt. Ltd.",
        "address": "Building No. 509, Binnamangala 1st Stage, CMH Road, Indiranagar, Bengaluru - 560038, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.flipkart.com/clothing-and-accessories/winter-wear/~cs-63f0r16b4e/pr?sid=clo%2Cqvw&collection-tab-name=Jackets%2C+Swearshirts&param=2435",
    },
    "BATA & LIBERTY": {
        "brand": "BATA & LIBERTY",
        "legalEntity": "Bata India Limited / Liberty Shoes Limited",
        "address": "Milestone Experion Centre, 2nd Floor, Sector 15, Part-2, Gurugram - 122001 / Liberty House, Karnal - 132001, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.flipkart.com/mens-footwear/mens-formal-shoes/pr?sid=osp%2Ccil%2Cssb&param=wj432w",
    },
    "AP ROYALE": {
        "brand": "AP ROYALE",
        "legalEntity": "Style Points Curated Horology (Marketed by Nextinca Solutions)",
        "address": "Electronic City Phase 1, Bengaluru, Karnataka - 560100, India",
        "countryOfOrigin": "India (Imported Steel Case & Quartz Movement)",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.flipkart.com/watches/pr?sid=r18%2Cf13&sort=popularity",
    },
    "FASTRACK": {
        "brand": "FASTRACK",
        "legalEntity": "Titan Company Limited",
        "address": "INTEGRITY, #193, Veerasandra, Electronic City P.O., Off Hosur Main Road, Bengaluru - 560100, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.fastrack.in/",
    },
    "CAMPUS & SPARX": {
        "brand": "CAMPUS & SPARX",
        "legalEntity": "Campus Activewear Limited",
        "address": "D-1, Udyog Nagar, Main Rohtak Road, New Delhi - 110041, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.campusshoes.com/",
    },
    "SKYBAGS": {
        "brand": "SKYBAGS",
        "legalEntity": "VIP Industries Limited",
        "address": "5th Floor, DGP House, 88-C, Old Prabhadevi Road, Mumbai, Maharashtra - 400025, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://skybags.co.in/",
    },
    "AMERICAN TOURISTER": {
        "brand": "AMERICAN TOURISTER",
        "legalEntity": "Samsonite South Asia Pvt. Ltd.",
        "address": "4th Floor, Units 401-402, Wing F, Giriraj Heights, Gate No. 2, Old Agra Road, Thane West - 400602, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.americantourister.in/",
    },
    "WILDCRAFT": {
        "brand": "WILDCRAFT",
        "legalEntity": "Wildcraft India Limited",
        "address": "No. 15/16, 15th Cross, 100 Feet Road, 4th Phase, JP Nagar, Bengaluru, Karnataka - 560078, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://wildcraft.com/",
    },
    "ASICS": {
        "brand": "ASICS",
        "legalEntity": "ASICS India Private Limited",
        "address": "Unit No. 401, 4th Floor, Worldmark-1, Sector-65, Golf Course Extension Road, Gurugram, Haryana - 122011, India",
        "countryOfOrigin": "India / Vietnam",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.asics.com/in/",
    },
    "REEBOK": {
        "brand": "REEBOK",
        "legalEntity": "Aditya Birla Lifestyle Brands / ABFRL (Reebok India)",
        "address": "Piramal Agastya Corporate Park, Building 'A', 4th & 5th Floor, L.B.S. Road, Kurla, Mumbai - 400070, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://reebok.abfrl.in/",
    },
    "NEW BALANCE": {
        "brand": "NEW BALANCE",
        "legalEntity": "New Balance India Private Limited",
        "address": "Unit No. 202 (East Wing), Worldmark 1, Asset Area No. 11, Hospitality District, Aerocity, New Delhi - 110037, India",
        "countryOfOrigin": "India / Indonesia",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.newbalance.com/",
    },
    "LOTTO": {
        "brand": "LOTTO",
        "legalEntity": "Agilitas Sports / Agilitas Distribution Pvt. Ltd. (Lotto Sport India)",
        "address": "02B-109, Roshni Tech Hub, Marathahalli Main Road, EPIP Zone, Bengaluru - 560037 · Regd: Andheri East, Mumbai - 400059, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.lottosport.in/",
    },
    "ASIAN": {
        "brand": "ASIAN",
        "legalEntity": "Asian Footwears Private Limited",
        "address": "J-20, Udyog Nagar Industrial Area, Main Rohtak Road, New Delhi - 110041 · Corp: Rohini, New Delhi - 110085, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.asianfootwears.com/",
    },
    "CONVERSE": {
        "brand": "CONVERSE",
        "legalEntity": "Bhaane Retail Private Limited (Converse India Operator)",
        "address": "F-88, Pocket F, Okhla Industrial Area, Phase I, New Delhi - 110020, India",
        "countryOfOrigin": "India / Vietnam",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.converse.in/",
    },
    "SG": {
        "brand": "SG",
        "legalEntity": "Sanspareils Greenlands Private Limited (SG)",
        "address": "28/32 Victoria Park, Meerut - 250001 · Plant: Opposite Airport, Gangol Road, Partapur, Meerut - 250103, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://shop.teamsg.in/",
    },
    "NIVIA": {
        "brand": "NIVIA",
        "legalEntity": "Freewill Sports Private Limited (Nivia)",
        "address": "391-392, Leather Complex, Kapurthala Road, Jalandhar, Punjab - 144021, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.niviasports.com/",
    },
    "VECTOR X": {
        "brand": "VECTOR X",
        "legalEntity": "Soccer International Private Limited (Vector X)",
        "address": "Basti Sheikh Road, Jalandhar, Punjab - 144002, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.vector-x.com/",
    },
    "DSC": {
        "brand": "DSC",
        "legalEntity": "Delux Sports India Private Limited (DSC)",
        "address": "Anand Vihar, Outside Bhandari Gate, Batala - 143505 · Regd: 116-117, Street No. 3, Harbans Nagar, Jalandhar - 144008, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.dsc-cricket.com/",
    },
    "VERO MODA": {
        "brand": "VERO MODA",
        "legalEntity": "BESTSELLER Fashion India Private Limited",
        "address": "The Lalit Residency, Part of 3rd Floor, Next to The Lalit Mumbai, Sahar Airport Road, Sahar, Andheri (East), Mumbai, Maharashtra - 400059, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.veromoda.in/",
    },
    "ONLY": {
        "brand": "ONLY",
        "legalEntity": "BESTSELLER Fashion India Private Limited",
        "address": "The Lalit Residency, Part of 3rd Floor, Next to The Lalit Mumbai, Sahar Airport Road, Sahar, Andheri (East), Mumbai, Maharashtra - 400059, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.only.in/",
    },
    "MANGO": {
        "brand": "MANGO",
        "legalEntity": "Mango Business (India) Private Limited / Punto Fa, S.L.",
        "address": "1 Timmy Arcade, CTS 778/B, Makwana Road, Marol, Andheri East, Mumbai, Maharashtra - 400059, India",
        "countryOfOrigin": "Spain / India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://shop.mango.com/in",
    },
    "AND": {
        "brand": "AND",
        "legalEntity": "House of Anita Dongre Limited",
        "address": "Plot No. R-847/1/1, TTC Industrial Area, MIDC, Rabale, Navi Mumbai, Maharashtra - 400701, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.andindia.com/",
    },
    "W FOR WOMAN": {
        "brand": "W FOR WOMAN",
        "legalEntity": "TCNS Clothing Co. Limited",
        "address": "119-127, W-House, Mandi Road, New Manglapuri, Sultanpur, Mehrauli, New Delhi - 110030, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://wforwoman.com/",
    },
    "GLOBAL DESI": {
        "brand": "GLOBAL DESI",
        "legalEntity": "Ochre and Black Private Limited (House of Anita Dongre)",
        "address": "Plot No. R-847/1/1, TTC Industrial Area, MIDC, Rabale, Navi Mumbai, Maharashtra - 400701, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.globaldesi.in/",
    },
    "SOCH": {
        "brand": "SOCH",
        "legalEntity": "Soch Apparels Private Limited",
        "address": "No. 14, Bachammal Road, Cox Town, Bengaluru, Karnataka - 560005, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.soch.com/",
    },
    "NALLI": {
        "brand": "NALLI",
        "legalEntity": "Nalli Silk Sarees Private Limited",
        "address": "No. 100, Usman Road, T. Nagar, Chennai, Tamil Nadu - 600017, India",
        "countryOfOrigin": "India",
        "customerCare": "Style Points Support · +91 9347910938 · gandhamsiva50@gmail.com",
        "officialUrl": "https://www.nalli.com/",
    },
}


def _infer_fabric(text: str, category: str) -> str:
    low = text.lower()
    if "kanjeevaram" in low:
        return "Kanjeevaram Zari Silk-Blend"
    if "poplin" in low:
        return "100% Combed Poplin Cotton"
    if "satin" in low:
        return "Lustrous Satin Crepe"
    if "georgette" in low:
        return "Breathable Georgette"
    if "chanderi" in low:
        return "Chanderi Silk-Cotton"
    if "banarasi" in low or "organza" in low:
        return "Banarasi Silk Organza"
    if "velvet" in low:
        return "Velvet & Organza"
    if "linen" in low or "flax" in low:
        return "100% European Linen"
    if "denim" in low or "selvedge" in low or "jeans" in low:
        return "98% Cotton, 2% Elastane Comfort Denim" if "women" in category.lower() or "wide" in low or "724" in low else "13.5oz Cotton Denim"
    if "wool" in low or "merino" in low:
        return "Merino Wool Blend"
    if "fleece" in low:
        return "Brushed Cotton Fleece"
    if "egyptian" in low:
        return "100% Egyptian Cotton"
    if "silk" in low:
        return "Jacquard Silk Blend"
    if "leather" in low:
        return "Faux Leatherette"
    if "ripstop" in low:
        return "Wind-Resistant Ripstop"
    if "cotton" in low or "mulmul" in low:
        return "Pure Combed Cotton"
    if "viscose" in low or "crepe" in low:
        return "Soft Viscose Crepe"
    if category == "Winter Store":
        return "Warm Knit Acrylic-Merino"
    return "Cotton Rich Blend"


def build_product_metadata(
    *,
    slug: str,
    name: str,
    brand_line: str,
    category: str,
    tagline: str,
    description: str,
    color_name: str,
    garment_type: str,
    sizes: list[str],
) -> tuple[dict[str, Any], dict[str, str]]:
    """Build authentic, category-accurate specifications and verified manufacturer metadata."""
    style_code = f"SP-{slug.upper()[:16]}"
    size_summary = ", ".join(sizes)
    default_size = "M" if "M" in sizes else (sizes[0] if sizes else "ONE SIZE")
    mfg = dict(
        VERIFIED_BRAND_MANUFACTURERS.get(
            brand_line, VERIFIED_BRAND_MANUFACTURERS["STYLE POINTS"]
        )
    )
    mfg["brand"] = brand_line
    combined = f"{name} {tagline} {description}"
    low = combined.lower()

    if category == "Watches" or garment_type == "watch":
        dial_shape = "Octagonal" if "octagon" in low or brand_line == "AP ROYALE" else "Round"
        strap = (
            "Brushed Stainless Steel"
            if "steel" in low or "bracelet" in low
            else ("Comfort Silicone" if "silicone" in low else "Stitched Genuine Leather")
        )
        movement = "Quartz Chronograph" if "chrono" in low else "Quartz Analog"
        specs = {
            "highlights": [
                tagline,
                f"{dial_shape} dial finished in {color_name} with {strap.lower()} band",
                f"Powered by precision {movement.lower()} timing with mineral crystal glass",
                "Verified quality check & 7-day easy replacement via Style Points",
            ],
            "general": [
                {"label": "Brand", "value": brand_line},
                {"label": "Model Code", "value": style_code},
                {"label": "Pack of", "value": "1 Watch"},
                {"label": "Display Type", "value": "Analog"},
                {"label": "Dial Shape", "value": dial_shape},
                {"label": "Strap Material", "value": strap},
                {"label": "Movement", "value": movement},
                {"label": "Dial & Finish", "value": color_name},
                {"label": "Water Resistance", "value": "Splash & Rain Resistant (Daily Wear)"},
                {"label": "Ideal For", "value": "Men"},
            ],
            "extra": [
                {"label": "Crystal Type", "value": "Scratch-Resistant Mineral Glass"},
                {"label": "Clasp Type", "value": "Folding Buckle / Standard Tang Clasp"},
                {"label": "Box Contents", "value": "1 Watch in Protective Box"},
                {"label": "Country of Origin", "value": mfg["countryOfOrigin"]},
            ],
        }
    elif category in {"Formal Shoes", "Sports Shoes"} or garment_type == "shoe":
        is_sport = category == "Sports Shoes"
        outer = "Breathable Engineered Knit Mesh" if is_sport else "Smooth Finish Formal Synthetic Leather"
        sole = "Cushioned EVA & High-Traction Rubber" if is_sport else "Lightweight PU / Textured TPR"
        closure = "Slip-On" if "slip-on" in low or "loafer" in low else "Lace-Up"
        care = "Wipe with clean dry cloth; air dry naturally"
        specs = {
            "highlights": [
                tagline,
                f"{outer} upper paired with {sole.lower()} outsole",
                f"Available UK/India sizes: {size_summary}",
                description,
            ],
            "general": [
                {"label": "Brand", "value": brand_line},
                {"label": "Style Code", "value": style_code},
                {"label": "Available UK Sizes", "value": size_summary},
                {"label": "Pack of", "value": "1 Pair"},
                {"label": "Outer Material", "value": outer},
                {"label": "Sole Material", "value": sole},
                {"label": "Closure", "value": closure},
                {"label": "Color", "value": color_name},
                {"label": "Occasion", "value": "Sports, Running & Gym" if is_sport else "Formal, Office & Festive"},
                {"label": "Ideal For", "value": "Men"},
            ],
            "extra": [
                {"label": "Insole Cushion", "value": "Padded Ergonomic Footbed"},
                {"label": "Care Instructions", "value": care},
                {"label": "Net Quantity", "value": "1 Pair (2 Shoes)"},
                {"label": "Country of Origin", "value": mfg["countryOfOrigin"]},
            ],
        }
    elif category in {"College & Travel Bags", "Accessories"} or garment_type == "tote":
        is_bag = "backpack" in low or "duffel" in low or "rucksack" in low or "bag" in low or "tote" in low
        cap = "45 Litres" if "45l" in low else ("32 Litres" if "32l" in low else "Everyday Standard")
        mat = "Heavy-Duty Coated Canvas & Leatherette" if "tote" in low else "Water-Resistant Ripstop Polyester"
        specs = {
            "highlights": [
                tagline,
                f"Spacious {cap} storage engineered for daily college & travel carry",
                description,
                f"Verified shade: {color_name} ({size_summary})",
            ],
            "general": [
                {"label": "Brand", "value": brand_line},
                {"label": "Style Code", "value": style_code},
                {"label": "Capacity / Fit", "value": cap},
                {"label": "Pack of", "value": "1"},
                {"label": "Outer Material", "value": mat},
                {"label": "Laptop Sleeve", "value": "Yes (Up to 16-inch)" if "backpack" in low or "tote" in low else "Structured Main Chamber"},
                {"label": "Water Resistant", "value": "Yes (Light Rain Safe)" if is_bag else "Surface Wipe Safe"},
                {"label": "Closure Type", "value": "Heavy-Duty Zip" if is_bag else "Magnetic Clasp"},
                {"label": "Color", "value": color_name},
                {"label": "Ideal For", "value": "College, Campus & Travel"},
            ],
            "extra": [
                {"label": "Straps", "value": "Ergonomic Padded Straps"},
                {"label": "Net Quantity", "value": "1 Unit"},
                {"label": "Care Instructions", "value": "Wipe gently with damp cloth; do not machine wash"},
                {"label": "Country of Origin", "value": mfg["countryOfOrigin"]},
            ],
        }
    elif category == "Women Sarees" or garment_type == "saree":
        is_lehenga = "lehenga" in low
        weave = _infer_fabric(combined, category)
        pattern = "Traditional Zari Butta & Temple Border" if "kanjeevaram" in low or "zari" in low else ("Zardozi Velvet Embroidery" if is_lehenga else "Printed Botanical Floral Drape")
        specs = {
            "highlights": [
                tagline,
                f"Crafted in {weave.lower()} for celebratory traditional drape",
                "Includes 5.5m Saree + 0.8m Unstitched Blouse Piece" if not is_lehenga else "Semi-stitched Lehenga with Organza Dupatta & Choli",
                description,
            ],
            "general": [
                {"label": "Brand", "value": brand_line},
                {"label": "Style Code", "value": style_code},
                {"label": "Saree / Garment Length", "value": "5.5 m (+ 0.8 m Blouse)" if not is_lehenga else "Semi-Stitched Lehenga + 2.25 m Dupatta"},
                {"label": "Blouse Piece", "value": "Yes, Unstitched Matching Piece Included" if not is_lehenga else "Yes, Embroidered Choli Included"},
                {"label": "Fabric / Weave", "value": weave},
                {"label": "Pattern", "value": pattern},
                {"label": "Color", "value": color_name},
                {"label": "Border & Pallu", "value": "Woven Zari Temple & Pallu Detail" if "zari" in low or "kanjeevaram" in low else "Contrasting Printed Floral Border"},
                {"label": "Occasion", "value": "Festive, Wedding & Cultural Traditional"},
                {"label": "Ideal For", "value": "Women"},
            ],
            "extra": [
                {"label": "Size", "value": size_summary},
                {"label": "Fabric Care", "value": "Dry Clean Only (Store in Muslin)"},
                {"label": "Net Quantity", "value": "1 Set (Saree with Blouse Piece)" if not is_lehenga else "1 Set (Lehenga, Choli & Dupatta)"},
                {"label": "Country of Origin", "value": mfg["countryOfOrigin"]},
            ],
        }
    elif category == "Women Jeans" or (category == "Denim & Bottoms" and garment_type == "denim"):
        is_women = category == "Women Jeans" or "women" in low or "724" in low or "wide-leg" in low
        fit = "High-Rise Wide-Leg" if "wide" in low else ("High-Rise Straight Fit" if "straight" in low or "724" in low else "Mid-Rise Tapered Slim Fit")
        fabric = _infer_fabric(combined, category)
        rise = "High Rise" if "high" in low else "Mid Rise"
        specs = {
            "highlights": [
                tagline,
                f"Tailored {fit.lower()} silhouette with classic 5-pocket styling",
                description,
                f"Available waist sizes: {size_summary} · Wash: {color_name}",
            ],
            "general": [
                {"label": "Brand", "value": brand_line},
                {"label": "Selected Waist Size", "value": default_size},
                {"label": "Style Code", "value": style_code},
                {"label": "Fit", "value": fit},
                {"label": "Waist Rise", "value": rise},
                {"label": "Fabric", "value": fabric},
                {"label": "Closure", "value": "Zip Fly & Metallic Shank Button"},
                {"label": "Pockets", "value": "5 Classic Denim Pockets"},
                {"label": "Distressed", "value": "No (Clean Raw-Edge / Rinse)" if "raw" in low or "clean" in low else "No"},
                {"label": "Color", "value": color_name},
                {"label": "Ideal For", "value": "Women" if is_women else "Men"},
            ],
            "extra": [
                {"label": "All Waist Sizes", "value": size_summary},
                {"label": "Fade / Stretch", "value": "Comfort Stretch Denim"},
                {"label": "Fabric Care", "value": "Machine Wash Cold Inside-Out"},
                {"label": "Country of Origin", "value": mfg["countryOfOrigin"]},
            ],
        }
    elif category == "Women Shirts":
        fabric = _infer_fabric(combined, category)
        fit = "Oversized Boyfriend Fit" if "oversized" in low else "Relaxed Tailored Fit"
        specs = {
            "highlights": [
                tagline,
                f"Breathable {fabric.lower()} cut in a crisp {fit.lower()}",
                description,
                f"Available sizes: {size_summary} · Shade: {color_name}",
            ],
            "general": [
                {"label": "Brand", "value": brand_line},
                {"label": "Selected Size Preview", "value": default_size},
                {"label": "Pack of", "value": "1"},
                {"label": "Style Code", "value": style_code},
                {"label": "Fit", "value": fit},
                {"label": "Fabric", "value": fabric},
                {"label": "Sleeve", "value": "Full Sleeve with Button Cuffs"},
                {"label": "Pattern", "value": "Yarn-Dyed Vertical Stripe" if "stripe" in low else "Crisp Solid Poplin"},
                {"label": "Collar", "value": "Pointed Spread Collar"},
                {"label": "Color", "value": color_name},
                {"label": "Fabric Care", "value": "Gentle Machine Wash Cold"},
                {"label": "Suitable For", "value": "Office, Smart-Casual & Brunch"},
                {"label": "Ideal For", "value": "Women"},
            ],
            "extra": [
                {"label": "All Sizes Stocked", "value": size_summary},
                {"label": "Closure", "value": "Front Full Button Placket"},
                {"label": "Return Policy", "value": "7-Day Easy Size Exchange / Return"},
                {"label": "Country of Origin", "value": mfg["countryOfOrigin"]},
            ],
        }
    else:
        fabric = _infer_fabric(combined, category)
        ideal = "Women" if ("women" in category.lower() or "women" in low or garment_type in {"dress", "saree"}) else ("Unisex" if "hoodie" in low or "oversized" in low else "Men")
        fit = "Oversized Drop Fit" if "oversized" in low or "boxy" in low else ("Tapered / Slim Fit" if "slim" in low or "tapered" in low else ("A-Line / Flared" if garment_type == "dress" or "anarkali" in low else "Regular Tailored Fit"))
        sleeve = "Half Sleeve" if garment_type in {"tee", "polo"} else ("Sleeveless" if garment_type in {"vest"} or "sleeveless" in low else "Full Sleeve")
        if garment_type in {"denim", "trouser"}:
            sleeve = "Full Length"
        pattern = "Mirror & Resham Embroidery" if "embroider" in low or "mirror" in low else ("Botanical Traditional Print" if "botanical" in low or "motif" in low else ("Graphic / Statement Print" if "glitch" in low or "drop" in low or "floral" in low else ("Self-Design / Woven" if "jacquard" in low or "self-design" in low or "ribbed" in low else "Solid Textured")))
        collar = "Mandarin Bandhgala" if "mandarin" in low or "bandhgala" in low or "nehru" in low else ("Notch Peak Lapel" if "lapel" in low or "blazer" in low else ("Hooded Neck" if "hoodie" in garment_type else ("V-Neck Ruffle / Sweetheart" if "v-neck" in low or "sweetheart" in low else ("Spread / Resort Collar" if "shirt" in garment_type else ("Round Keyhole Neck" if garment_type == "kurta" else ("Round Crew Neck" if "tee" in garment_type else "Tailored Silhouette"))))))
        care = "Dry Clean Recommended" if ("silk" in low or "blazer" in low or "wool" in low or "velvet" in low or "satin" in low) else "Gentle Machine / Hand Wash Cold"
        specs = {
            "highlights": [
                tagline,
                f"Crafted in {fabric.lower()} ({fit.lower()}) for comfortable all-day wear",
                description,
                f"Available sizes: {size_summary} · Shade: {color_name}",
            ],
            "general": [
                {"label": "Brand", "value": brand_line},
                {"label": "Selected Size Preview", "value": default_size},
                {"label": "Pack of", "value": "1"},
                {"label": "Style Code", "value": style_code},
                {"label": "Fit", "value": fit},
                {"label": "Fabric", "value": fabric},
                {"label": "Sleeve / Length", "value": sleeve},
                {"label": "Pattern", "value": pattern},
                {"label": "Reversible", "value": "No"},
                {"label": "Collar / Neck", "value": collar},
                {"label": "Color", "value": color_name},
                {"label": "Fabric Care", "value": care},
                {"label": "Suitable For", "value": category},
                {"label": "Net Quantity", "value": "1"},
                {"label": "Ideal For", "value": ideal},
            ],
            "extra": [
                {"label": "All Sizes Stocked", "value": size_summary},
                {"label": "Finish Detail", "value": tagline},
                {"label": "Return Policy", "value": "7-Day Easy Size Exchange / Return"},
                {"label": "Country of Origin", "value": mfg["countryOfOrigin"]},
            ],
        }

    return specs, mfg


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
                existing_cols = {
                    row["COLUMN_NAME"]
                    for row in tx.fetchall(
                        """
                        SELECT COLUMN_NAME
                        FROM INFORMATION_SCHEMA.COLUMNS
                        WHERE TABLE_SCHEMA = %s AND TABLE_NAME = 'products'
                        """,
                        (self.settings.mysql_database,),
                    )
                }
                if "specs_json" not in existing_cols:
                    tx.execute("ALTER TABLE products ADD COLUMN specs_json LONGTEXT DEFAULT NULL")
                if "manufacturer_json" not in existing_cols:
                    tx.execute("ALTER TABLE products ADD COLUMN manufacturer_json TEXT DEFAULT NULL")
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
            if "specs_json" not in cols:
                tx.execute(
                    "ALTER TABLE products ADD COLUMN specs_json TEXT DEFAULT NULL"
                )
            if "manufacturer_json" not in cols:
                tx.execute(
                    "ALTER TABLE products ADD COLUMN manufacturer_json TEXT DEFAULT NULL"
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
            sizes_list = json.loads(item[17])
            specs_obj, mfg_obj = build_product_metadata(
                slug=item[0],
                name=item[1],
                brand_line=item[2],
                category=item[3],
                tagline=item[4],
                description=item[5],
                color_name=item[10],
                garment_type=item[13],
                sizes=sizes_list,
            )
            specs_str = json.dumps(specs_obj)
            mfg_str = json.dumps(mfg_obj)
            tx.execute(
                f"""
                INSERT {ignore_clause} INTO products (
                  slug, name, brand_line, category, tagline, description,
                  price_cents, mrp_cents, badge, section_tag, color_name,
                  color_hex, accent_hex, garment_type, image_url,
                  rating_tenths, reviews_count, sizes_json, stock, featured,
                  specs_json, manufacturer_json
                ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                """,
                item + (specs_str, mfg_str),
            )
            tx.execute(
                """
                UPDATE products
                SET name = %s, brand_line = %s, category = %s, tagline = %s,
                    description = %s, price_cents = %s, mrp_cents = %s, badge = %s,
                    section_tag = %s, color_name = %s, color_hex = %s, accent_hex = %s,
                    garment_type = %s, image_url = %s, rating_tenths = %s,
                    reviews_count = %s, sizes_json = %s, featured = %s,
                    specs_json = %s, manufacturer_json = %s, is_active = 1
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
                    specs_str,
                    mfg_str,
                    item[0],
                ),
            )
