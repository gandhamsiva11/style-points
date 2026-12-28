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
  specs_json LONGTEXT DEFAULT NULL,
  manufacturer_json TEXT DEFAULT NULL,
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

-- Seed Master Categories (14)
INSERT IGNORE INTO categories (slug, name, subtitle, garment_type, image_url, display_order)
VALUES
  ('women-ethnic', 'Women Ethnic', 'Sarees & Kurtis', 'saree', '/assets/products/chanderi_silk_saree.jpg', 1),
  ('women-western', 'Women Western', 'Maxi & Midi Dresses', 'dress', '/assets/products/white_floral_maxi.jpg', 2),
  ('men-formal-casual', 'Men Formal & Casual', 'Blazers & Shirts', 'blazer', '/assets/products/beige_formal_blazer.jpg', 3),
  ('men-traditional', 'Men Traditional', 'Kurtas & Sherwanis', 'kurta', '/assets/products/royal_silk_sherwani.jpg', 4),
  ('denim-bottoms', 'Denim & Bottoms', 'Jeans & Trousers', 'denim', '/assets/products/selvedge_denim_outfit.jpg', 5),
  ('active-inners', 'Active & Inners', 'Sport & Thermals', 'hoodie', '/assets/products/tech_fleece_activewear.jpg', 6),
  ('accessories', 'Accessories', 'Totes, Caps & Frames', 'tote', '/assets/products/accessories_collection.jpg', 7),
  ('watches', 'Watches', 'AP, Fastrack & Analog', 'watch', '/assets/products/mens_watches.jpg', 8),
  ('winter-store', 'Winter Store', 'Sweaters, Coats & Knits', 'sweater', '/assets/products/winter_store_knitwear.jpg', 9),
  ('jackets-sweatshirts', 'Jackets & Sweatshirts', 'Bombers, Puffers & Fleece', 'jacket', '/assets/products/winter_jackets_sweatshirts.jpg', 10),
  ('formal-shoes', 'Formal Shoes', 'Oxfords, Derbies & Loafers', 'shoe', '/assets/products/mens_formal_shoes.jpg', 11),
  ('sports-shoes', 'Sports Shoes', 'Running & Training Kicks', 'shoe', '/assets/products/nike_revolution_sports_shoes.jpg', 12),
  ('college-travel-bags', 'College & Travel Bags', 'Backpacks & Duffels', 'tote', '/assets/products/skybags_college_backpack.jpg', 13),
  ('tshirts-streetwear', 'T-Shirts & Streetwear', 'Doomsday & Oversized Tees', 'tee', '/assets/products/doomsday_oversized_drop_tee.jpg', 14),
  ('women-sarees', 'Women Sarees', 'Kanjeevaram, Organza & Handloom', 'saree', '/assets/products/nalli_crimson_silk_saree.jpg', 15),
  ('women-shirts', 'Women Shirts', 'Poplin & Striped Tailored Tops', 'shirt', '/assets/products/mango_white_poplin_shirt.jpg', 16),
  ('women-jeans', 'Women Jeans', 'High-Rise Wide-Leg & Straight Denim', 'denim', '/assets/products/only_wideleg_women_jeans.jpg', 17),
  ('sports-watches', 'Sports Watches', 'Casio, Timex & Sonata Sports', 'watch', '/assets/products/casio_digital_sport_watch.jpg', 18),
  ('men-polos-coords', 'Men Polos & Co-Ords', 'Polos, Overshirts & Resort Sets', 'polo', '/assets/products/uspolo_emerald_polo_men.jpg', 19);

