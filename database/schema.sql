-- STYLE POINTS Clothing Store — Complete MySQL 8.0+ Schema & Master Seed Data
-- Includes all master tables (categories, brands, products) and transactional tables.
-- Import with: mysql -u root -p < database/schema.sql

CREATE DATABASE IF NOT EXISTS style_point
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE style_point;

-- 1. Master Table: Categories
CREATE TABLE IF NOT EXISTS categories (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  slug VARCHAR(80) NOT NULL UNIQUE,
  name VARCHAR(60) NOT NULL UNIQUE,
  subtitle VARCHAR(120) NOT NULL,
  garment_type VARCHAR(40) NOT NULL DEFAULT 'tee',
  image_url VARCHAR(255) DEFAULT NULL,
  display_order INT UNSIGNED NOT NULL DEFAULT 0,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 2. Master Table: Clothing Brands
CREATE TABLE IF NOT EXISTS brands (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  slug VARCHAR(80) NOT NULL UNIQUE,
  name VARCHAR(60) NOT NULL UNIQUE,
  tagline VARCHAR(160) NOT NULL,
  description TEXT NOT NULL,
  official_url VARCHAR(255) NOT NULL,
  site_label VARCHAR(120) NOT NULL,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 3. Customer & Admin Accounts
CREATE TABLE IF NOT EXISTS users (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(190) NOT NULL UNIQUE,
  phone VARCHAR(20) DEFAULT NULL,
  accepted_terms_at DATETIME DEFAULT NULL,
  password_hash VARCHAR(255) NOT NULL,
  role ENUM('customer', 'admin') NOT NULL DEFAULT 'customer',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 4. Authenticated Sessions & CSRF Tokens
CREATE TABLE IF NOT EXISTS sessions (
  id VARCHAR(128) NOT NULL PRIMARY KEY,
  user_id BIGINT UNSIGNED NOT NULL,
  csrf_token VARCHAR(128) NOT NULL,
  expires_at DATETIME NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_sessions_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  INDEX idx_sessions_expires (expires_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 5. Master Table: Products Catalog
CREATE TABLE IF NOT EXISTS products (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  slug VARCHAR(120) NOT NULL UNIQUE,
  name VARCHAR(160) NOT NULL,
  brand_line VARCHAR(60) NOT NULL DEFAULT 'STYLE POINTS',
  category VARCHAR(60) NOT NULL,
  tagline VARCHAR(200) NOT NULL,
  description TEXT NOT NULL,
  price_cents INT UNSIGNED NOT NULL,
  mrp_cents INT UNSIGNED DEFAULT NULL,
  badge VARCHAR(40) DEFAULT NULL,
  section_tag VARCHAR(24) NOT NULL DEFAULT 'featured',
  color_name VARCHAR(60) NOT NULL,
  color_hex VARCHAR(7) NOT NULL,
  accent_hex VARCHAR(7) NOT NULL,
  garment_type VARCHAR(40) NOT NULL,
  image_url VARCHAR(255) DEFAULT NULL,
  rating_tenths TINYINT UNSIGNED NOT NULL DEFAULT 45,
  reviews_count INT UNSIGNED NOT NULL DEFAULT 120,
  sizes_json VARCHAR(200) NOT NULL,
  stock INT UNSIGNED NOT NULL DEFAULT 0,
  featured TINYINT(1) NOT NULL DEFAULT 0,
  is_active TINYINT(1) NOT NULL DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  INDEX idx_products_category (category),
  INDEX idx_products_brand (brand_line),
  INDEX idx_products_featured (featured)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 6. Shopping Cart Items
CREATE TABLE IF NOT EXISTS cart_items (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  cart_token VARCHAR(128) NOT NULL,
  user_id BIGINT UNSIGNED DEFAULT NULL,
  product_id BIGINT UNSIGNED NOT NULL,
  size VARCHAR(16) NOT NULL,
  quantity INT UNSIGNED NOT NULL DEFAULT 1,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_cart_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  CONSTRAINT fk_cart_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
  UNIQUE KEY uq_cart_item (cart_token, product_id, size),
  INDEX idx_cart_token (cart_token),
  INDEX idx_cart_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 7. Orders Header
CREATE TABLE IF NOT EXISTS orders (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  order_number VARCHAR(32) NOT NULL UNIQUE,
  user_id BIGINT UNSIGNED DEFAULT NULL,
  customer_name VARCHAR(120) NOT NULL,
  customer_email VARCHAR(190) NOT NULL,
  shipping_address VARCHAR(300) NOT NULL,
  city VARCHAR(100) NOT NULL,
  postal_code VARCHAR(30) NOT NULL,
  subtotal_cents INT UNSIGNED NOT NULL,
  shipping_cents INT UNSIGNED NOT NULL,
  tax_cents INT UNSIGNED NOT NULL,
  total_cents INT UNSIGNED NOT NULL,
  status ENUM('confirmed', 'processing', 'shipped', 'delivered', 'cancelled') NOT NULL DEFAULT 'confirmed',
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
  CONSTRAINT fk_orders_user FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL,
  INDEX idx_orders_user (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 8. Order Line Items
CREATE TABLE IF NOT EXISTS order_items (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  order_id BIGINT UNSIGNED NOT NULL,
  product_id BIGINT UNSIGNED NOT NULL,
  product_name VARCHAR(160) NOT NULL,
  size VARCHAR(16) NOT NULL,
  quantity INT UNSIGNED NOT NULL,
  unit_price_cents INT UNSIGNED NOT NULL,
  CONSTRAINT fk_order_items_order FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
  CONSTRAINT fk_order_items_product FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE RESTRICT
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 9. Newsletter Subscribers
CREATE TABLE IF NOT EXISTS newsletter_subscribers (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(190) NOT NULL UNIQUE,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- 10. Contact & Support Messages
CREATE TABLE IF NOT EXISTS contact_messages (
  id BIGINT UNSIGNED NOT NULL AUTO_INCREMENT PRIMARY KEY,
  full_name VARCHAR(120) NOT NULL,
  email VARCHAR(190) NOT NULL,
  subject VARCHAR(160) NOT NULL,
  message TEXT NOT NULL,
  created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Seed Master Categories (7)
INSERT IGNORE INTO categories (slug, name, subtitle, garment_type, image_url, display_order)
VALUES
  ('women-ethnic', 'Women Ethnic', 'Sarees & Kurtis', 'saree', '/assets/products/chanderi_silk_saree.jpg', 1),
  ('women-western', 'Women Western', 'Maxi & Midi Dresses', 'dress', '/assets/products/white_floral_maxi.jpg', 2),
  ('men-formal-casual', 'Men Formal & Casual', 'Blazers & Shirts', 'blazer', '/assets/products/beige_formal_blazer.jpg', 3),
  ('men-traditional', 'Men Traditional', 'Kurtas & Sherwanis', 'kurta', '/assets/products/royal_silk_sherwani.jpg', 4),
  ('denim-bottoms', 'Denim & Bottoms', 'Jeans & Trousers', 'denim', '/assets/products/selvedge_denim_outfit.jpg', 5),
  ('active-inners', 'Active & Inners', 'Sport & Thermals', 'hoodie', '/assets/products/tech_fleece_activewear.jpg', 6),
  ('accessories', 'Accessories', 'Totes, Caps & Frames', 'tote', '/assets/products/accessories_collection.jpg', 7),
  ('watches', 'Watches', 'Chronograph & Analog', 'watch', '/assets/products/mens_watches.jpg', 8),
  ('winter-store', 'Winter Store', 'Sweaters, Coats & Knits', 'sweater', '/assets/products/winter_store_knitwear.jpg', 9),
  ('jackets-sweatshirts', 'Jackets & Sweatshirts', 'Bombers & Fleece Crews', 'jacket', '/assets/products/winter_jackets_sweatshirts.jpg', 10),
  ('formal-shoes', 'Formal Shoes', 'Oxfords, Derbies & Loafers', 'shoe', '/assets/products/mens_formal_shoes.jpg', 11);

-- Seed Master Clothing Brands (12)
INSERT IGNORE INTO brands (slug, name, tagline, description, official_url, site_label)
VALUES
  ('style-points', 'STYLE POINTS', 'House Atelier · Everyday Comfort', 'Signature georgette dresses, slim everyday chinos, modal thermals, and frosted canvas carryalls.', 'https://stylepoints.in/', 'stylepoints.in'),
  ('raymond', 'RAYMOND', 'The Complete Man · Suiting & Blazers', 'Fine-spun Italian stretch wool blazers, tailored formal trousers, Egyptian cotton shirts, and eyewear.', 'https://myraymond.com/', 'myraymond.com'),
  ('manyavar', 'MANYAVAR', 'Celebration & Heritage Ethnic Wear', 'Banarasi brocade sherwanis, handloom linen kurtas, dhotis, and zardozi festive lehengas.', 'https://www.manyavar.com/', 'manyavar.com'),
  ('fabindia', 'FABINDIA', 'Artisanal Handloom & Natural Fibers', 'Handwoven Chanderi silk sarees, pure mulmul Chikankari kurta sets, and hand-block printed dresses.', 'https://www.fabindia.com/', 'fabindia.com'),
  ('allen-solly', 'ALLEN SOLLY', 'Smart-Casual & Workwear Silhouettes', 'Mercerized cotton shirts, studio knit polos, and fluid A-line work-to-weekend dresses.', 'https://www.allensolly.com/', 'allensolly.com'),
  ('levis', 'LEVI''S', 'Original Selvedge Denim Heritage', '13.5oz-14oz Japanese selvedge tapered jeans and classic Type-III trucker denim jackets.', 'https://www.levi.in/', 'levi.in'),
  ('nike-active', 'NIKE ACTIVE', 'Performance Fleece & Athletic Wear', 'Moisture-wicking Dri-Fit tapered track pants, thermal tech fleece hoodies, and 6-panel twill caps.', 'https://www.nike.com/in/', 'nike.com/in'),
  ('zara-studio', 'ZARA STUDIO', 'Editorial Tailoring & Modern Silhouettes', 'Double-breasted belted linen trench coats, bias-cut satin wrap dresses, and minimalist buckle totes.', 'https://www.zara.com/in/', 'zara.com/in'),
  ('hm-essentials', 'H&M ESSENTIALS', 'Contemporary Streetwear & Relaxed Linens', 'Drop-shoulder organic French terry hoodies, relaxed resort linen shirts, and utility carpenter denim.', 'https://www2.hm.com/en_in/index.html', 'hm.com/in'),
  ('peter-england', 'PETER ENGLAND', 'Classic Executive Shirts & Bandhgalas', 'Textured jacquard Nehru jackets and wrinkle-free Giza cotton micro-check formal shirts.', 'https://www.peterengland.com/', 'peterengland.com'),
  ('biba', 'BIBA', 'Festive Anarkali Suits & Ethnic Co-ords', 'Floor-grazing gota-patti Anarkali suit sets and hand-printed cambric cotton kurta co-ords.', 'https://www.biba.in/', 'biba.in'),
  ('puma-sport', 'PUMA SPORT', 'Motorsport Trackwear & Running Essentials', 'Wind-resistant ripstop track jackets and breathable DryCell mesh-panel running caps.', 'https://in.puma.com/', 'in.puma.com'),
  ('flipkart-genz-men', 'FLIPKART GEN-Z MEN', 'Gen-Z AW ''26 Urban Drop · Flipkart Store', 'Oversized streetwear tees, oxblood leather shackets, washed barrel-fit denim, Korean pleated trousers, and Indie-Core kurtas — all under Rs.2,000.', 'https://www.flipkart.com/ls-aw-gen-z-men-ub-at-store?pageUID=1798267035802', 'flipkart.com/gen-z-men'),
  ('curren-watches', 'CURREN & LOUIS DEVIN', 'Men''s Watches · Flipkart Popularity Pick', 'Chronograph quartz watches, two-tone emerald straps, and dress analog dials by Curren, Louis Devin, SKMEI, Fogg & Daniel Radcliffe.', 'https://www.flipkart.com/watches/pr?sid=r18%2Cf13&sort=popularity&p%5B%5D=facets.ideal_for%255B%255D%3DMen&param=4579', 'flipkart.com/watches'),
  ('flipkart-winter-store', 'FLIPKART WINTER STORE', 'Winter Store · Knitwear, Overcoats & Warm Sets', 'Ribbed pullovers, wool-blend winter overcoats, cozy mufflers, and cold-weather essentials curated from Flipkart Winter Store.', 'https://www.flipkart.com/ls-bf-winter-at-store?param=89876567', 'flipkart.com/winter-store'),
  ('wrogn-metronaut', 'WROGN & METRONAUT', 'Jackets & Sweatshirts · Flipkart Winter Wear', 'Solid casual bomber jackets, colorblock zip layers, and heavyweight fleece sweatshirts from Wrogn, Metronaut, Wildcraft & Force NXT.', 'https://www.flipkart.com/clothing-and-accessories/winter-wear/~cs-63f0r16b4e/pr?sid=clo%2Cqvw&collection-tab-name=Jackets%2C+Swearshirts&param=2435', 'flipkart.com/jackets-sweatshirts'),
  ('bata-liberty', 'BATA & LIBERTY', 'Men''s Formal Shoes · Flipkart Footwear Collection', 'Tan PU-sole Oxfords, black leather token Derbies, and metal-buckle slip-on formal loafers from Bata, Liberty Fortune & Rockfield.', 'https://www.flipkart.com/mens-footwear/mens-formal-shoes/pr?sid=osp%2Ccil%2Cssb&param=wj432w', 'flipkart.com/formal-shoes');

-- Seed Master Products Catalog (36 Branded Clothes & Styles)
INSERT IGNORE INTO products
  (slug, name, brand_line, category, tagline, description, price_cents, mrp_cents, badge, section_tag, color_name, color_hex, accent_hex, garment_type, image_url, rating_tenths, reviews_count, sizes_json, stock, featured)
VALUES
  ('sp-floral-georgette-maxi', 'White Floral Georgette Maternity Maxi Dress', 'STYLE POINTS', 'Women Western', 'Flowy layered georgette silhouette', 'Breathable ivory georgette maxi dress tailored with subtle empire gathers for all-day comfort and effortless elegance.', 181900, 259900, '30% Off', 'recent', 'Ivory Bloom', '#f3ede7', '#bd8863', 'dress', '/assets/products/white_floral_maxi.jpg', 46, 1240, '["S","M","L","XL"]', 18, 1),
  ('sp-navy-aline-midi', 'Navy Blue A-Line Maternity Midi Dress', 'ALLEN SOLLY', 'Women Western', 'Soft viscose-crepe drape', 'Flattering A-line midi with concealed side nursing zip, scalloped sleeve detail, and wrinkle-resistant travel fabric.', 72400, 249900, 'Hot', 'recent', 'Midnight Navy', '#1e3a5f', '#d4a373', 'dress', '/assets/products/navy_aline_midi.jpg', 44, 980, '["XS","S","M","L","XL"]', 22, 1),
  ('sp-pink-floral-midi', 'Rose Floral Pleated Midi Dress', 'STYLE POINTS', 'Women Western', 'Hand-drawn botanical print', 'Lightweight crepe midi dress featuring cinched waist tie, puff cuffs, and soft modal lining.', 99900, 289900, 'New', 'recent', 'Blush Rose', '#b56576', '#f4a261', 'dress', '/assets/products/rose_floral_midi.jpg', 45, 612, '["S","M","L","XL"]', 16, 0),
  ('sp-emerald-maxi-dress', 'Emerald & Ivory Floral Maxi Dress', 'FABINDIA', 'Women Western', 'Hand-block printed cotton-silk', 'Airy ankle-length maxi crafted in breathable cotton-silk with pintuck bodice and side pockets.', 93700, 435000, 'Deal', 'recent', 'Forest Sage', '#3a5a40', '#dda15e', 'dress', '/assets/products/white_floral_maxi.jpg', 43, 418, '["XS","S","M","L"]', 14, 0),
  ('fabindia-chanderi-saree', 'Chanderi Woven Zari Silk Saree', 'FABINDIA', 'Women Ethnic', 'Handloom Chanderi silk-cotton', 'Lustrous taupe-gold Chanderi saree with delicate zari pallu border and matching unstitched blouse piece.', 179900, 279900, 'Signature', 'featured', 'Warm Camel', '#bd8863', '#473020', 'saree', '/assets/products/chanderi_silk_saree.jpg', 48, 1840, '["FREE SIZE"]', 12, 1),
  ('sp-anarkali-kurta-set', 'Embroidered Chikankari Kurta & Palazzo Set', 'FABINDIA', 'Women Ethnic', 'Pure mulmul cotton weave', 'Intricate tonal Chikankari embroidery along the yoke paired with wide-leg flared palazzo trousers.', 139900, 229900, 'Bestseller', 'trending', 'Almond Cream', '#e8dfd5', '#8c5a3c', 'kurta', '/assets/products/chikankari_kurta_set.jpg', 47, 2190, '["XS","S","M","L","XL"]', 24, 1),
  ('manyavar-festive-lehenga', 'Velvet Zardozi Festive Lehenga Choli', 'MANYAVAR', 'Women Ethnic', 'Artisanal festive embroidery', 'Rich espresso-plum lehenga skirt with mirror-accented choli and sheer organza dupatta.', 194900, 349900, 'Festive', 'featured', 'Plum Espresso', '#4a2c3a', '#d4a373', 'saree', '/assets/products/velvet_festive_lehenga.jpg', 49, 530, '["S","M","L","XL"]', 8, 1),
  ('manyavar-ivory-sherwani', 'Royal Jacquard Silk Kurta & Sherwani', 'MANYAVAR', 'Men Traditional', 'Woven Banarasi brocade collar', 'Tailored straight-cut festive kurta set with antique brass buttons and crisp churidar trousers.', 184900, 299900, 'Wedding Edit', 'featured', 'Sandstone Gold', '#c7b2a1', '#473020', 'kurta', '/assets/products/royal_silk_sherwani.jpg', 48, 745, '["S","M","L","XL","XXL"]', 15, 1),
  ('manyavar-cotton-kurta', 'Classic Handloom Linen Kurta & Dhoti', 'MANYAVAR', 'Men Traditional', 'Breathable pure linen-cotton', 'Relaxed mandarin-collar kurta paired with traditional bordered vesti dhoti for effortless festive dressing.', 179900, 249900, 'New', 'trending', 'Warm Ivory', '#efe8df', '#bd8863', 'kurta', '/assets/products/royal_silk_sherwani.jpg', 45, 620, '["S","M","L","XL"]', 26, 0),
  ('raymond-slim-trousers', 'Men Slim Fit Tailored Formal Trousers', 'RAYMOND', 'Men Formal & Casual', 'Fine-spun wool-poly suiting', 'Sharp crease-resistant formal trousers with concealed hook closure and breathable satin waistband.', 129900, 199900, 'Trending', 'trending', 'Espresso Brown', '#473020', '#bd8863', 'trouser', '/assets/products/black_formal_shirt.jpg', 44, 1520, '["30","32","34","36","38"]', 32, 1),
  ('raymond-beige-blazer', 'Men Self-Design Single-Breasted Formal Blazer', 'RAYMOND', 'Men Formal & Casual', 'Italian stretch wool blend', 'Structured two-button slim blazer with notch lapel, double back vents, and brushed horn buttons.', 189900, 299900, 'Runway', 'featured', 'Sandstone Beige', '#c7b2a1', '#473020', 'blazer', '/assets/products/beige_formal_blazer.jpg', 47, 490, '["38","40","42","44"]', 10, 1),
  ('raymond-black-formal-shirt', 'Men Black Comfy Slim Fit Formal Shirt', 'RAYMOND', 'Men Formal & Casual', '100% Egyptian two-ply cotton', 'Subtle micro-check weave with crisp spread collar, mitered cuffs, and zero-iron finish.', 134900, 199900, 'Featured', 'featured', 'Obsidian Black', '#252525', '#bd8863', 'shirt', '/assets/products/black_formal_shirt.jpg', 46, 1110, '["S","M","L","XL"]', 25, 1),
  ('allen-solly-maroon-shirt', 'Men Maroon Solid Slim Pure Cotton Shirt', 'ALLEN SOLLY', 'Men Formal & Casual', 'Mercerized long-staple cotton', 'Rich burgundy formal-to-evening shirt with tonal embroidered crest and curved hem.', 99900, 179900, '44% Off', 'featured', 'Deep Maroon', '#5c242b', '#e6ccb2', 'shirt', '/assets/products/maroon_shirt_chinos.jpg', 43, 890, '["S","M","L","XL"]', 28, 0),
  ('allen-solly-chevron-shirt', 'Men Blue Classic Chevron Printed Cotton Shirt', 'ALLEN SOLLY', 'Men Formal & Casual', 'Soft-washed breathable poplin', 'Refined micro-chevron pattern designed for modern desk-to-dinner versatility.', 159900, 229900, 'New', 'featured', 'Slate Blue', '#335c81', '#bd8863', 'shirt', '/assets/products/black_formal_shirt.jpg', 44, 410, '["S","M","L","XL"]', 21, 0),
  ('allen-solly-mercerized-polo', 'Signature Knit Collar Studio Polo', 'ALLEN SOLLY', 'Men Formal & Casual', '240gsm combed cotton pique', 'Minimalist buttonless Johnny collar polo with ribbed cuffs and silky mercerized handfeel.', 119900, 169900, 'Core', 'trending', 'Camel Olive', '#6b5b45', '#d4a373', 'polo', '/assets/products/maroon_shirt_chinos.jpg', 45, 730, '["S","M","L","XL"]', 34, 0),
  ('sp-slim-casual-trouser', 'Men Everyday Slim Chino Trouser', 'STYLE POINTS', 'Denim & Bottoms', 'Stretch organic cotton twill', 'Soft-peached slim casual trousers engineered for daily work and weekend travel.', 80000, 149900, 'Value', 'trending', 'Warm Taupe', '#8d7b68', '#473020', 'trouser', '/assets/products/maroon_shirt_chinos.jpg', 42, 1640, '["30","32","34","36","38"]', 40, 1),
  ('levis-512-selvedge-jeans', 'Selvedge Tapered Stretch Denim Jeans', 'LEVI''S', 'Denim & Bottoms', '13.5oz Japanese comfort denim', 'Classic mid-rise tapered denim with vintage indigo rinse and reinforced copper rivets.', 159900, 249900, 'Iconic', 'trending', 'Indigo Rinse', '#1e3a5f', '#bd8863', 'denim', '/assets/products/selvedge_denim_outfit.jpg', 47, 2310, '["30","32","34","36"]', 27, 1),
  ('levis-trucker-jacket', 'Heritage Type-III Selvedge Denim Jacket', 'LEVI''S', 'Denim & Bottoms', '14oz heavyweight organic denim', 'Boxy cropped trucker jacket with pleated front placket and antique brass shank buttons.', 179900, 279900, 'Branded', 'featured', 'Deep Indigo', '#172554', '#d4a373', 'jacket', '/assets/products/selvedge_denim_outfit.jpg', 48, 880, '["S","M","L","XL"]', 15, 1),
  ('nike-dri-track-pants', 'Dri-Fit Tapered Training Track Pants', 'NIKE ACTIVE', 'Active & Inners', '4-way stretch moisture-wicking', 'Lightweight articulated track pants with zippered ankle cuffs and secure phone pocket.', 189900, 249900, 'Sport', 'trending', 'Charcoal Slate', '#2b2d42', '#bd8863', 'trouser', '/assets/products/tech_fleece_activewear.jpg', 46, 1920, '["S","M","L","XL"]', 30, 1),
  ('nike-tech-fleece-hoodie', 'Tech Fleece Pullover Studio Hoodie', 'NIKE ACTIVE', 'Active & Inners', '420gsm double-knit thermal fleece', 'Structured scuba hood, bonded sleeve zip pocket, and ultra-soft brushed interior.', 169900, 259900, 'New Drop', 'featured', 'Mocha Slate', '#5c4b43', '#e6ccb2', 'hoodie', '/assets/products/tech_fleece_activewear.jpg', 48, 1430, '["S","M","L","XL"]', 19, 1),
  ('sp-thermal-camisole-set', 'Modal Ribbed Thermal & Lounge Set', 'STYLE POINTS', 'Active & Inners', 'Ultra-soft beechwood modal blend', 'Breathable second-skin thermal camisole and sleepwear essentials for year-round layering.', 64900, 99900, 'Essential', 'recent', 'Soft Sand', '#d8c7b8', '#473020', 'tee', '/assets/products/chikankari_kurta_set.jpg', 44, 960, '["XS","S","M","L","XL"]', 45, 0),
  ('sp-frosted-glass-tote', 'Atelier Frosted Canvas & Leather Tote', 'STYLE POINTS', 'Accessories', 'Coated translucent canvas & calfskin', 'Spacious everyday carryall featuring 16-inch laptop sleeve, magnetic clasp, and brass hardware.', 169900, 239900, 'Signature', 'recent', 'Espresso Glass', '#473020', '#c7b2a1', 'tote', '/assets/products/accessories_collection.jpg', 46, 540, '["ONE SIZE"]', 17, 1),
  ('nike-heritage-cap', 'Structured Twill 6-Panel Heritage Cap', 'NIKE ACTIVE', 'Accessories', 'Washed organic cotton twill', 'Curved brim cap with laser-vented eyelets and tonal embroidered Style Points emblem.', 79900, 119900, 'Drop', 'trending', 'Warm Espresso', '#473020', '#bd8863', 'cap', '/assets/products/accessories_collection.jpg', 45, 1190, '["ONE SIZE"]', 38, 0),
  ('raymond-acetate-frames', 'Sculpted Tortoiseshell Acetate Sunglasses', 'RAYMOND', 'Accessories', 'Hand-finished bio-acetate & UV400', 'Warm amber-tortoise frames with polarized espresso lenses and brushed titanium hinges.', 129900, 199900, 'Limited', 'featured', 'Tortoise Amber', '#5c3a21', '#d4a373', 'sunglasses', '/assets/products/accessories_collection.jpg', 47, 380, '["ONE SIZE"]', 14, 0),
  ('zara-belted-trench', 'Double-Breasted Belted Linen Trench Coat', 'ZARA STUDIO', 'Women Western', 'Tailored European linen-cotton', 'Longline belted trench silhouette with storm lapel, horn buttons, and fluid drape.', 189900, 299900, 'Runway', 'featured', 'Sandstone Oat', '#c7b2a1', '#473020', 'coat', '/assets/products/beige_formal_blazer.jpg', 47, 640, '["XS","S","M","L"]', 14, 1),
  ('zara-satin-wrap-dress', 'Draped Satin Wrap Midi Dress', 'ZARA STUDIO', 'Women Western', 'Lustrous bias-cut satin weave', 'Flattering V-neck wrap dress with tie waist and softly flared flutter cuffs.', 154900, 239900, 'New Style', 'recent', 'Blush Rose', '#b56576', '#f4a261', 'dress', '/assets/products/rose_floral_midi.jpg', 46, 815, '["XS","S","M","L","XL"]', 19, 1),
  ('zara-sculpted-tote', 'Minimalist Architectural Buckle Tote', 'ZARA STUDIO', 'Accessories', 'Pebbled vegan leather & brass trim', 'Structured daily tote with detachable crossbody strap and interior zip organizer.', 139900, 219900, 'Trending', 'trending', 'Espresso Tan', '#473020', '#bd8863', 'tote', '/assets/products/accessories_collection.jpg', 45, 520, '["ONE SIZE"]', 22, 0),
  ('hm-oversized-hoodie', 'Relaxed Drop-Shoulder French Terry Hoodie', 'H&M ESSENTIALS', 'Active & Inners', '400gsm organic brushed cotton', 'Boxy streetwear hoodie featuring double-lined hood and rib-knit cuffs.', 179900, 249900, 'Bestseller', 'trending', 'Mocha Slate', '#5c4b43', '#e6ccb2', 'hoodie', '/assets/products/tech_fleece_activewear.jpg', 45, 1490, '["XS","S","M","L","XL"]', 36, 1),
  ('hm-linen-resort-shirt', 'Relaxed-Fit Pure Linen Resort Shirt', 'H&M ESSENTIALS', 'Men Formal & Casual', 'Breathable washed European flax', 'Easy camp-collar summer shirt crafted for coastal travel and weekend layering.', 149900, 219900, 'New Drop', 'recent', 'Warm Taupe', '#8d7b68', '#473020', 'shirt', '/assets/products/maroon_shirt_chinos.jpg', 44, 930, '["S","M","L","XL"]', 29, 0),
  ('hm-wide-cargo-jeans', 'Loose Utility Carpenter Denim Jeans', 'H&M ESSENTIALS', 'Denim & Bottoms', '13oz rigid organic cotton denim', 'Wide-leg carpenter cut with utility side pockets and reinforced triple stitching.', 144900, 219900, 'Street', 'trending', 'Indigo Rinse', '#1e3a5f', '#bd8863', 'denim', '/assets/products/selvedge_denim_outfit.jpg', 46, 1120, '["30","32","34","36"]', 24, 1),
  ('pe-nehru-jacket', 'Textured Jacquard Bandhgala Nehru Jacket', 'PETER ENGLAND', 'Men Traditional', 'Woven silk-blend jacquard', 'Sleeveless tailored Bandhgala vest with antique metallic buttons and welt pocket.', 164900, 249900, 'Festive', 'featured', 'Sandstone Gold', '#c7b2a1', '#473020', 'vest', '/assets/products/royal_silk_sherwani.jpg', 47, 780, '["38","40","42","44"]', 18, 1),
  ('pe-checked-work-shirt', 'Wrinkle-Free Micro-Check Executive Shirt', 'PETER ENGLAND', 'Men Formal & Casual', 'Easy-care Giza cotton blend', 'Crisp spread-collar formal shirt engineered for all-day crease resistance.', 139900, 199900, '30% Off', 'trending', 'Obsidian Slate', '#252525', '#bd8863', 'shirt', '/assets/products/black_formal_shirt.jpg', 45, 1650, '["S","M","L","XL"]', 42, 0),
  ('biba-anarkali-suit', 'Gota-Patti Festive Anarkali Suit Set', 'BIBA', 'Women Ethnic', 'Flared Chanderi & organza dupatta', 'Floor-grazing Anarkali kurta with gold gota-patti border, churidar, and printed dupatta.', 184900, 289900, 'Festive', 'featured', 'Plum Espresso', '#4a2c3a', '#d4a373', 'kurta', '/assets/products/velvet_festive_lehenga.jpg', 48, 1340, '["XS","S","M","L","XL"]', 16, 1),
  ('biba-cotton-coord-kurta', 'Hand-Printed Festive Kurta & Dupatta Co-ord', 'BIBA', 'Women Ethnic', '100% breathable Cambric cotton', 'Straight calf-length embroidered kurta paired with relaxed straight pants and airy dupatta.', 139900, 219900, 'New Style', 'recent', 'Almond Cream', '#e8dfd5', '#8c5a3c', 'kurta', '/assets/products/chikankari_kurta_set.jpg', 46, 1080, '["S","M","L","XL"]', 25, 0),
  ('puma-track-jacket', 'Motorsport Woven Zip Track Jacket', 'PUMA SPORT', 'Active & Inners', 'Lightweight wind-resistant ripstop', 'Athletic full-zip track jacket with contrast piping and zippered side pockets.', 174900, 269900, 'Sport', 'featured', 'Charcoal Slate', '#2b2d42', '#bd8863', 'bomber', '/assets/products/tech_fleece_activewear.jpg', 47, 1210, '["S","M","L","XL"]', 21, 1),
  ('puma-training-cap', 'DryCell Mesh-Panel Running Cap', 'PUMA SPORT', 'Accessories', 'Moisture-wicking performance mesh', 'Featherlight curved visor cap with reflective piping and adjustable hook-and-loop back.', 89900, 129900, 'Active', 'trending', 'Warm Espresso', '#473020', '#bd8863', 'cap', '/assets/products/accessories_collection.jpg', 45, 840, '["ONE SIZE"]', 45, 0),
  ('fk-genz-oxblood-leather-shirt', 'Oxblood Cropped Leather Zip Shacket', 'FLIPKART GEN-Z MEN', 'Men Formal & Casual', 'AW ''26 Gen-Z structured zip overshirt', 'Deep burgundy-oxblood boxy cropped leatherette zip shacket styled for layered Gen-Z autumn-winter street fits.', 149900, 299900, '50% Off', 'trending', 'Oxblood Wine', '#5c242b', '#bd8863', 'jacket', '/assets/products/black_formal_shirt.jpg', 47, 1420, '["S","M","L","XL"]', 22, 1),
  ('fk-genz-barrel-wash-jeans', 'Washed Indigo Barrel-Fit Wide Jeans', 'FLIPKART GEN-Z MEN', 'Denim & Bottoms', 'Relaxed barrel silhouette washed denim', 'Mid-light vintage faded blue barrel-leg denim engineered with wide architectural drape and contrast seams.', 119900, 249900, 'Min. 50% Off', 'trending', 'Vintage Indigo', '#2e4a70', '#d4a373', 'denim', '/assets/products/selvedge_denim_outfit.jpg', 46, 1890, '["30","32","34","36"]', 28, 1),
  ('fk-genz-worldwide-jersey', 'Worldwide 88 Oversized Mesh V-Neck Jersey', 'FLIPKART GEN-Z MEN', 'Active & Inners', 'Mood Board Street Style relaxed jersey', 'Forest green breathable mesh sports jersey with cream contrast V-collar trim and drop-shoulder relaxed fit.', 89900, 189900, 'Street Style', 'recent', 'Forest Green', '#264635', '#f3ede7', 'tee', '/assets/products/tech_fleece_activewear.jpg', 47, 1160, '["S","M","L","XL"]', 34, 1),
  ('fk-genz-raglan-varsity-tee', 'Contrast Raglan Sleeve Varsity Oversized Tee', 'FLIPKART GEN-Z MEN', 'Active & Inners', 'Heavyweight combed cotton streetwear tee', 'Retro athletic raglan sleeve oversized t-shirt in crimson and warm ivory built for effortless everyday layering.', 49900, 129900, 'Price Steal', 'recent', 'Crimson Ivory', '#8f2d38', '#e6ccb2', 'tee', '/assets/products/maroon_shirt_chinos.jpg', 45, 2340, '["XS","S","M","L","XL"]', 48, 0),
  ('fk-genz-dusty-sage-korean-pants', 'Dusty Sage Pleated Korean Relaxed Trousers', 'FLIPKART GEN-Z MEN', 'Denim & Bottoms', 'Wide pleated Korean trouser cut', 'Dusty sage double-pleated wide trousers inspired by AW ''26 film-strip palettes with crisp tailored crease.', 109900, 229900, 'Film Drop', 'featured', 'Dusty Sage', '#556b5d', '#c7b2a1', 'trouser', '/assets/products/maroon_shirt_chinos.jpg', 47, 980, '["30","32","34","36"]', 26, 1),
  ('fk-genz-terracotta-knit-polo', 'Red-Earth Textured Open-Collar Knit Polo', 'FLIPKART GEN-Z MEN', 'Men Formal & Casual', 'Waffle-knit autumn resort polo', 'Warm rust terracotta textured knit polo with open Johnny collar and breathable cotton-blend drape.', 94900, 199900, 'Aura Fit', 'recent', 'Red Earth', '#a84a32', '#f3ede7', 'polo', '/assets/products/maroon_shirt_chinos.jpg', 46, 790, '["S","M","L","XL"]', 30, 0),
  ('fk-genz-teal-camp-shirt', 'Teal Cloud-Dancer Camp-Collar Linen Shirt', 'FLIPKART GEN-Z MEN', 'Men Formal & Casual', 'Boxy cropped resort & winter-layer shirt', 'Muted ocean-teal relaxed boxy shirt designed to pair effortlessly with cream Korean pleated trousers.', 84900, 179900, 'Trending', 'trending', 'Ocean Teal', '#2b6777', '#f3ede7', 'shirt', '/assets/products/black_formal_shirt.jpg', 45, 865, '["S","M","L","XL"]', 32, 0),
  ('fk-genz-indie-jacquard-kurta', 'Indie-Core Jacquard Straight Men Kurta', 'FLIPKART GEN-Z MEN', 'Men Traditional', 'Self-design textured festive kurta', 'Contemporary straight-cut woven jacquard kurta crafted for Indie-Core wedding & festive layering under Rs.400.', 39900, 129900, '69% Off', 'featured', 'Sandstone Cream', '#c7b2a1', '#473020', 'kurta', '/assets/products/royal_silk_sherwani.jpg', 46, 3120, '["S","M","L","XL","XXL"]', 50, 1),
  ('fk-genz-doomsday-graphic-hoodie', 'Doomsday Drop Heavyweight Graphic Hoodie', 'FLIPKART GEN-Z MEN', 'Active & Inners', '440gsm brushed urban fleece drop', 'Boxy drop-shoulder graphic streetwear hoodie with double-layer hood and bold winter contrast chest print.', 134900, 279900, 'New Drop', 'featured', 'Charcoal Espresso', '#2b2421', '#bd8863', 'hoodie', '/assets/products/tech_fleece_activewear.jpg', 48, 1670, '["S","M","L","XL"]', 24, 1),
  ('fk-genz-cobalt-utility-bomber', 'Electric Indigo Relaxed Utility Bomber Jacket', 'FLIPKART GEN-Z MEN', 'Men Formal & Casual', 'Structured AW ''26 urban outer layer', 'Relaxed indigo-cobalt winter bomber jacket with metal zip hardware, utility sleeve pocket, and warm quilted lining.', 164900, 349900, 'AW ''26', 'featured', 'Electric Indigo', '#263c7a', '#d4a373', 'bomber', '/assets/products/beige_formal_blazer.jpg', 47, 1040, '["S","M","L","XL"]', 18, 1),
  ('curren-emerald-chrono-watch', 'Curren Emerald Dial Chronograph Men Watch', 'CURREN & LOUIS DEVIN', 'Watches', 'Two-tone brushed gold & steel bracelet', 'Multi-subdial quartz chronograph watch with emerald-charcoal dial and water-resistant steel strap.', 149900, 349900, '57% Off', 'featured', 'Emerald Gold', '#1f4d3b', '#bd8863', 'watch', '/assets/products/mens_watches.jpg', 46, 3840, '["ONE SIZE"]', 28, 1),
  ('louis-devin-analog-watch', 'Louis Devin Rose-Espresso Analog Dress Watch', 'CURREN & LOUIS DEVIN', 'Watches', 'Slim minimalist formal analog dial', 'Clean sunray dial men''s watch with genuine stitched leather strap designed for office and evening wear.', 79900, 259900, '69% Off', 'trending', 'Espresso Rose', '#473020', '#d4a373', 'watch', '/assets/products/mens_watches.jpg', 45, 2910, '["ONE SIZE"]', 35, 0),
  ('skmei-daniel-men-watch', 'SKMEI Dual-Time Matte Steel Quartz Watch', 'CURREN & LOUIS DEVIN', 'Watches', 'Popular budget sporty analog watch', 'Scratch-resistant mineral crystal timepiece with luminous hands and alloy clasp under Rs.550.', 54900, 199900, '73% Off', 'recent', 'Obsidian Steel', '#252525', '#bd8863', 'watch', '/assets/products/mens_watches.jpg', 44, 5120, '["ONE SIZE"]', 42, 0),
  ('fk-winter-camel-knit', 'Camel Ribbed Merino-Blend Winter Pullover', 'FLIPKART WINTER STORE', 'Winter Store', 'Cozy fisherman ribbed crew sweater', 'Soft oatmeal-camel winter knit pullover engineered for warm cold-weather layering without bulk.', 119900, 249900, '52% Off', 'featured', 'Oatmeal Camel', '#c7b2a1', '#473020', 'sweater', '/assets/products/winter_store_knitwear.jpg', 47, 1780, '["S","M","L","XL"]', 24, 1),
  ('fk-winter-espresso-overcoat', 'Espresso Tailored Wool-Blend Winter Overcoat', 'FLIPKART WINTER STORE', 'Winter Store', 'Structured longline winter coat', 'Classic notch-lapel wool-blend winter overcoat with warm satin lining and deep welted hand pockets.', 189900, 449900, '58% Off', 'featured', 'Deep Espresso', '#473020', '#bd8863', 'coat', '/assets/products/winter_store_knitwear.jpg', 48, 1340, '["S","M","L","XL"]', 16, 1),
  ('fk-winter-check-muffler', 'Winter Store Woven Plaid Thermal Scarf & Knit Set', 'FLIPKART WINTER STORE', 'Winter Store', 'Brushed tartan check muffler combo', 'Ultra-soft brushed winter plaid muffler paired with a lightweight inner knit layer.', 44900, 119900, '63% Off', 'recent', 'Warm Taupe Plaid', '#8d7b68', '#473020', 'sweater', '/assets/products/winter_store_knitwear.jpg', 45, 2140, '["ONE SIZE"]', 40, 0),
  ('wrogn-espresso-bomber', 'Wrogn Espresso Solid Casual Winter Jacket', 'WROGN & METRONAUT', 'Jackets & Sweatshirts', 'Zip-front wind-resistant winter bomber', 'Tailored espresso-brown full-zip casual winter jacket with rib-knit collar, cuffs, and side pockets.', 179900, 399900, '55% Off', 'featured', 'Espresso Brown', '#473020', '#bd8863', 'jacket', '/assets/products/winter_jackets_sweatshirts.jpg', 46, 2650, '["S","M","L","XL"]', 20, 1),
  ('metronaut-fleece-sweatshirt', 'Metronaut Camel Heavyweight Crew Sweatshirt', 'WROGN & METRONAUT', 'Jackets & Sweatshirts', '360gsm brushed winter fleece pullover', 'Warm camel fleece crewneck sweatshirt designed for crisp daily wear and layered street outfits.', 47800, 149900, '68% Off', 'trending', 'Warm Camel', '#bd8863', '#473020', 'hoodie', '/assets/products/winter_jackets_sweatshirts.jpg', 45, 3420, '["XS","S","M","L","XL"]', 45, 1),
  ('wildcraft-fullsleeve-sweatshirt', 'Wildcraft Thermal Full-Sleeve Urban Sweatshirt', 'WROGN & METRONAUT', 'Jackets & Sweatshirts', 'Insulated outdoor-ready winter pullover', 'Soft-brushed cotton-poly fleece sweatshirt offering breathable winter warmth and reinforced seams.', 115900, 289900, '60% Off', 'recent', 'Mocha Khaki', '#6b5b45', '#e6ccb2', 'hoodie', '/assets/products/winter_jackets_sweatshirts.jpg', 47, 1890, '["S","M","L","XL"]', 29, 0),
  ('liberty-fortune-tan-oxford', 'Liberty Fortune Tan PU-Sole Formal Oxford Shoes', 'BATA & LIBERTY', 'Formal Shoes', 'Lightweight tan brogue-cap lace-ups', 'Burnished cognac-tan leatherette formal Oxford dress shoes with cushioned insole and lightweight PU sole.', 110900, 219900, '49% Off', 'featured', 'Burnished Tan', '#9c5a2d', '#473020', 'shoe', '/assets/products/mens_formal_shoes.jpg', 46, 3180, '["7","8","9","10","11"]', 25, 1),
  ('bata-token-black-laceup', 'Bata Token Black Lace-Up Men Formal Derby', 'BATA & LIBERTY', 'Formal Shoes', 'Classic boardroom black lace-up Derby', 'Polished black men''s formal Derby shoes built with grippy TPR outsole and all-day padded footbed.', 94900, 199900, '52% Off', 'trending', 'Jet Black', '#252525', '#bd8863', 'shoe', '/assets/products/mens_formal_shoes.jpg', 45, 4610, '["7","8","9","10","11"]', 32, 1),
  ('rockfield-buckle-loafer', 'Rockfield Black & Brown Formal Slip-On Loafer', 'BATA & LIBERTY', 'Formal Shoes', 'Effortless dress slip-on loafer', 'Sleek penny & metal-accents formal slip-on shoes under Rs.550 for meetings, weddings, and travel.', 54400, 399900, '86% Off', 'recent', 'Espresso Black', '#2b2421', '#d4a373', 'shoe', '/assets/products/mens_formal_shoes.jpg', 44, 2870, '["7","8","9","10"]', 38, 0);