-- Seed Master Clothing Brands (23)
INSERT IGNORE INTO brands (slug, name, tagline, description, official_url, site_label)
VALUES
  ('style-points', 'STYLE POINTS', 'House Atelier · Everyday Comfort', 'Signature georgette dresses, slim everyday chinos, modal thermals, and frosted canvas carryalls.', 'https://stylepoints.in/', 'stylepoints.in'),
  ('raymond', 'RAYMOND', 'The Complete Man · Suiting & Blazers', 'Fine-spun Italian stretch wool blazers, tailored formal trousers, Egyptian cotton shirts, and eyewear.', 'https://myraymond.com/', 'myraymond.com'),
  ('manyavar', 'MANYAVAR', 'Celebration & Heritage Ethnic Wear', 'Banarasi brocade sherwanis, handloom linen kurtas, dhotis, and zardozi festive lehengas.', 'https://www.manyavar.com/', 'manyavar.com'),
  ('fabindia', 'FABINDIA', 'Artisanal Handloom & Natural Fibers', 'Handwoven Chanderi silk sarees, pure mulmul Chikankari kurta sets, and hand-block printed dresses.', 'https://www.fabindia.com/', 'fabindia.com'),
  ('allen-solly', 'ALLEN SOLLY', 'Smart-Casual & Workwear Silhouettes', 'Mercerized cotton shirts, studio knit polos, watches, and fluid work-to-weekend dresses.', 'https://www.allensolly.com/', 'allensolly.com'),
  ('levis', 'LEVI''S', 'Original Selvedge Denim Heritage', '13.5oz-14oz Japanese selvedge tapered jeans and classic Type-III trucker denim jackets.', 'https://www.levi.in/', 'levi.in'),
  ('nike-active', 'NIKE ACTIVE', 'Performance Fleece, Hoodies & Running Shoes', 'Moisture-wicking Dri-Fit layers, tech fleece hoodies, and air-cushion sports running shoes.', 'https://www.nike.com/in/', 'nike.com/in'),
  ('zara-studio', 'ZARA STUDIO', 'Editorial Tailoring & Modern Silhouettes', 'Double-breasted belted linen trench coats, bias-cut satin wrap dresses, and minimalist buckle totes.', 'https://www.zara.com/in/', 'zara.com/in'),
  ('hm-essentials', 'H&M ESSENTIALS', 'Contemporary Streetwear & Relaxed Linens', '260gsm boxy tees, relaxed resort linen shirts, and drop-shoulder organic essentials.', 'https://www2.hm.com/en_in/index.html', 'hm.com/in'),
  ('peter-england', 'PETER ENGLAND', 'Classic Executive Shirts & Bandhgalas', 'Textured jacquard Nehru jackets and wrinkle-free Giza cotton micro-check formal shirts.', 'https://www.peterengland.com/', 'peterengland.com'),
  ('biba', 'BIBA', 'Festive Anarkali Suits & Ethnic Co-ords', 'Floor-grazing gota-patti Anarkali suit sets and hand-printed cambric cotton kurta co-ords.', 'https://www.biba.in/', 'biba.in'),
  ('puma-sport', 'PUMA SPORT', 'Motorsport Trackwear & Training Sneakers', 'Wind-resistant ripstop track jackets, varsity street bombers, and Nitro training sports shoes.', 'https://in.puma.com/', 'in.puma.com'),
  ('flipkart-genz-men', 'FLIPKART GEN-Z MEN', 'Gen-Z AW ''26 Urban Drop · Flipkart Store', 'Doomsday oversized street tees, quilted puffer jackets, oxblood leather shackets, and raglan varsity fits.', 'https://www.flipkart.com/ls-aw-gen-z-men-ub-at-store?pageUID=1798267035802', 'flipkart.com/gen-z-men'),
  ('curren-watches', 'CURREN & LOUIS DEVIN', 'Men''s Watches · Flipkart Popularity Pick', 'Chronograph quartz watches, two-tone emerald straps, and dress analog dials by Curren, Louis Devin & SKMEI.', 'https://www.flipkart.com/watches/pr?sid=r18%2Cf13&sort=popularity&p%5B%5D=facets.ideal_for%255B%255D%3DMen&param=4579', 'flipkart.com/watches'),
  ('flipkart-winter-store', 'FLIPKART WINTER STORE', 'Winter Store · Knitwear, Overcoats & Warm Sets', 'Ribbed pullovers, wool-blend winter overcoats, cozy mufflers, and cold-weather essentials curated from Flipkart Winter Store.', 'https://www.flipkart.com/ls-bf-winter-at-store?param=89876567', 'flipkart.com/winter-store'),
  ('wrogn-metronaut', 'WROGN & METRONAUT', 'Jackets, Street Tees & Fleece · Flipkart Winter Wear', 'Acid-wash street tees, solid bomber jackets, and heavyweight fleece sweatshirts from Wrogn & Metronaut.', 'https://www.flipkart.com/clothing-and-accessories/winter-wear/~cs-63f0r16b4e/pr?sid=clo%2Cqvw&collection-tab-name=Jackets%2C+Swearshirts&param=2435', 'flipkart.com/jackets-sweatshirts'),
  ('bata-liberty', 'BATA & LIBERTY', 'Men''s Formal Shoes · Flipkart Footwear Collection', 'Tan PU-sole Oxfords, black leather token Derbies, and metal-buckle slip-on formal loafers from Bata & Liberty Fortune.', 'https://www.flipkart.com/mens-footwear/mens-formal-shoes/pr?sid=osp%2Ccil%2Cssb&param=wj432w', 'flipkart.com/formal-shoes'),
  ('ap-royale', 'AP ROYALE', 'Octagonal Steel & Statement Horology', 'Architectural octagonal bezels and brushed steel chronographs curated under Rs.2,000.', 'https://www.flipkart.com/watches/pr?sid=r18%2Cf13&sort=popularity', 'flipkart.com/watches'),
  ('fastrack', 'FASTRACK', 'Youth Sport Chronographs & Analog Dials', 'Bold Fastrack silicon-strap chronographs, matte dials, and everyday campus watches.', 'https://www.fastrack.in/', 'fastrack.in'),
  ('campus-sparx', 'CAMPUS & SPARX', 'Performance Sports Shoes & Court Sneakers', 'Cushioned foam-sole runners and breathable mesh court trainers built for all-day movement.', 'https://www.campusshoes.com/', 'campusshoes.com'),
  ('skybags', 'SKYBAGS', 'College Backpacks & Laptop Campus Packs', 'Ergonomic 32L college laptop backpacks with water-resistant zippers and organizer pockets.', 'https://skybags.co.in/', 'skybags.co.in'),
  ('american-tourister', 'AMERICAN TOURISTER', 'Cabin Travel Duffels & Weekend Carry-Ons', 'Lightweight 45L cabin duffel bags and travel carry-ons engineered for road trips and flights.', 'https://www.americantourister.in/', 'americantourister.in'),
  ('wildcraft', 'WILDCRAFT', 'Rugged Campus Rucksacks & Trek Travel Gear', 'Weather-resistant multi-pocket rucksacks for college trips, hostel travel, and weekend treks.', 'https://wildcraft.com/', 'wildcraft.com'),
  ('asics', 'ASICS', 'GEL-Cushioned Running & Track Footwear', 'Breathable mesh GEL-cushion running shoes built for long-distance stability and road runs.', 'https://www.asics.com/in/', 'asics.com/in'),
  ('reebok', 'REEBOK', 'Classic Leather Retro & Court Trainers', 'Clean heritage leather and suede classic runners with sculpted EVA cushioning.', 'https://reebok.abfrl.in/', 'reebok.abfrl.in'),
  ('new-balance', 'NEW BALANCE', 'Heritage Suede Runners & Street Sneakers', '574-inspired tonal suede and ripstop mesh sneakers engineered for daily comfort.', 'https://www.newbalance.com/', 'newbalance.com'),
  ('lotto', 'LOTTO', 'Italian Sport Mesh & Turf Footwear', 'Lightweight knitted running shoes and cushioned EVA athletic trainers.', 'https://www.lottosport.in/', 'lottosport.in'),
  ('asian', 'ASIAN', 'High-Top Chunky Sneakers & Value Runners', 'Street-ready textured chunky high-tops and dual-density memory foam sneakers under Rs.699.', 'https://www.asianfootwears.com/', 'asianfootwears.com'),
  ('converse', 'CONVERSE', 'Original Canvas Chuck Low & High-Tops', 'Timeless heavy canvas sneakers with Ortholite insole and vulcanized rubber toe cap.', 'https://www.converse.in/', 'converse.in'),
  ('sg', 'SG', 'Pro Cricket Studded & Turf Sports Shoes', 'Lightweight ventilated cricket and turf trainers by Sanspareils Greenlands.', 'https://shop.teamsg.in/', 'teamsg.in'),
  ('nivia', 'NIVIA', 'Badminton, Turf & Indoor Court Footwear', 'High-grip non-marking mesh court shoes engineered for fast lateral agility.', 'https://www.niviasports.com/', 'niviasports.com'),
  ('vector-x', 'VECTOR X', 'Indoor Gum-Sole Court & Futsal Trainers', 'Breathable synthetic court shoes with herringbone non-marking gum outsoles.', 'https://www.vector-x.com/', 'vector-x.com'),
  ('dsc', 'DSC', 'Fearless Cricket & Multi-Sport Runners', 'Lightweight breathable neon-trimmed cricket and athletic field trainers by Delux Sports.', 'https://www.dsc-cricket.com/', 'dsc-cricket.com'),
  ('vero-moda', 'VERO MODA', 'European Women Western Dresses & Tailored Shirts', 'Clean modern silhouettes, pleated wrap midi dresses, and oversized striped cotton shirts for women.', 'https://www.veromoda.in/', 'veromoda.in'),
  ('only-denim', 'ONLY', 'Women''s Vintage Wide-Leg Denim & Casuals', 'High-rise vintage wash wide-leg jeans and casual everyday women''s fashion under Rs.2,000.', 'https://www.only.in/', 'only.in'),
  ('mango-women', 'MANGO', 'Mediterranean Women Tailoring, Blazers & Poplin', 'Structured monochrome studio blazers and organic combed poplin shirts designed for modern women.', 'https://shop.mango.com/in', 'shop.mango.com/in'),
  ('and-design', 'AND', 'Anita Dongre Contemporary Women Eveningwear', 'Sleek satin bias-cut cocktail dresses and refined city eveningwear silhouettes.', 'https://www.andindia.com/', 'andindia.com'),
  ('w-for-woman', 'W FOR WOMAN', 'Modern Indian Women Traditional Kurtas & Sets', 'Crimson thread-embroidered traditional kurtas and coordinated ethnic bottoms for festive and office wear.', 'https://wforwoman.com/', 'wforwoman.com'),
  ('global-desi', 'GLOBAL DESI', 'Boho-Chic Indian Women Traditional Kurtas', 'Indigo block-printed ethnic kurtis and artisanal mirror-accented dupattas.', 'https://www.globaldesi.in/', 'globaldesi.in'),
  ('soch-ethnic', 'SOCH', 'Signature Women Traditional Suits & Organza Sarees', 'Teal embroidered Anarkali suits and sheer floral organza sarees for celebrations.', 'https://www.soch.com/', 'soch.com'),
  ('nalli-silks', 'NALLI', 'Heritage Kanjeevaram & Pure Silk Sarees Since 1928', 'Authentic crimson temple-border Kanjeevaram sarees with heirloom zari weaving from Chennai.', 'https://www.nalli.com/', 'nalli.com'),
  ('casio', 'CASIO', 'Shock-Resistant Youth & Digital Sports Watches', 'Iconic multi-function LED sports chronographs, world-time LCD dials, and 50m resin sports watches.', 'https://www.casio.com/in/', 'casio.com/in'),
  ('timex', 'TIMEX', 'Ironman Marathon & Expedition Sports Watches', '30-lap memory digital timers, Indiglo backlit sports dials, and outdoor athletic wristwear.', 'https://www.timexindia.com/', 'timexindia.com'),
  ('sonata', 'SONATA', 'SF Super Fibre Rugged Digital Sports Watches', '100m water-resistant matte polyurethane sports watches engineered by Titan for active training.', 'https://www.sonatawatches.in/', 'sonatawatches.in'),
  ('us-polo-assn', 'US POLO ASSN.', 'Classic Pique Polos & Emerald Resort Co-Ords', 'Breathable combed cotton men''s resort co-ords, knit collars, and iconic sporty casuals.', 'https://uspoloassn.in/', 'uspoloassn.in'),
  ('jack-jones', 'JACK & JONES', 'Men''s Washed Denim Shirts & Urban Outerwear', 'Indigo chambray twin-pocket denim shirts and European slim street casuals.', 'https://www.jackjones.in/', 'jackjones.in'),
  ('mufti', 'MUFTI', 'Utility Stretch Cargos & Contemporary Men Wear', 'Multi-pocket tapered slate cargos, stretch chinos, and relaxed street casuals crafted in India.', 'https://www.muftijeans.in/', 'muftijeans.in'),
  ('highlander', 'HIGHLANDER', 'Corduroy Overshirts, Cuban Polos & Gen-Z Layers', 'Trend-led corduroy utility shackets and textured oatmeal Cuban collar resort shirts under Rs.999.', 'https://www.highlanderclothing.com/', 'highlanderclothing.com'),
  ('van-heusen', 'VAN HEUSEN', 'Flex-Stretch Tailored Blazers & Smart Workwear', 'Modern two-button power-stretch navy blazers and sharp boardroom-to-eveningwear tailoring.', 'https://www.vanheusenindia.com/', 'vanheusenindia.com');

-- Seed Master Products Catalog (28 Unique Branded Clothes & Styles)
INSERT IGNORE INTO products
  (slug, name, brand_line, category, tagline, description, price_cents, mrp_cents, badge, section_tag, color_name, color_hex, accent_hex, garment_type, image_url, rating_tenths, reviews_count, sizes_json, stock, featured)
VALUES
  ('sp-floral-georgette-maxi', 'White Floral Georgette Maternity Maxi Dress', 'STYLE POINTS', 'Women Western', 'Flowy layered georgette silhouette', 'Breathable ivory georgette maxi dress tailored with subtle empire gathers for all-day comfort and effortless elegance.', 181900, 259900, '30% Off', 'recent', 'Ivory Bloom', '#f3ede7', '#bd8863', 'dress', '/assets/products/white_floral_maxi.jpg', 46, 1240, '["S","M","L","XL"]', 18, 1),
  ('sp-navy-aline-midi', 'Navy Blue A-Line Maternity Midi Dress', 'ALLEN SOLLY', 'Women Western', 'Soft viscose-crepe drape', 'Flattering A-line midi with concealed side nursing zip, scalloped sleeve detail, and wrinkle-resistant travel fabric.', 72400, 249900, 'Hot', 'recent', 'Midnight Navy', '#1e3a5f', '#d4a373', 'dress', '/assets/products/navy_aline_midi.jpg', 44, 980, '["XS","S","M","L","XL"]', 22, 1),
  ('sp-pink-floral-midi', 'Rose Floral Pleated Midi Dress', 'STYLE POINTS', 'Women Western', 'Hand-drawn botanical print', 'Lightweight crepe midi dress featuring cinched waist tie, puff cuffs, and soft modal lining.', 99900, 289900, 'New', 'recent', 'Blush Rose', '#b56576', '#f4a261', 'dress', '/assets/products/rose_floral_midi.jpg', 45, 612, '["S","M","L","XL"]', 16, 0),
  ('zara-sage-linen-trench', 'Sage Double-Breasted Belted Linen Trench Coat', 'ZARA STUDIO', 'Women Western', 'Tailored European linen-cotton', 'Longline sage-olive belted trench silhouette with storm lapel, horn buttons, and fluid tailored drape.', 189900, 299900, 'Runway', 'featured', 'Olive Sage', '#556b5d', '#473020', 'coat', '/assets/products/zara_sage_linen_trench.jpg', 48, 840, '["XS","S","M","L"]', 14, 1),
  ('fabindia-chanderi-saree', 'Chanderi Woven Zari Silk Saree', 'FABINDIA', 'Women Ethnic', 'Handloom Chanderi silk-cotton', 'Lustrous taupe-gold Chanderi saree with delicate zari pallu border and matching unstitched blouse piece.', 179900, 279900, 'Signature', 'featured', 'Warm Camel', '#bd8863', '#473020', 'saree', '/assets/products/chanderi_silk_saree.jpg', 48, 1840, '["FREE SIZE"]', 12, 1),
  ('sp-anarkali-kurta-set', 'Embroidered Chikankari Kurta & Palazzo Set', 'FABINDIA', 'Women Ethnic', 'Pure mulmul cotton weave', 'Intricate tonal Chikankari embroidery along the yoke paired with wide-leg flared palazzo trousers.', 139900, 229900, 'Bestseller', 'trending', 'Almond Cream', '#e8dfd5', '#8c5a3c', 'kurta', '/assets/products/chikankari_kurta_set.jpg', 47, 2190, '["XS","S","M","L","XL"]', 24, 1),
  ('manyavar-festive-lehenga', 'Velvet Zardozi Festive Lehenga Choli', 'MANYAVAR', 'Women Ethnic', 'Artisanal festive embroidery', 'Rich espresso-plum lehenga skirt with mirror-accented choli and sheer organza dupatta.', 194900, 349900, 'Festive', 'featured', 'Plum Espresso', '#4a2c3a', '#d4a373', 'saree', '/assets/products/velvet_festive_lehenga.jpg', 49, 530, '["S","M","L","XL"]', 8, 1),
  ('biba-mustard-banarasi-suit', 'Mustard Banarasi Silk Organza Kurta Suit', 'BIBA', 'Women Ethnic', 'Woven zari organza dupatta set', 'Radiant mustard Banarasi silk-organza straight kurta suit paired with tailored trousers and zari dupatta.', 174900, 289900, 'New Style', 'recent', 'Marigold Mustard', '#d49b27', '#473020', 'kurta', '/assets/products/biba_mustard_banarasi_suit.jpg', 48, 1140, '["XS","S","M","L","XL"]', 18, 1),
  ('manyavar-ivory-sherwani', 'Royal Jacquard Silk Kurta & Sherwani', 'MANYAVAR', 'Men Traditional', 'Woven Banarasi brocade collar', 'Tailored straight-cut festive kurta set with antique brass buttons and crisp churidar trousers.', 184900, 299900, 'Wedding Edit', 'featured', 'Sandstone Gold', '#c7b2a1', '#473020', 'kurta', '/assets/products/royal_silk_sherwani.jpg', 48, 745, '["S","M","L","XL","XXL"]', 15, 1),
  ('pe-nehru-jacket', 'Charcoal Jacquard Bandhgala Nehru Jacket', 'PETER ENGLAND', 'Men Traditional', 'Woven silk-blend jacquard', 'Sleeveless tailored charcoal Bandhgala vest with antique metallic buttons and structured welt pocket.', 164900, 249900, 'Festive', 'featured', 'Charcoal Slate', '#36393f', '#bd8863', 'vest', '/assets/products/charcoal_nehru_jacket.jpg', 47, 920, '["38","40","42","44"]', 18, 1),
  ('raymond-beige-blazer', 'Men Self-Design Single-Breasted Formal Blazer', 'RAYMOND', 'Men Formal & Casual', 'Italian stretch wool blend', 'Structured two-button slim blazer with notch lapel, double back vents, and brushed horn buttons.', 189900, 299900, 'Runway', 'featured', 'Sandstone Beige', '#c7b2a1', '#473020', 'blazer', '/assets/products/beige_formal_blazer.jpg', 47, 490, '["38","40","42","44"]', 10, 1),
  ('raymond-black-formal-shirt', 'Men Black Comfy Slim Fit Formal Shirt', 'RAYMOND', 'Men Formal & Casual', '100% Egyptian two-ply cotton', 'Subtle micro-check weave with crisp spread collar, mitered cuffs, and zero-iron finish.', 134900, 199900, 'Featured', 'trending', 'Obsidian Black', '#252525', '#bd8863', 'shirt', '/assets/products/black_formal_shirt.jpg', 46, 1110, '["S","M","L","XL"]', 25, 1),
  ('allen-solly-maroon-shirt', 'Men Maroon Solid Slim Pure Cotton Shirt', 'ALLEN SOLLY', 'Men Formal & Casual', 'Mercerized long-staple cotton', 'Rich burgundy formal-to-evening shirt with tonal embroidered crest and curved hem.', 99900, 179900, '44% Off', 'featured', 'Deep Maroon', '#5c242b', '#e6ccb2', 'shirt', '/assets/products/maroon_shirt_chinos.jpg', 43, 890, '["S","M","L","XL"]', 28, 0),
  ('hm-sand-linen-shirt', 'Sand Relaxed-Fit European Linen Resort Shirt', 'H&M ESSENTIALS', 'Men Formal & Casual', 'Breathable washed European flax', 'Easy camp-collar summer shirt crafted in sand-beige flax linen for travel and relaxed layering.', 139900, 219900, 'New Drop', 'recent', 'Warm Sand', '#c7b2a1', '#473020', 'shirt', '/assets/products/hm_sand_linen_shirt.jpg', 45, 930, '["S","M","L","XL"]', 26, 0),
  ('fk-genz-oxblood-leather-shirt', 'Oxblood Cropped Leather Zip Shacket', 'FLIPKART GEN-Z MEN', 'Men Formal & Casual', 'AW ''26 Gen-Z structured zip overshirt', 'Deep burgundy-oxblood boxy cropped leatherette zip shacket styled for layered Gen-Z autumn-winter street fits.', 149900, 299900, '50% Off', 'trending', 'Oxblood Wine', '#5c242b', '#bd8863', 'jacket', '/assets/products/oxblood_leather_shacket.jpg', 47, 1420, '["S","M","L","XL"]', 22, 1),
  ('levis-512-selvedge-jeans', 'Selvedge Tapered Stretch Denim Jeans', 'LEVI''S', 'Denim & Bottoms', '13.5oz Japanese comfort denim', 'Classic mid-rise tapered denim with vintage indigo rinse and reinforced copper rivets.', 159900, 249900, 'Iconic', 'trending', 'Indigo Rinse', '#1e3a5f', '#bd8863', 'denim', '/assets/products/selvedge_denim_outfit.jpg', 47, 2310, '["30","32","34","36"]', 27, 1),
  ('sp-khaki-cargo-joggers', 'Olive Sand Tapered Utility Cargo Trousers', 'STYLE POINTS', 'Denim & Bottoms', 'Stretch organic cotton twill', 'Multi-pocket tapered olive cargo trousers engineered for comfort, structure, and clean urban silhouette.', 119900, 199900, 'Trending', 'trending', 'Olive Khaki', '#5b6149', '#473020', 'trouser', '/assets/products/olive_utility_cargos.jpg', 46, 1540, '["30","32","34","36","38"]', 30, 1),
  ('nike-tech-fleece-hoodie', 'Tech Fleece Pullover Studio Hoodie', 'NIKE ACTIVE', 'Active & Inners', '420gsm double-knit thermal fleece', 'Structured scuba hood, bonded sleeve zip pocket, and ultra-soft brushed interior.', 169900, 259900, 'New Drop', 'featured', 'Mocha Slate', '#5c4b43', '#e6ccb2', 'hoodie', '/assets/products/tech_fleece_activewear.jpg', 48, 1430, '["S","M","L","XL"]', 19, 1),
  ('fk-genz-raglan-varsity-tee', 'Contrast Raglan Sleeve Varsity Oversized Tee', 'FLIPKART GEN-Z MEN', 'T-Shirts & Streetwear', 'Heavyweight combed cotton streetwear tee', 'Retro athletic raglan sleeve oversized t-shirt in cream and espresso brown built for everyday layering.', 49900, 129900, 'Price Steal', 'recent', 'Cream Espresso', '#473020', '#e6ccb2', 'tee', '/assets/products/raglan_varsity_tee.jpg', 45, 2340, '["XS","S","M","L","XL"]', 48, 0),
  ('puma-olive-track-jacket', 'Forest Olive Motorsport Ripstop Track Jacket', 'PUMA SPORT', 'Active & Inners', 'Lightweight wind-resistant ripstop', 'Athletic olive & cream zip track jacket with contrast shoulder panels and zippered pockets.', 164900, 269900, 'Sport', 'trending', 'Forest Olive', '#384b3a', '#e6ccb2', 'bomber', '/assets/products/olive_track_jacket.jpg', 47, 1210, '["S","M","L","XL"]', 22, 1),
  ('sp-frosted-glass-tote', 'Atelier Frosted Canvas & Leather Tote', 'STYLE POINTS', 'Accessories', 'Coated translucent canvas & calfskin', 'Spacious everyday carryall featuring 16-inch laptop sleeve, magnetic clasp, and brass hardware.', 169900, 239900, 'Signature', 'recent', 'Espresso Glass', '#473020', '#c7b2a1', 'tote', '/assets/products/accessories_collection.jpg', 46, 540, '["ONE SIZE"]', 17, 1),
  ('curren-emerald-chrono-watch', 'Curren Emerald Dial Chronograph Men Watch', 'CURREN & LOUIS DEVIN', 'Watches', 'Two-tone brushed gold & steel bracelet', 'Multi-subdial quartz chronograph watch with emerald-charcoal dial and water-resistant steel strap.', 149900, 349900, '57% Off', 'featured', 'Emerald Gold', '#1f4d3b', '#bd8863', 'watch', '/assets/products/mens_watches.jpg', 46, 3840, '["ONE SIZE"]', 28, 1),
  ('louis-devin-analog-watch', 'Louis Devin Rose-Espresso Analog Dress Watch', 'CURREN & LOUIS DEVIN', 'Watches', 'Slim minimalist formal analog dial', 'Rose-gold case men''s watch with clean ivory dial and stitched espresso leather strap.', 79900, 259900, '69% Off', 'trending', 'Espresso Rose', '#473020', '#d4a373', 'watch', '/assets/products/rosegold_espresso_watch.jpg', 46, 2910, '["ONE SIZE"]', 35, 0),
  ('skmei-daniel-men-watch', 'SKMEI Dual-Time Matte Gunmetal Watch', 'CURREN & LOUIS DEVIN', 'Watches', 'Popular budget sporty analog watch', 'Brushed gunmetal steel chronograph quartz timepiece with luminous hands under Rs.550.', 54900, 199900, '73% Off', 'recent', 'Gunmetal Steel', '#2f3237', '#bd8863', 'watch', '/assets/products/gunmetal_quartz_watch.jpg', 45, 5120, '["ONE SIZE"]', 42, 0),
  ('fk-winter-camel-knit', 'Camel Ribbed Merino-Blend Winter Pullover', 'FLIPKART WINTER STORE', 'Winter Store', 'Cozy fisherman ribbed crew sweater', 'Soft oatmeal-camel winter knit pullover engineered for warm cold-weather layering without bulk.', 119900, 249900, '52% Off', 'featured', 'Oatmeal Camel', '#c7b2a1', '#473020', 'sweater', '/assets/products/winter_store_knitwear.jpg', 47, 1780, '["S","M","L","XL"]', 24, 1),
  ('wrogn-espresso-bomber', 'Wrogn Espresso Solid Casual Winter Jacket', 'WROGN & METRONAUT', 'Jackets & Sweatshirts', 'Zip-front wind-resistant winter bomber', 'Tailored espresso-brown full-zip casual winter jacket with rib-knit collar, cuffs, and side pockets.', 179900, 399900, '55% Off', 'featured', 'Espresso Brown', '#473020', '#bd8863', 'jacket', '/assets/products/winter_jackets_sweatshirts.jpg', 46, 2650, '["S","M","L","XL"]', 20, 1),
  ('metronaut-fleece-sweatshirt', 'Metronaut Stone Heavyweight Crew Sweatshirt', 'WROGN & METRONAUT', 'Jackets & Sweatshirts', '360gsm brushed winter fleece pullover', 'Warm stone-beige fleece crewneck sweatshirt designed for crisp daily wear and layered street outfits.', 47800, 149900, '68% Off', 'trending', 'Stone Beige', '#d4c3b3', '#473020', 'hoodie', '/assets/products/stone_crew_sweatshirt.jpg', 45, 3420, '["XS","S","M","L","XL"]', 45, 1),
  ('liberty-fortune-tan-oxford', 'Liberty Fortune Tan PU-Sole Formal Oxford Shoes', 'BATA & LIBERTY', 'Formal Shoes', 'Lightweight tan brogue-cap lace-ups', 'Burnished cognac-tan leatherette formal Oxford dress shoes with cushioned insole and lightweight PU sole.', 110900, 219900, '49% Off', 'featured', 'Burnished Tan', '#9c5a2d', '#473020', 'shoe', '/assets/products/mens_formal_shoes.jpg', 46, 3180, '["7","8","9","10","11"]', 25, 1),
  ('nike-revolution-running-shoes', 'Nike Revolution Air-Cushion Sports Shoes', 'NIKE ACTIVE', 'Sports Shoes', 'Breathable knit air-cushion running sneakers', 'Plush foam midsole running sports shoes with espresso-sand mesh upper and responsive heel cushion.', 179900, 299900, 'Bestseller', 'featured', 'Espresso Sand', '#272422', '#bd8863', 'shoe', '/assets/products/nike_revolution_sports_shoes.jpg', 48, 3920, '["7","8","9","10","11"]', 26, 1),
  ('puma-nitro-sprint-sneakers', 'Puma Nitro Knit Training Sports Shoes', 'PUMA SPORT', 'Sports Shoes', 'Lightweight agility gym & track trainers', 'Engineered olive-knit upper paired with high-traction amber gum sole for running and gym sessions.', 169900, 279900, 'Sport', 'trending', 'Olive Mocha', '#384b3a', '#bd8863', 'shoe', '/assets/products/puma_nitro_sports_shoes.jpg', 47, 2450, '["7","8","9","10","11"]', 24, 1),
  ('campus-orbit-court-shoes', 'Campus Orbit Cloud Running Sneakers', 'CAMPUS & SPARX', 'Sports Shoes', 'Cloud-foam memory insole sports sneakers', 'Everyday lightweight court and running sneakers with shock-absorbing heel pad under Rs.1,200.', 119900, 229900, '48% Off', 'recent', 'Sand Caramel', '#ebe1d6', '#9c5a2d', 'shoe', '/assets/products/campus_orbit_sports_shoes.jpg', 46, 4210, '["6","7","8","9","10","11"]', 35, 0),
  ('ap-royal-oak-chrono-watch', 'AP Royale Octagon Brushed Steel Watch', 'AP ROYALE', 'Watches', 'Iconic 8-screw brushed steel octagon bezel', 'Luxury-inspired AP Royale brushed stainless steel chronograph watch with emerald tapisserie dial.', 194900, 499900, '61% Off', 'featured', 'Emerald Steel', '#1e3229', '#d4a373', 'watch', '/assets/products/ap_royal_oak_watch.jpg', 48, 3680, '["ONE SIZE"]', 20, 1),
  ('fastrack-styler-chrono-watch', 'Fastrack Styler Slate Silicone Chrono Watch', 'FASTRACK', 'Watches', 'Youth sport water-resistant quartz dial', 'Fastrack signature matte gunmetal chronograph dial paired with soft comfort silicone strap.', 139900, 249900, '44% Off', 'trending', 'Slate Red', '#252525', '#c43b31', 'watch', '/assets/products/fastrack_styler_watch.jpg', 47, 4890, '["ONE SIZE"]', 32, 1),
  ('allen-solly-chrono-dress-watch', 'Allen Solly Heritage Roman Steel Dress Watch', 'ALLEN SOLLY', 'Watches', 'Rose-gold bezel & stitched espresso strap', 'Refined Allen Solly work-to-evening dress watch featuring mineral glass and crocodile-grain leather band.', 124900, 279900, '55% Off', 'recent', 'Espresso Gold', '#5c3621', '#bd8863', 'watch', '/assets/products/allen_solly_dress_watch.jpg', 46, 2140, '["ONE SIZE"]', 28, 0),
  ('skybags-campus-laptop-backpack', 'Skybags Brat 32L College Laptop Backpack', 'SKYBAGS', 'College & Travel Bags', 'Padded 16-inch laptop sleeve & 3 compartments', 'Durable water-resistant navy & camel college backpack with ergonomic shoulder straps and front organizer.', 109900, 229900, '52% Off', 'featured', 'Navy Camel', '#263c5a', '#bd8863', 'tote', '/assets/products/skybags_college_backpack.jpg', 47, 5420, '["32L FREE"]', 38, 1),
  ('american-tourister-duffel-bag', 'American Tourister Crest Cabin Travel Duffel Bag', 'AMERICAN TOURISTER', 'College & Travel Bags', '45L weekend cabin & gym travel duffel', 'Structured espresso-and-camel travel duffel with detachable padded strap and quick-access passport pocket.', 169900, 349900, '51% Off', 'trending', 'Espresso Tan', '#473020', '#bd8863', 'tote', '/assets/products/american_tourister_travel_duffel.jpg', 48, 3190, '["45L CABIN"]', 22, 1),
  ('wildcraft-rucksack-travel-pack', 'Wildcraft Wiki 45L Travel & Campus Rucksack', 'WILDCRAFT', 'College & Travel Bags', 'All-weather trek & college travel pack', 'Spacious olive green top-hood travel rucksack with twin compression buckles and ventilated back panel.', 149900, 289900, '48% Off', 'recent', 'Forest Olive', '#3a5a40', '#c7b2a1', 'tote', '/assets/products/wildcraft_travel_rucksack.jpg', 46, 2870, '["45L PACK"]', 24, 0),
  ('doomsday-oversized-drop-tee', 'Doomsday 26 Oversized Street Drop T-Shirt', 'FLIPKART GEN-Z MEN', 'T-Shirts & Streetwear', '280gsm Doomsday glitch print boxy tee', 'Heavyweight drop-shoulder charcoal black street t-shirt from the Doomsday & Street Drop collection.', 64900, 149900, 'Street Drop', 'trending', 'Charcoal Glitch', '#231f1d', '#bd8863', 'tee', '/assets/products/doomsday_oversized_drop_tee.jpg', 48, 3650, '["XS","S","M","L","XL"]', 40, 1),
  ('wrogn-acidwash-street-tee', 'Wrogn Acid-Wash Espresso Street T-Shirt', 'WROGN & METRONAUT', 'T-Shirts & Streetwear', 'Vintage enzyme-washed oversized street tee', 'Relaxed boxy fit Wrogn street drop t-shirt in washed espresso cotton with crisp high-density back print.', 59900, 139900, '57% Off', 'recent', 'Washed Espresso', '#5c4438', '#f7f4ef', 'tee', '/assets/products/wrogn_acidwash_street_tee.jpg', 46, 2280, '["S","M","L","XL"]', 36, 0),
  ('hm-heavyweight-rib-tee', 'H&M Essentials 260gsm Boxy Mocha T-Shirt', 'H&M ESSENTIALS', 'T-Shirts & Streetwear', 'Dense organic cotton wide-neck street tee', 'Clean minimalist sand-mocha boxy t-shirt crafted from 260gsm combed cotton for effortless street layering.', 69900, 129900, 'New Drop', 'recent', 'Sand Mocha', '#d6c3b1', '#473020', 'tee', '/assets/products/hm_heavyweight_box_tee.jpg', 45, 1920, '["XS","S","M","L","XL"]', 44, 0),
  ('doomsday-quilted-puffer-jacket', 'Doomsday Matte Espresso Quilted Puffer Jacket', 'FLIPKART GEN-Z MEN', 'Jackets & Sweatshirts', 'High-neck baffled winter street puffer jacket', 'Insulated matte espresso-black Doomsday street puffer jacket built for bold winter layering under Rs.1,800.', 179900, 399900, '55% Off', 'featured', 'Matte Espresso', '#2b2421', '#bd8863', 'jacket', '/assets/products/doomsday_quilted_puffer.jpg', 48, 2940, '["S","M","L","XL"]', 20, 1),
  ('puma-varsity-street-bomber', 'Puma Varsity Olive & Cream Street Jacket', 'PUMA SPORT', 'Jackets & Sweatshirts', 'Contrast sleeve snap-front varsity bomber', 'Retro college varsity bomber jacket with cream sleeves, olive Melton wool body, and ribbed striped cuffs.', 164900, 349900, 'Street Edit', 'trending', 'Olive Cream', '#3a4b3d', '#bd8863', 'bomber', '/assets/products/puma_varsity_street_bomber.jpg', 47, 2410, '["S","M","L","XL"]', 25, 1),
  ('asics-gel-blue-runner', 'ASICS GEL-Venture Blue & Volt Running Shoes', 'ASICS', 'Sports Shoes', 'GEL-cushion engineered mesh runners', 'Lightweight royal-blue breathable mesh running shoes with rearfoot GEL shock attenuation and lugged rubber grip.', 179900, 399900, 'Min. 55% Off', 'featured', 'Electric Blue Volt', '#1d4ed8', '#a3e635', 'shoe', '/assets/products/asics_blue_running_shoes.jpg', 48, 3420, '["7","8","9","10","11"]', 24, 1),
  ('reebok-classic-leather-white', 'Reebok Classic Glide White & Navy Retro Sneakers', 'REEBOK', 'Sports Shoes', 'Heritage sculpted leather low-top runners', 'Clean chalk-white coated leather upper with classic red-navy vector trim and dual-density EVA midsole.', 159900, 399900, 'Min. 60% Off', 'featured', 'Chalk Navy Red', '#f3f4f6', '#b91c1c', 'shoe', '/assets/products/reebok_classic_white_shoes.jpg', 47, 2890, '["7","8","9","10","11"]', 22, 1),
  ('new-balance-574-charcoal', 'New Balance 574 Charcoal Suede Core Sneakers', 'NEW BALANCE', 'Sports Shoes', 'Iconic suede-and-mesh ENCAP midsole sneakers', 'Timeless charcoal suede and slate mesh everyday heritage trainers finished on cushioned ENCAP foam.', 194900, 349900, 'Min. 40% Off', 'featured', 'Charcoal Slate', '#262626', '#d4d4d8', 'shoe', '/assets/products/new_balance_black_574_shoes.jpg', 48, 4120, '["7","8","9","10","11"]', 18, 1),
  ('lotto-vertigo-black-runner', 'Lotto Vertigo Black Knit Volt Running Shoes', 'LOTTO', 'Sports Shoes', 'Italian breathable knit athletic trainers', 'Featherlight jet-black seamless knit upper accented with neon volt heel piping for daily road runs.', 119900, 249900, 'Min. 50% Off', 'trending', 'Jet Black Volt', '#18181b', '#a3e635', 'shoe', '/assets/products/lotto_black_neon_shoes.jpg', 46, 3180, '["7","8","9","10","11"]', 30, 0),
  ('asian-everest-chunky-shoes', 'Asian Everest Olive & Cream High-Top Sneakers', 'ASIAN', 'Sports Shoes', 'Chunky high-top street sneaker under Rs.699', 'Streetwear high-top chunky sole sneakers in sage olive and warm cream with memory-foam cushioned footbed.', 64900, 149900, 'Under Rs.699', 'trending', 'Olive Cream', '#4d5d4e', '#e6ccb2', 'shoe', '/assets/products/asian_olive_chunky_shoes.jpg', 45, 6410, '["6","7","8","9","10","11"]', 48, 1),
  ('converse-chuck-navy-low', 'Converse Chuck Taylor All Star Navy Canvas Shoes', 'CONVERSE', 'Sports Shoes', 'Classic canvas upper & rubber toe-cap', 'Original indigo-navy heavy canvas low-top sneakers crafted with metal eyelets and vulcanized rubber sole.', 169900, 339900, 'Up to 50% Off', 'recent', 'Indigo Canvas', '#1e3a5f', '#f7f4ef', 'shoe', '/assets/products/converse_navy_canvas_shoes.jpg', 48, 5190, '["6","7","8","9","10","11"]', 26, 1),
  ('sg-scorch-cricket-shoes', 'SG Scorch White & Sky Cricket Sports Shoes', 'SG', 'Sports Shoes', 'Ventilated synthetic upper & turf traction studs', 'Pro-grade white and sky-blue SG cricket field & running shoes featuring reinforced toe guard and cushioned EVA.', 149900, 249900, 'Up to 40% Off', 'recent', 'White Sky Blue', '#f8fafc', '#0284c7', 'shoe', '/assets/products/sg_white_blue_cricket_shoes.jpg', 47, 2340, '["7","8","9","10","11"]', 28, 0),
  ('nivia-flash-court-shoes', 'Nivia Flash 2.0 Royal Blue & Black Court Shoes', 'NIVIA', 'Sports Shoes', 'Lightweight honeycomb mesh court trainers', 'Agile royal-blue and black breathable mesh badminton & indoor court sports shoes with non-marking rubber sole.', 109900, 189900, 'Min. 40% Off', 'trending', 'Royal Blue Black', '#1d4ed8', '#18181b', 'shoe', '/assets/products/nivia_black_blue_court_shoes.jpg', 46, 3780, '["7","8","9","10","11"]', 32, 0),
  ('vectorx-court-gum-shoes', 'Vector X Blaze White & Crimson Gum-Sole Shoes', 'VECTOR X', 'Sports Shoes', 'Herringbone gum-sole indoor & futsal trainers', 'Durable white & crimson upper built with high-grip amber gum outsole for indoor badminton and court play.', 129900, 199900, 'Min. 35% Off', 'recent', 'White Crimson Gum', '#f8fafc', '#b91c1c', 'shoe', '/assets/products/vectorx_white_red_court_shoes.jpg', 46, 2150, '["7","8","9","10","11"]', 30, 0),
  ('dsc-beanz-lime-shoes', 'DSC Fearless Jaffa White & Volt Cricket Shoes', 'DSC', 'Sports Shoes', 'High-flex lightweight multi-sport field trainers', 'Vibrant crisp white & neon-lime DSC athletic shoes engineered with high-flex EVA cushioning for turf & track.', 149900, 249900, 'Up to 40% Off', 'recent', 'Crisp White Lime', '#f8fafc', '#84cc16', 'shoe', '/assets/products/dsc_white_lime_cricket_shoes.jpg', 47, 1980, '["7","8","9","10","11"]', 25, 0),
  ('veromoda-emerald-wrap-dress', 'Vero Moda Emerald Ruffle Shoulder Midi Dress', 'VERO MODA', 'Women Western', 'Fluid emerald green V-neck western midi dress', 'Flattering draped V-neck sleeveless midi dress with flutter ruffle shoulder trim in breathable emerald crepe.', 174900, 349900, '50% Off', 'featured', 'Emerald Green', '#047857', '#d4a373', 'dress', '/assets/products/veromoda_emerald_dress.jpg', 47, 1840, '["XS","S","M","L","XL"]', 24, 1),
  ('and-noir-satin-dress', 'AND Obsidian Slit Satin Evening Gown Dress', 'AND', 'Women Western', 'Lustrous noir bias-drape evening gown dress', 'Sleek midnight-black satin western evening dress with sweetheart neckline, ruched waist, and graceful side slit.', 189900, 379900, '50% Off', 'trending', 'Obsidian Satin', '#18181b', '#bd8863', 'dress', '/assets/products/and_satin_evening_dress.jpg', 48, 1490, '["XS","S","M","L","XL"]', 18, 1),
  ('mango-black-studio-blazer', 'Mango Tailored Black Peak-Lapel Women Blazer', 'MANGO', 'Women Western', 'Structured Mediterranean monochrome western blazer', 'Sharp double-welt pocket tailored black western blazer crafted in fluid viscose-twill for power dressing.', 194900, 399000, 'Runway Pick', 'featured', 'Jet Black', '#202022', '#c7b2a1', 'blazer', '/assets/products/mango_tweed_jacket_women.jpg', 48, 1120, '["XS","S","M","L"]', 16, 1),
  ('w-woman-crimson-festive-kurta', 'W For Woman Crimson Mirror-Embroidered Traditional Kurta', 'W FOR WOMAN', 'Women Ethnic', 'Silver resham & mirror-yoke festive kurta set', 'Rich deep-crimson georgette straight kurta detailed with intricate silver thread paisley embroidery and matching bottom.', 164900, 329900, '50% Off', 'featured', 'Crimson Maroon', '#7f1d1d', '#d4a373', 'kurta', '/assets/products/w_crimson_kurta_set.jpg', 48, 2860, '["XS","S","M","L","XL"]', 26, 1),
  ('global-desi-indigo-kurta', 'Global Desi Indigo Foil-Print Traditional Kurta & Dupatta', 'GLOBAL DESI', 'Women Ethnic', 'Artisanal indigo ethnic kurta with printed stole', 'Everyday-to-festive deep indigo motif printed cotton kurta paired with embroidered neckline and contrast block-print dupatta.', 149900, 299900, '50% Off', 'trending', 'Deep Indigo Cream', '#1e3a5f', '#e6ccb2', 'kurta', '/assets/products/globaldesi_indigo_kurta.jpg', 47, 2140, '["XS","S","M","L","XL"]', 28, 0),
  ('soch-teal-anarkali-suit', 'Soch Peacock Teal Botanical Traditional Anarkali Suit', 'SOCH', 'Women Ethnic', 'Three-piece floral border kurta, pant & dupatta', 'Vibrant peacock-teal floral traditional suit crafted in soft cotton-viscose with coordinated ankle pants and flowing dupatta.', 179900, 359800, '50% Off', 'recent', 'Peacock Teal', '#0f766e', '#e6ccb2', 'kurta', '/assets/products/soch_teal_anarkali_suit.jpg', 48, 1950, '["S","M","L","XL","XXL"]', 20, 1),
  ('nalli-crimson-kanjeevaram-saree', 'Nalli Crimson Gold-Zari Kanjeevaram Silk-Blend Saree', 'NALLI', 'Women Sarees', 'Heirloom temple-border zari butta silk saree', 'Lustrous crimson-vermilion Nalli Kanjeevaram silk-blend saree woven with traditional gold zari border and rich unstitched blouse.', 194900, 389900, 'Heritage Silk', 'featured', 'Crimson Gold', '#b91c1c', '#eab308', 'saree', '/assets/products/nalli_crimson_silk_saree.jpg', 49, 3420, '["FREE SIZE"]', 15, 1),
  ('soch-rose-organza-saree', 'Soch Lavender-Rose Botanical Print Saree with Blue Border', 'SOCH', 'Women Sarees', 'Featherlight summer-festive floral drape saree', 'Airy soft-sheen lilac-rose saree patterned with delicate ivory fern motifs, sky-blue trim, and matching blouse piece.', 169900, 339800, '50% Off', 'recent', 'Lilac Rose Sky', '#c084fc', '#38bdf8', 'saree', '/assets/products/soch_rose_organza_saree.jpg', 47, 1680, '["FREE SIZE"]', 22, 1),
  ('mango-white-poplin-shirt', 'Mango Crisp Organic Poplin Classic Women Shirt', 'MANGO', 'Women Shirts', 'Tailored bright-white spread-collar poplin shirt', 'Clean minimalist white button-down shirt crafted in 100% combed organic cotton poplin for crisp office and cafe styling.', 134900, 269000, '50% Off', 'trending', 'Optical White', '#f8fafc', '#1e293b', 'shirt', '/assets/products/mango_white_poplin_shirt.jpg', 47, 2290, '["XS","S","M","L","XL"]', 30, 1),
  ('veromoda-sky-stripe-shirt', 'Vero Moda Teal & Crimson Striped Oversized Women Shirt', 'VERO MODA', 'Women Shirts', 'Relaxed boyfriend-fit yarn-dyed stripe shirt', 'Effortless deep-teal striped collared women''s shirt featuring dropped shoulders and curved hem for denim layering.', 119900, 249900, '52% Off', 'recent', 'Teal Crimson Stripe', '#0f4c5c', '#dc2626', 'shirt', '/assets/products/veromoda_stripe_women_shirt.jpg', 46, 1870, '["XS","S","M","L"]', 28, 0),
  ('only-highrise-wide-jeans', 'ONLY High-Rise Vintage Wash Wide-Leg Women Jeans', 'ONLY', 'Women Jeans', 'Relaxed 90s wide-leg street indigo denim', 'Flattering high-waisted wide-leg blue denim jeans with 5-pocket classic hardware and soft comfort-stretch finish.', 159900, 329900, '52% Off', 'trending', 'Vintage Medium Blue', '#2563eb', '#1e293b', 'denim', '/assets/products/only_wideleg_women_jeans.jpg', 48, 3120, '["26","28","30","32","34"]', 32, 1),
  ('levis-724-highrise-jeans', 'Levi''s 724 High-Rise Straight Raw-Hem Women Jeans', 'LEVI''S', 'Women Jeans', 'Authentic comfort-stretch straight leg women denim', 'Versatile Levi''s 724 high-rise straight jeans in stone-washed mid-indigo cotton denim with clean raw-edge ankle cut.', 184900, 369900, '50% Off', 'featured', 'Stonewash Indigo', '#3b82f6', '#94a3b8', 'denim', '/assets/products/levis_highrise_women_jeans.jpg', 48, 4290, '["26","28","30","32","34"]', 26, 1),
  ('uspolo-emerald-pique-polo', 'U.S. Polo Assn. Emerald Resort Collar Men Co-Ord Shirt', 'US POLO ASSN.', 'Men Polos & Co-Ords', 'Breathable emerald cotton-slub resort co-ord shirt', 'Easy relaxed emerald-mint men''s button-down resort polo & co-ord shirt crafted in airy combed cotton weave.', 119900, 229900, '48% Off', 'featured', 'Emerald Mint', '#059669', '#1f2937', 'polo', '/assets/products/uspolo_emerald_polo_men.jpg', 47, 2480, '["S","M","L","XL","XXL"]', 28, 1),
  ('jackjones-indigo-denim-overshirt', 'Jack & Jones Washed Indigo Chambray Men Casual Shirt', 'JACK & JONES', 'Men Formal & Casual', 'Soft enzyme-washed chambray denim men shirt', 'Everyday ice-indigo washed men''s cotton denim casual shirt featuring horn-tone buttons and tailored curved hem.', 149900, 299900, '50% Off', 'trending', 'Ice Indigo Wash', '#60a5fa', '#1e293b', 'shirt', '/assets/products/jackjones_denim_shirt_men.jpg', 48, 2140, '["S","M","L","XL","XXL"]', 24, 1),
  ('highlander-olive-corduroy-shirt', 'Highlander Olive Utility Twin-Pocket Men Overshirt', 'HIGHLANDER', 'Men Polos & Co-Ords', 'Relaxed boxy-fit corduroy street overshirt', 'Army-olive dual flap-pocket street utility men''s overshirt in soft ribbed cotton weave designed for layered fits.', 94900, 219900, '57% Off', 'trending', 'Army Olive', '#3f4f3c', '#d4a373', 'shirt', '/assets/products/highlander_corduroy_shirt_men.jpg', 46, 3610, '["S","M","L","XL"]', 35, 1),
  ('mufti-charcoal-cargo-chinos', 'Mufti Mist Grey Multi-Pocket Street Cargo Trousers', 'MUFTI', 'Denim & Bottoms', 'Comfort-stretch bellows pocket cargo joggers', 'Contemporary slate-grey cargo trousers with articulated knee seams, drawstring waist, and spacious utility pockets.', 159900, 319900, '50% Off', 'recent', 'Mist Slate Grey', '#94a3b8', '#18181b', 'trouser', '/assets/products/mufti_charcoal_cargos_men.jpg', 47, 1930, '["30","32","34","36","38"]', 26, 1),
  ('vanheusen-navy-flex-blazer', 'Van Heusen Midnight Flex-Stretch Slim Men Blazer', 'VAN HEUSEN', 'Men Formal & Casual', 'Wrinkle-resistant tailored stretch formal blazer', 'Sharp midnight-navy slim-fit Van Heusen blazer engineered with 2-way flex comfort wool-viscose and satin pocket welt.', 194900, 449900, '57% Off', 'featured', 'Midnight Navy', '#1e3a8a', '#9c5a2d', 'blazer', '/assets/products/vanheusen_navy_blazer_men.jpg', 49, 1780, '["38","40","42","44"]', 16, 1),
  ('levis-trucker-indigo-jacket', 'Levi''s Washed Blue Classic Type-3 Denim Trucker Jacket', 'LEVI''S', 'Jackets & Sweatshirts', 'Iconic 13.5oz washed indigo denim trucker jacket', 'Timeless point-collar washed blue cotton denim jacket with metal shank buttons and chest flap pockets.', 189900, 399900, '53% Off', 'featured', 'Heritage Sky Denim', '#3b82f6', '#473020', 'jacket', '/assets/products/levis_indigo_trucker_men.jpg', 48, 3240, '["S","M","L","XL"]', 20, 1),
  ('fabindia-midnight-short-kurta', 'Fabindia Handloom Charcoal Navy Slub Cotton Men Kurta', 'FABINDIA', 'Men Traditional', 'Pure handloom slub cotton mandarin kurta', 'Breathable deep charcoal-navy straight-cut traditional men''s kurta with discreet side slits and placket buttons.', 124900, 219900, '43% Off', 'recent', 'Charcoal Indigo', '#1e293b', '#e6ccb2', 'kurta', '/assets/products/fabindia_navy_kurta_men.jpg', 47, 2650, '["S","M","L","XL","XXL"]', 28, 0),
  ('highlander-beige-resort-coord', 'Highlander Oatmeal Waffle-Textured Resort Men Co-Ord Shirt', 'HIGHLANDER', 'Men Polos & Co-Ords', 'Minimalist oatmeal textured resort button shirt', 'Modern oatmeal-cream textured short-sleeve men''s shirt styled for effortless summer layering over tees and chinos.', 84900, 199900, 'Under Rs.899', 'recent', 'Oatmeal Ecru', '#e7e0d6', '#473020', 'polo', '/assets/products/highlander_resort_shirt_men.jpg', 46, 2890, '["S","M","L","XL"]', 34, 0),
  ('casio-youth-digital-sport-watch', 'Casio Youth Illuminator Digital Chronograph Sports Watch', 'CASIO', 'Sports Watches', '50m water-resistant shock-safe resin sports watch', 'Classic stealth matte-black and olive digital chronograph sports watch featuring stopwatch, alarm, LED light & resin strap.', 179500, 249500, '28% Off', 'featured', 'Matte Black Resin', '#18181b', '#22c55e', 'watch', '/assets/products/casio_digital_sport_watch.jpg', 49, 6840, '["ONE SIZE"]', 30, 1),
  ('timex-marathon-digital-watch', 'Timex Expedition Shock-Guard Cobalt Digital Sports Watch', 'TIMEX', 'Sports Watches', '50m swim-safe dual-time adventure sports watch', 'High-contrast cobalt-blue TPU strap digital sports chronograph with multi-lap stopwatch, alarm, and backlight.', 159900, 299500, '47% Off', 'trending', 'Cobalt Sport Blue', '#1d4ed8', '#e2e8f0', 'watch', '/assets/products/timex_marathon_sport_watch.jpg', 47, 3920, '["ONE SIZE"]', 26, 1),
  ('sonata-sf-ocean-digital-watch', 'Sonata SF Matte Black Square Silicone Sports Watch', 'SONATA', 'Sports Watches', '100m water-resistant Super Fibre fitness watch', 'Sleek matte space-grey square dial sports watch engineered by Titan with soft sweatproof silicone sport band.', 89900, 149900, 'Under Rs.999', 'trending', 'Space Black Silicone', '#27272a', '#f97316', 'watch', '/assets/products/sonata_sf_digital_watch.jpg', 46, 5420, '["ONE SIZE"]', 40, 1),
  ('fastrack-reflex-active-sport-watch', 'Fastrack Active Chronograph Matte Silicone Sports Watch', 'FASTRACK', 'Sports Watches', 'Tachymeter bezel & contoured sport silicone band', 'Bold monochrome silver-bezel triple-subdial Fastrack chronograph sports watch fitted with contoured silicone strap.', 149900, 279500, '46% Off', 'recent', 'Silver Matte Silicone', '#3f3f46', '#f8fafc', 'watch', '/assets/products/fastrack_silicone_sport_watch.jpg', 48, 4610, '["ONE SIZE"]', 28, 1);
