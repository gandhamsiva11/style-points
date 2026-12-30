(() => {
  "use strict";

  const BRAND_CATALOG = [
    {
      name: "STYLE POINTS",
      tagline: "House Atelier · Everyday Comfort",
      description: "Signature georgette dresses, slim everyday chinos, modal thermals, and frosted canvas carryalls.",
      url: "https://stylepoints.in/",
      siteLabel: "stylepoints.in",
    },
    {
      name: "RAYMOND",
      tagline: "The Complete Man · Suiting & Blazers",
      description: "Fine-spun Italian stretch wool blazers, tailored formal trousers, Egyptian cotton shirts, and eyewear.",
      url: "https://myraymond.com/",
      siteLabel: "myraymond.com",
    },
    {
      name: "MANYAVAR",
      tagline: "Celebration & Heritage Ethnic Wear",
      description: "Banarasi brocade sherwanis, handloom linen kurtas, dhotis, and zardozi festive lehengas.",
      url: "https://www.manyavar.com/",
      siteLabel: "manyavar.com",
    },
    {
      name: "FABINDIA",
      tagline: "Artisanal Handloom & Natural Fibers",
      description: "Handwoven Chanderi silk sarees, pure mulmul Chikankari kurta sets, and hand-block printed dresses.",
      url: "https://www.fabindia.com/",
      siteLabel: "fabindia.com",
    },
    {
      name: "ALLEN SOLLY",
      tagline: "Smart-Casual & Workwear Silhouettes",
      description: "Mercerized cotton shirts, studio knit polos, and fluid A-line work-to-weekend dresses.",
      url: "https://www.allensolly.com/",
      siteLabel: "allensolly.com",
    },
    {
      name: "LEVI'S",
      tagline: "Original Selvedge Denim Heritage",
      description: "13.5oz–14oz Japanese selvedge tapered jeans and classic Type-III trucker denim jackets.",
      url: "https://www.levi.in/",
      siteLabel: "levi.in",
    },
    {
      name: "NIKE ACTIVE",
      tagline: "Performance Fleece & Athletic Wear",
      description: "Moisture-wicking Dri-Fit tapered track pants, thermal tech fleece hoodies, and 6-panel twill caps.",
      url: "https://www.nike.com/in/",
      siteLabel: "nike.com/in",
    },
    {
      name: "ZARA STUDIO",
      tagline: "Editorial Tailoring & Modern Silhouettes",
      description: "Double-breasted belted linen trench coats, bias-cut satin wrap dresses, and minimalist buckle totes.",
      url: "https://www.zara.com/in/",
      siteLabel: "zara.com/in",
    },
    {
      name: "H&M ESSENTIALS",
      tagline: "Contemporary Streetwear & Relaxed Linens",
      description: "Drop-shoulder organic French terry hoodies, relaxed resort linen shirts, and utility carpenter denim.",
      url: "https://www2.hm.com/en_in/index.html",
      siteLabel: "hm.com/in",
    },
    {
      name: "PETER ENGLAND",
      tagline: "Classic Executive Shirts & Bandhgalas",
      description: "Textured jacquard Nehru jackets and wrinkle-free Giza cotton micro-check formal shirts.",
      url: "https://www.peterengland.com/",
      siteLabel: "peterengland.com",
    },
    {
      name: "BIBA",
      tagline: "Festive Anarkali Suits & Ethnic Co-ords",
      description: "Floor-grazing gota-patti Anarkali suit sets and hand-printed cambric cotton kurta co-ords.",
      url: "https://www.biba.in/",
      siteLabel: "biba.in",
    },
    {
      name: "PUMA SPORT",
      tagline: "Motorsport Trackwear & Running Essentials",
      description: "Wind-resistant ripstop track jackets and breathable DryCell mesh-panel running caps.",
      url: "https://in.puma.com/",
      siteLabel: "in.puma.com",
    },
    {
      name: "FLIPKART GEN-Z MEN",
      tagline: "Gen-Z AW '26 Urban Drop · Flipkart Store",
      description: "Oversized streetwear tees, oxblood leather shackets, washed barrel-fit denim, Korean pleated trousers, and Indie-Core kurtas — all under Rs.2,000.",
      url: "https://www.flipkart.com/ls-aw-gen-z-men-ub-at-store?pageUID=1798267035802",
      siteLabel: "flipkart.com/gen-z-men",
    },
    {
      name: "CURREN & LOUIS DEVIN",
      tagline: "Men's Watches · Flipkart Popularity Pick",
      description: "Chronograph quartz watches, two-tone emerald straps, and dress analog dials by Curren, Louis Devin, SKMEI, Fogg & Daniel Radcliffe.",
      url: "https://www.flipkart.com/watches/pr?sid=r18%2Cf13&sort=popularity&p%5B%5D=facets.ideal_for%255B%255D%3DMen&param=4579",
      siteLabel: "flipkart.com/watches",
    },
    {
      name: "FLIPKART WINTER STORE",
      tagline: "Winter Store · Knitwear, Overcoats & Warm Sets",
      description: "Ribbed pullovers, wool-blend winter overcoats, cozy mufflers, and cold-weather essentials curated from Flipkart Winter Store.",
      url: "https://www.flipkart.com/ls-bf-winter-at-store?param=89876567",
      siteLabel: "flipkart.com/winter-store",
    },
    {
      name: "WROGN & METRONAUT",
      tagline: "Jackets & Sweatshirts · Flipkart Winter Wear",
      description: "Solid casual bomber jackets, colorblock zip layers, and heavyweight fleece sweatshirts from Wrogn, Metronaut, Wildcraft & Force NXT.",
      url: "https://www.flipkart.com/clothing-and-accessories/winter-wear/~cs-63f0r16b4e/pr?sid=clo%2Cqvw&collection-tab-name=Jackets%2C+Swearshirts&param=2435",
      siteLabel: "flipkart.com/jackets-sweatshirts",
    },
    {
      name: "BATA & LIBERTY",
      tagline: "Men's Formal Shoes · Flipkart Footwear Collection",
      description: "Tan PU-sole Oxfords, black leather token Derbies, and metal-buckle slip-on formal loafers from Bata, Liberty Fortune & Rockfield.",
      url: "https://www.flipkart.com/mens-footwear/mens-formal-shoes/pr?sid=osp%2Ccil%2Cssb&param=wj432w",
      siteLabel: "flipkart.com/formal-shoes",
    },
    {
      name: "AP ROYALE",
      tagline: "Octagonal Steel & Statement Horology",
      description: "Architectural 8-screw octagonal bezels and brushed steel chronographs curated under Rs.2,000.",
      url: "https://www.flipkart.com/watches/pr?sid=r18%2Cf13&sort=popularity",
      siteLabel: "flipkart.com/watches",
    },
    {
      name: "FASTRACK",
      tagline: "Youth Sport Chronographs & Analog Dials",
      description: "Bold Fastrack silicon-strap chronographs, matte dials, and everyday campus watches.",
      url: "https://www.fastrack.in/",
      siteLabel: "fastrack.in",
    },
    {
      name: "CAMPUS & SPARX",
      tagline: "Performance Sports Shoes & Court Sneakers",
      description: "Cushioned foam-sole runners and breathable mesh court trainers built for all-day movement.",
      url: "https://www.campusshoes.com/",
      siteLabel: "campusshoes.com",
    },
    {
      name: "SKYBAGS",
      tagline: "College Backpacks & Laptop Campus Packs",
      description: "Ergonomic 32L college laptop backpacks with water-resistant zippers and organizer pockets.",
      url: "https://skybags.co.in/",
      siteLabel: "skybags.co.in",
    },
    {
      name: "AMERICAN TOURISTER",
      tagline: "Cabin Travel Duffels & Weekend Carry-Ons",
      description: "Lightweight 45L cabin duffel bags and travel carry-ons engineered for road trips and flights.",
      url: "https://www.americantourister.in/",
      siteLabel: "americantourister.in",
    },
    {
      name: "WILDCRAFT",
      tagline: "Rugged Campus Rucksacks & Trek Travel Gear",
      description: "Weather-resistant multi-pocket rucksacks for college trips, hostel travel, and weekend treks.",
      url: "https://wildcraft.com/",
      siteLabel: "wildcraft.com",
    },
    {
      name: "ASICS",
      tagline: "GEL-Cushioned Running & Track Footwear",
      description: "Breathable mesh GEL-cushion running shoes built for long-distance stability and road runs.",
      url: "https://www.asics.com/in/",
      siteLabel: "asics.com/in",
    },
    {
      name: "REEBOK",
      tagline: "Classic Leather Retro & Court Trainers",
      description: "Clean heritage leather and suede classic runners with sculpted EVA cushioning.",
      url: "https://reebok.abfrl.in/",
      siteLabel: "reebok.abfrl.in",
    },
    {
      name: "NEW BALANCE",
      tagline: "Heritage Suede Runners & Street Sneakers",
      description: "574-inspired tonal suede and ripstop mesh sneakers engineered for daily comfort.",
      url: "https://www.newbalance.com/",
      siteLabel: "newbalance.com",
    },
    {
      name: "LOTTO",
      tagline: "Italian Sport Mesh & Turf Footwear",
      description: "Lightweight knitted running shoes and cushioned EVA athletic trainers.",
      url: "https://www.lottosport.in/",
      siteLabel: "lottosport.in",
    },
    {
      name: "ASIAN",
      tagline: "High-Top Chunky Sneakers & Value Runners",
      description: "Street-ready textured chunky high-tops and dual-density memory foam sneakers under Rs.699.",
      url: "https://www.asianfootwears.com/",
      siteLabel: "asianfootwears.com",
    },
    {
      name: "CONVERSE",
      tagline: "Original Canvas Chuck Low & High-Tops",
      description: "Timeless heavy canvas sneakers with Ortholite insole and vulcanized rubber toe cap.",
      url: "https://www.converse.in/",
      siteLabel: "converse.in",
    },
    {
      name: "SG",
      tagline: "Pro Cricket Studded & Turf Sports Shoes",
      description: "Lightweight ventilated cricket and turf trainers by Sanspareils Greenlands.",
      url: "https://shop.teamsg.in/",
      siteLabel: "teamsg.in",
    },
    {
      name: "NIVIA",
      tagline: "Badminton, Turf & Indoor Court Footwear",
      description: "High-grip non-marking mesh court shoes engineered for fast lateral agility.",
      url: "https://www.niviasports.com/",
      siteLabel: "niviasports.com",
    },
    {
      name: "VECTOR X",
      tagline: "Indoor Gum-Sole Court & Futsal Trainers",
      description: "Breathable synthetic court shoes with herringbone non-marking gum outsoles.",
      url: "https://www.vector-x.com/",
      siteLabel: "vector-x.com",
    },
    {
      name: "DSC",
      tagline: "Fearless Cricket & Multi-Sport Runners",
      description: "Lightweight breathable neon-trimmed cricket and athletic field trainers by Delux Sports.",
      url: "https://www.dsc-cricket.com/",
      siteLabel: "dsc-cricket.com",
    },
    {
      name: "VERO MODA",
      tagline: "European Women Western Dresses & Tailored Shirts",
      description: "Clean modern silhouettes, pleated wrap midi dresses, and oversized striped cotton shirts for women.",
      url: "https://www.veromoda.in/",
      siteLabel: "veromoda.in",
    },
    {
      name: "ONLY",
      tagline: "Women's Vintage Wide-Leg Denim & Casuals",
      description: "High-rise vintage wash wide-leg jeans and casual everyday women's fashion under Rs.2,000.",
      url: "https://www.only.in/",
      siteLabel: "only.in",
    },
    {
      name: "MANGO",
      tagline: "Mediterranean Women Tailoring, Blazers & Poplin",
      description: "Structured monochrome studio blazers and organic combed poplin shirts designed for modern women.",
      url: "https://shop.mango.com/in",
      siteLabel: "shop.mango.com/in",
    },
    {
      name: "AND",
      tagline: "Anita Dongre Contemporary Women Eveningwear",
      description: "Sleek satin bias-cut cocktail dresses and refined city eveningwear silhouettes.",
      url: "https://www.andindia.com/",
      siteLabel: "andindia.com",
    },
    {
      name: "W FOR WOMAN",
      tagline: "Modern Indian Women Traditional Kurtas & Sets",
      description: "Crimson thread-embroidered traditional kurtas and coordinated ethnic bottoms for festive and office wear.",
      url: "https://wforwoman.com/",
      siteLabel: "wforwoman.com",
    },
    {
      name: "GLOBAL DESI",
      tagline: "Boho-Chic Indian Women Traditional Kurtas",
      description: "Indigo block-printed ethnic kurtis and artisanal mirror-accented dupattas.",
      url: "https://www.globaldesi.in/",
      siteLabel: "globaldesi.in",
    },
    {
      name: "SOCH",
      tagline: "Signature Women Traditional Suits & Organza Sarees",
      description: "Teal embroidered Anarkali suits and sheer floral organza sarees for celebrations.",
      url: "https://www.soch.com/",
      siteLabel: "soch.com",
    },
    {
      name: "NALLI",
      tagline: "Heritage Kanjeevaram & Pure Silk Sarees Since 1928",
      description: "Authentic crimson temple-border Kanjeevaram sarees with heirloom zari weaving from Chennai.",
      url: "https://www.nalli.com/",
      siteLabel: "nalli.com",
    },
    {
      name: "CASIO",
      tagline: "Shock-Resistant Youth & Digital Sports Watches",
      description: "Iconic multi-function LED sports chronographs, world-time LCD dials, and 50m resin sports watches.",
      url: "https://www.casio.com/in/",
      siteLabel: "casio.com/in",
    },
    {
      name: "TIMEX",
      tagline: "Ironman Marathon & Expedition Sports Watches",
      description: "30-lap memory digital timers, Indiglo backlit sports dials, and outdoor athletic wristwear.",
      url: "https://www.timexindia.com/",
      siteLabel: "timexindia.com",
    },
    {
      name: "SONATA",
      tagline: "SF Super Fibre Rugged Digital Sports Watches",
      description: "100m water-resistant matte polyurethane sports watches engineered by Titan for active training.",
      url: "https://www.sonatawatches.in/",
      siteLabel: "sonatawatches.in",
    },
    {
      name: "US POLO ASSN.",
      tagline: "Classic Pique Polos & Emerald Resort Co-Ords",
      description: "Breathable combed cotton men's resort co-ords, knit collars, and iconic sporty casuals.",
      url: "https://uspoloassn.in/",
      siteLabel: "uspoloassn.in",
    },
    {
      name: "JACK & JONES",
      tagline: "Men's Washed Denim Shirts & Urban Outerwear",
      description: "Indigo chambray twin-pocket denim shirts and European slim street casuals.",
      url: "https://www.jackjones.in/",
      siteLabel: "jackjones.in",
    },
    {
      name: "MUFTI",
      tagline: "Utility Stretch Cargos & Contemporary Men Wear",
      description: "Multi-pocket tapered slate cargos, stretch chinos, and relaxed street casuals crafted in India.",
      url: "https://www.muftijeans.in/",
      siteLabel: "muftijeans.in",
    },
    {
      name: "HIGHLANDER",
      tagline: "Corduroy Overshirts, Cuban Polos & Gen-Z Layers",
      description: "Trend-led corduroy utility shackets and textured oatmeal Cuban collar resort shirts under Rs.999.",
      url: "https://www.highlanderclothing.com/",
      siteLabel: "highlanderclothing.com",
    },
    {
      name: "VAN HEUSEN",
      tagline: "Flex-Stretch Tailored Blazers & Smart Workwear",
      description: "Modern two-button power-stretch navy blazers and sharp boardroom-to-eveningwear tailoring.",
      url: "https://www.vanheusenindia.com/",
      siteLabel: "vanheusenindia.com",
    },
  ];

  const BRAND_URL_MAP = new Map(BRAND_CATALOG.map((b) => [b.name, b]));

  const ELITE_CATEGORIES = [
    { category: "Women Ethnic", sub: "Sarees & Kurtis", type: "saree", color: "#bd8863", accent: "#473020", imageUrl: "/assets/products/chanderi_silk_saree.jpg" },
    { category: "Women Western", sub: "Maxi & Midi Dresses", type: "dress", color: "#b56576", accent: "#f4a261", imageUrl: "/assets/products/white_floral_maxi.jpg" },
    { category: "Men Formal & Casual", sub: "Blazers & Shirts", type: "blazer", color: "#473020", accent: "#bd8863", imageUrl: "/assets/products/beige_formal_blazer.jpg" },
    { category: "Men Traditional", sub: "Kurtas & Sherwanis", type: "kurta", color: "#c7b2a1", accent: "#473020", imageUrl: "/assets/products/royal_silk_sherwani.jpg" },
    { category: "Denim & Bottoms", sub: "Jeans & Trousers", type: "denim", color: "#1e3a5f", accent: "#d4a373", imageUrl: "/assets/products/selvedge_denim_outfit.jpg" },
    { category: "Active & Inners", sub: "Sport & Thermals", type: "hoodie", color: "#5c4b43", accent: "#e6ccb2", imageUrl: "/assets/products/tech_fleece_activewear.jpg" },
    { category: "Accessories", sub: "Totes, Caps & Frames", type: "tote", color: "#473020", accent: "#c7b2a1", imageUrl: "/assets/products/accessories_collection.jpg" },
    { category: "Watches", sub: "AP, Fastrack & Analog", type: "watch", color: "#1f4d3b", accent: "#bd8863", imageUrl: "/assets/products/mens_watches.jpg" },
    { category: "Winter Store", sub: "Coats & Sweaters", type: "sweater", color: "#c7b2a1", accent: "#473020", imageUrl: "/assets/products/winter_store_knitwear.jpg" },
    { category: "Jackets & Sweatshirts", sub: "Bombers, Puffers & Fleece", type: "jacket", color: "#473020", accent: "#bd8863", imageUrl: "/assets/products/winter_jackets_sweatshirts.jpg" },
    { category: "Formal Shoes", sub: "Oxfords & Derbies", type: "shoe", color: "#9c5a2d", accent: "#252525", imageUrl: "/assets/products/mens_formal_shoes.jpg" },
    { category: "Sports Shoes", sub: "Nike, Puma & Campus", type: "shoe", color: "#272422", accent: "#bd8863", imageUrl: "/assets/products/nike_revolution_sports_shoes.jpg" },
    { category: "College & Travel Bags", sub: "Backpacks & Duffels", type: "tote", color: "#263c5a", accent: "#bd8863", imageUrl: "/assets/products/skybags_college_backpack.jpg" },
    { category: "T-Shirts & Streetwear", sub: "Doomsday & Boxy Tees", type: "tee", color: "#231f1d", accent: "#bd8863", imageUrl: "/assets/products/doomsday_oversized_drop_tee.jpg" },
    { category: "Women Sarees", sub: "Nalli & Soch Silk Sarees", type: "saree", color: "#b91c1c", accent: "#eab308", imageUrl: "/assets/products/nalli_crimson_silk_saree.jpg" },
    { category: "Women Shirts", sub: "Mango & Vero Moda Poplin", type: "shirt", color: "#0f4c5c", accent: "#f8fafc", imageUrl: "/assets/products/mango_white_poplin_shirt.jpg" },
    { category: "Women Jeans", sub: "ONLY & Levi's High-Rise", type: "denim", color: "#2563eb", accent: "#1e293b", imageUrl: "/assets/products/only_wideleg_women_jeans.jpg" },
    { category: "Sports Watches", sub: "Casio, Timex & Sonata", type: "watch", color: "#18181b", accent: "#22c55e", imageUrl: "/assets/products/casio_digital_sport_watch.jpg" },
    { category: "Men Polos & Co-Ords", sub: "U.S. Polo & Highlander", type: "polo", color: "#059669", accent: "#e7e0d6", imageUrl: "/assets/products/uspolo_emerald_polo_men.jpg" },
  ];

  const GENZ_SHORTCUTS = [
    { label: "Sports Shoes", tag: "Nike · Puma", imageUrl: "/assets/products/nike_revolution_sports_shoes.jpg", brand: "All", category: "Sports Shoes" },
    { label: "AP & Fastrack Watches", tag: "From Rs.549", imageUrl: "/assets/products/ap_royal_oak_watch.jpg", brand: "All", category: "Watches" },
    { label: "College & Travel Bags", tag: "From Rs.1,099", imageUrl: "/assets/products/skybags_college_backpack.jpg", brand: "All", category: "College & Travel Bags" },
    { label: "Doomsday Tees", tag: "From Rs.499", imageUrl: "/assets/products/doomsday_oversized_drop_tee.jpg", brand: "All", category: "T-Shirts & Streetwear" },
    { label: "Street Puffer & Jackets", tag: "From Rs.478", imageUrl: "/assets/products/doomsday_quilted_puffer.jpg", brand: "All", category: "Jackets & Sweatshirts" },
    { label: "Travel Duffels", tag: "45L Cabin", imageUrl: "/assets/products/american_tourister_travel_duffel.jpg", brand: "All", category: "College & Travel Bags" },
    { label: "Winter Knitwear", tag: "52% Off", imageUrl: "/assets/products/winter_store_knitwear.jpg", brand: "All", category: "Winter Store" },
    { label: "Flipkart Live ↗", tag: "Official", imageUrl: "/assets/products/rosegold_espresso_watch.jpg", externalUrl: "https://www.flipkart.com/ls-aw-gen-z-men-ub-at-store?pageUID=1798267035802" },
  ];

  const GENZ_TREND_CARDS = [
    { title: "Doomsday Quilted Puffer Jacket", offer: "55% Off · Rs.1,799", slug: "doomsday-quilted-puffer-jacket", imageUrl: "/assets/products/doomsday_quilted_puffer.jpg", note: "Heavy street drop baffled winter outerwear" },
    { title: "Doomsday ’26 Oversized Drop Tee", offer: "Street Drop · Rs.649", slug: "doomsday-oversized-drop-tee", imageUrl: "/assets/products/doomsday_oversized_drop_tee.jpg", note: "280gsm boxy graphic t-shirt" },
    { title: "AP Royale Octagon Steel Watch", offer: "61% Off · Rs.1,949", slug: "ap-royal-oak-chrono-watch", imageUrl: "/assets/products/ap_royal_oak_watch.jpg", note: "Brushed octagonal bezel chronograph" },
    { title: "Skybags 32L Laptop Backpack", offer: "52% Off · Rs.1,099", slug: "skybags-campus-laptop-backpack", imageUrl: "/assets/products/skybags_college_backpack.jpg", note: "Padded 16-inch college & travel pack" },
  ];

  const SHOE_BRAND_SPOTLIGHT = [
    { slug: "asics-gel-blue-runner", brandMark: "asics", offer: "Min. 55% Off", theme: "sb-bg-asics", accentColor: "#1d4ed8", imageUrl: "/assets/products/asics_blue_running_shoes.jpg" },
    { slug: "puma-nitro-sprint-sneakers", brandMark: "PUMA", offer: "Min. 65% Off", theme: "sb-bg-puma", accentColor: "#111827", imageUrl: "/assets/products/puma_nitro_sports_shoes.jpg" },
    { slug: "reebok-classic-leather-white", brandMark: "Reebok", offer: "Min. 60% Off", theme: "sb-bg-reebok", accentColor: "#b91c1c", imageUrl: "/assets/products/reebok_classic_white_shoes.jpg" },
    { slug: "new-balance-574-charcoal", brandMark: "new balance", offer: "Min. 40% Off", theme: "sb-bg-nb", accentColor: "#dc2626", imageUrl: "/assets/products/new_balance_black_574_shoes.jpg" },
    { slug: "lotto-vertigo-black-runner", brandMark: "lotto", offer: "Min. 50% Off", theme: "sb-bg-lotto", accentColor: "#dc2626", imageUrl: "/assets/products/lotto_black_neon_shoes.jpg" },
    { slug: "nike-revolution-running-shoes", brandMark: "NIKE", offer: "Min. 50% Off*", theme: "sb-bg-nike", accentColor: "#111827", imageUrl: "/assets/products/nike_revolution_sports_shoes.jpg" },
    { slug: "asian-everest-chunky-shoes", brandMark: "asian", offer: "Under ₹699", theme: "sb-bg-asian", accentColor: "#374151", imageUrl: "/assets/products/asian_olive_chunky_shoes.jpg" },
    { slug: "converse-chuck-navy-low", brandMark: "CONVERSE", offer: "Up to 50% Off", theme: "sb-bg-converse", accentColor: "#1e3a5f", imageUrl: "/assets/products/converse_navy_canvas_shoes.jpg" },
    { slug: "sg-scorch-cricket-shoes", brandMark: "SG", offer: "Up to 40% Off", theme: "sb-bg-sg", accentColor: "#0f172a", imageUrl: "/assets/products/sg_white_blue_cricket_shoes.jpg" },
    { slug: "nivia-flash-court-shoes", brandMark: "NIVIA", offer: "Min. 40% Off", theme: "sb-bg-nivia", accentColor: "#1d4ed8", imageUrl: "/assets/products/nivia_black_blue_court_shoes.jpg" },
    { slug: "vectorx-court-gum-shoes", brandMark: "VECTOR X", offer: "Min. 35% Off", theme: "sb-bg-vectorx", accentColor: "#b91c1c", imageUrl: "/assets/products/vectorx_white_red_court_shoes.jpg" },
    { slug: "dsc-beanz-lime-shoes", brandMark: "DSC FEARLESS", offer: "Up to 40% Off", theme: "sb-bg-dsc", accentColor: "#1f2937", imageUrl: "/assets/products/dsc_white_lime_cricket_shoes.jpg" },
  ];

  const WOMEN_FASHION_SPOTLIGHT = [
    { slug: "veromoda-emerald-wrap-dress", brandMark: "VERO MODA", group: "Women Western", offer: "Min. 50% Off", theme: "wb-bg-veromoda", accentColor: "#047857", imageUrl: "/assets/products/veromoda_emerald_dress.jpg" },
    { slug: "and-noir-satin-dress", brandMark: "AND", group: "Women Western", offer: "Min. 50% Off", theme: "wb-bg-and", accentColor: "#18181b", imageUrl: "/assets/products/and_satin_evening_dress.jpg" },
    { slug: "mango-black-studio-blazer", brandMark: "MANGO", group: "Women Western", offer: "Runway Pick", theme: "wb-bg-mango", accentColor: "#1f2937", imageUrl: "/assets/products/mango_tweed_jacket_women.jpg" },
    { slug: "w-woman-crimson-festive-kurta", brandMark: "W FOR WOMAN", group: "Women Ethnic", offer: "50% Off · Traditional", theme: "wb-bg-w", accentColor: "#7f1d1d", imageUrl: "/assets/products/w_crimson_kurta_set.jpg" },
    { slug: "global-desi-indigo-kurta", brandMark: "GLOBAL DESI", group: "Women Ethnic", offer: "Under ₹1,499", theme: "wb-bg-global", accentColor: "#1e3a5f", imageUrl: "/assets/products/globaldesi_indigo_kurta.jpg" },
    { slug: "soch-teal-anarkali-suit", brandMark: "SOCH", group: "Women Ethnic", offer: "50% Off · Anarkali", theme: "wb-bg-soch", accentColor: "#0f766e", imageUrl: "/assets/products/soch_teal_anarkali_suit.jpg" },
    { slug: "nalli-crimson-kanjeevaram-saree", brandMark: "NALLI", group: "Women Sarees", offer: "Heritage Silk", theme: "wb-bg-nalli", accentColor: "#b91c1c", imageUrl: "/assets/products/nalli_crimson_silk_saree.jpg" },
    { slug: "soch-rose-organza-saree", brandMark: "SOCH SAREES", group: "Women Sarees", offer: "Min. 50% Off", theme: "wb-bg-soch-saree", accentColor: "#9333ea", imageUrl: "/assets/products/soch_rose_organza_saree.jpg" },
    { slug: "mango-white-poplin-shirt", brandMark: "MANGO SHIRTS", group: "Women Shirts", offer: "Under ₹1,349", theme: "wb-bg-mango-shirt", accentColor: "#0f172a", imageUrl: "/assets/products/mango_white_poplin_shirt.jpg" },
    { slug: "veromoda-sky-stripe-shirt", brandMark: "VERO MODA", group: "Women Shirts", offer: "52% Off · Shirts", theme: "wb-bg-veromoda-shirt", accentColor: "#0f4c5c", imageUrl: "/assets/products/veromoda_stripe_women_shirt.jpg" },
    { slug: "only-highrise-wide-jeans", brandMark: "ONLY", group: "Women Jeans", offer: "52% Off · Wide Jeans", theme: "wb-bg-only", accentColor: "#1d4ed8", imageUrl: "/assets/products/only_wideleg_women_jeans.jpg" },
    { slug: "levis-724-highrise-jeans", brandMark: "LEVI'S WOMEN", group: "Women Jeans", offer: "50% Off · 724 Jeans", theme: "wb-bg-levis-women", accentColor: "#1e3a5f", imageUrl: "/assets/products/levis_highrise_women_jeans.jpg" },
  ];

  let activeWomenGroup = "All";

  const MEN_WATCH_SPOTLIGHT = [
    { slug: "uspolo-emerald-pique-polo", brandMark: "U.S. POLO ASSN.", group: "Men Clothing", offer: "48% Off · Co-Ord", theme: "mb-bg-uspolo", accentColor: "#047857", imageUrl: "/assets/products/uspolo_emerald_polo_men.jpg" },
    { slug: "jackjones-indigo-denim-overshirt", brandMark: "JACK & JONES", group: "Men Clothing", offer: "50% Off · Chambray", theme: "mb-bg-jackjones", accentColor: "#1e3a8a", imageUrl: "/assets/products/jackjones_denim_shirt_men.jpg" },
    { slug: "highlander-olive-corduroy-shirt", brandMark: "HIGHLANDER", group: "Men Clothing", offer: "57% Off · Overshirt", theme: "mb-bg-highlander", accentColor: "#365314", imageUrl: "/assets/products/highlander_corduroy_shirt_men.jpg" },
    { slug: "mufti-charcoal-cargo-chinos", brandMark: "MUFTI", group: "Men Clothing", offer: "50% Off · Cargos", theme: "mb-bg-mufti", accentColor: "#334155", imageUrl: "/assets/products/mufti_charcoal_cargos_men.jpg" },
    { slug: "vanheusen-navy-flex-blazer", brandMark: "VAN HEUSEN", group: "Men Clothing", offer: "57% Off · Blazer", theme: "mb-bg-vanheusen", accentColor: "#1e3a8a", imageUrl: "/assets/products/vanheusen_navy_blazer_men.jpg" },
    { slug: "levis-trucker-indigo-jacket", brandMark: "LEVI'S JACKET", group: "Men Clothing", offer: "53% Off · Trucker", theme: "mb-bg-levismen", accentColor: "#1d4ed8", imageUrl: "/assets/products/levis_indigo_trucker_men.jpg" },
    { slug: "fabindia-midnight-short-kurta", brandMark: "FABINDIA MEN", group: "Men Clothing", offer: "43% Off · Kurta", theme: "mb-bg-fabmen", accentColor: "#1e293b", imageUrl: "/assets/products/fabindia_navy_kurta_men.jpg" },
    { slug: "highlander-beige-resort-coord", brandMark: "HIGHLANDER", group: "Men Clothing", offer: "Under ₹899 · Resort", theme: "mb-bg-resort", accentColor: "#78350f", imageUrl: "/assets/products/highlander_resort_shirt_men.jpg" },
    { slug: "casio-youth-digital-sport-watch", brandMark: "CASIO", group: "Sports Watches", offer: "50m Digital · ₹1,795", theme: "mb-bg-casio", accentColor: "#166534", imageUrl: "/assets/products/casio_digital_sport_watch.jpg" },
    { slug: "timex-marathon-digital-watch", brandMark: "TIMEX", group: "Sports Watches", offer: "47% Off · Expedition", theme: "mb-bg-timex", accentColor: "#1d4ed8", imageUrl: "/assets/products/timex_marathon_sport_watch.jpg" },
    { slug: "sonata-sf-ocean-digital-watch", brandMark: "SONATA SF", group: "Sports Watches", offer: "Under ₹999 · 100m", theme: "mb-bg-sonata", accentColor: "#c2410c", imageUrl: "/assets/products/sonata_sf_digital_watch.jpg" },
    { slug: "fastrack-reflex-active-sport-watch", brandMark: "FASTRACK", group: "Sports Watches", offer: "46% Off · Chrono", theme: "mb-bg-fastrack", accentColor: "#18181b", imageUrl: "/assets/products/fastrack_silicone_sport_watch.jpg" },
  ];

  let activeMenGroup = "All";

  const PRICE_STEAL_TIERS = [
    { label: "Under Rs.499", maxRupees: 500, sub: "Varsity Tees & Indie Kurtas", badge: "STEAL DEAL" },
    { label: "Under Rs.999", maxRupees: 1000, sub: "Mesh Jerseys, Polos & Camp Shirts", badge: "HOT PICK" },
    { label: "Under Rs.1,499", maxRupees: 1500, sub: "Barrel Jeans, Korean Pants & Shackets", badge: "BEST VALUE" },
    { label: "Under Rs.1,999", maxRupees: 2000, sub: "Full AW ’26 Outerwear, Blazers & Sarees", badge: "ALL STORE" },
  ];

  const BLOG_POSTS = [
    {
      tag: "EVERYDAY ELEGANCE",
      title: "Transitioning From Boardroom Tailoring to Evening Grace",
      meta: "Style Points Editorial · 4 min read",
      body: "Modern Indian wardrobes thrive on versatile silhouettes. Pairing Raymond fine-spun slim trousers with a crisp Allen Solly cotton shirt transitions cleanly from morning briefings to evening dinners when layered under a neutral blazer.",
    },
    {
      tag: "TIMELESS FORM",
      title: "Chanderi Weaves & Chikankari: Caring for Handloom Staples",
      meta: "Craft Journal · 3 min read",
      body: "Handloom Chanderi sarees and pure mulmul Chikankari sets breathe effortlessly in warm climates. Store woven silk-cottons folded in breathable muslin away from direct sunlight to preserve zari luster for decades.",
    },
    {
      tag: "MATERNITY & COMFORT",
      title: "Choosing Soft Georgette & Modal Cuts for All-Day Ease",
      meta: "Inclusive Fit Guide · 3 min read",
      body: "Fluid A-line midis and empire-gather georgette maxi dresses adapt gracefully across every stage while remaining lightweight and travel-ready.",
    },
    {
      tag: "BRAND CURATION",
      title: "How We Select Heritage & Global Labels for Style Points",
      meta: "Atelier Notes · 4 min read",
      body: "From Manyavar festive wear and Fabindia artisanal cottons to Levi's selvedge denim and Nike Active performance layers, every piece is vetted for stitch density, fabric handfeel, and honest pricing.",
    },
  ];

  const FAQ_ITEMS = [
    {
      q: "How fast is shipping and when is it free?",
      a: "Orders above Rs.1,500.00 qualify for complimentary express shipping across India. Orders under Rs.1,500.00 carry a flat Rs.99.00 shipping fee and arrive within 2–5 business days.",
    },
    {
      q: "Are all branded clothes authentic?",
      a: "Yes. Every item from Raymond, Manyavar, Fabindia, Allen Solly, Levi's, Nike Active, and Style Points is sourced directly with verified inventory tracking and official brand references listed on our Brands page.",
    },
    {
      q: "What is your return & size exchange policy?",
      a: "Unused garments with original tags can be exchanged for another size or returned within 14 days of delivery.",
    },
    {
      q: "How is my account and checkout secured?",
      a: "Passwords are hashed with salted scrypt, sessions use HttpOnly SameSite cookies, mutating requests require verified CSRF tokens, and order totals are calculated strictly on the server.",
    },
  ];

  const GARMENT_PATHS = {
    dress: ["M82 26 L100 38 L120 38 L138 26 L154 44 L142 74 L164 176 L56 176 L78 74 L66 44 Z"],
    saree: ["M74 26 L142 26 L156 176 L64 176 Z", "M74 26 L154 116 L138 128 L68 50 Z"],
    kurta: ["M64 32 L96 22 L110 34 L124 22 L156 32 L176 80 L152 90 L142 58 L142 174 L78 174 L78 58 L68 90 L44 80 Z", "M110 34 L110 82"],
    blazer: ["M66 32 L94 22 L110 66 L126 22 L154 32 L174 84 L152 92 L144 62 L144 166 L76 166 L76 62 L68 92 L46 84 Z"],
    shirt: ["M66 32 L94 22 L110 38 L126 22 L154 32 L174 78 L152 88 L144 60 L144 160 L76 160 L76 60 L68 88 L46 78 Z"],
    polo: ["M64 36 L94 26 L110 46 L126 26 L156 36 L174 72 L150 82 L142 60 L142 158 L78 158 L78 60 L70 82 L46 72 Z"],
    trouser: ["M76 28 L144 28 L150 174 L120 174 L110 90 L100 174 L70 174 Z"],
    denim: ["M76 28 L144 28 L152 174 L120 174 L110 92 L100 174 L68 174 Z"],
    jacket: ["M66 34 L94 24 L110 34 L126 24 L154 34 L174 80 L150 90 L144 64 L144 148 L76 148 L76 64 L70 90 L46 80 Z"],
    coat: ["M65 28 L92 20 L108 32 L128 20 L155 28 L174 72 L152 82 L144 56 L144 176 L76 176 L76 56 L68 82 L46 72 Z"],
    vest: ["M76 32 L96 26 L110 42 L124 26 L144 32 L148 76 L144 156 L76 156 L72 76 Z"],
    bomber: ["M68 38 L94 26 C104 34 116 34 126 26 L152 38 L174 84 L152 94 L142 64 L142 146 L78 146 L78 64 L68 94 L46 84 Z"],
    hoodie: ["M84 36 C86 14 134 14 136 36 L160 44 L178 90 L154 98 L144 68 L144 160 L76 160 L76 68 L66 98 L42 90 L60 44 Z", "M88 112 L132 112 L136 144 L84 144 Z"],
    tee: ["M64 36 L94 28 C104 38 116 38 126 28 L156 36 L174 68 L150 78 L142 58 L142 156 L78 156 L78 58 L70 78 L46 68 Z"],
    tote: ["M86 58 C86 24 134 24 134 58 L156 58 L164 170 L56 170 L64 58 Z"],
    cap: ["M56 108 C56 58 164 58 164 108 L184 122 C156 132 82 132 56 118 Z"],
    sunglasses: ["M42 86 L98 86 L94 122 C74 126 50 122 42 108 Z", "M122 86 L178 86 L178 108 C170 122 146 126 126 122 Z", "M98 92 L122 92"],
    watch: ["M90 22 L130 22 L130 58 L90 58 Z", "M90 142 L130 142 L130 178 L90 178 Z", "M74 100 A36 36 0 1 0 146 100 A36 36 0 1 0 74 100 Z"],
    sweater: ["M64 34 L94 26 C104 38 116 38 126 26 L156 34 L176 82 L152 92 L144 62 L144 162 L76 162 L76 62 L68 92 L44 82 Z"],
    shoe: ["M42 126 L86 92 L114 114 L178 122 C188 126 188 144 174 148 L44 148 Z"],
  };

  const state = {
    route: "/",
    products: [],
    allProducts: [],
    selectedCategory: "All",
    selectedBrand: "All",
    maxPriceRupees: 2000,
    searchQuery: "",
    featuredOnly: false,
    sortBy: "featured",
    trendingSection: "trending",
    selectedSizes: new Map(),
    wishlist: new Set(),
    compare: new Set(),
    cart: { items: [], itemCount: 0, subtotalCents: 0, shippingCents: 0, taxCents: 0, totalCents: 0 },
    user: null,
    csrfToken: "",
    activeModalProduct: null,
    activeModalSize: "",
    runwayIndex: 0,
    runwaySpinning: true,
    runwayAutoTimer: null,
    runwaySize: "",
    modalSpinning: false,
    outfitIndexes: { top: 0, bottom: 0, acc: 0 },
    aiInteractionId: null,
  };

  const SVG_NS = "http://www.w3.org/2000/svg";

  function el(tag, className, text) {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  function externalLink(href, label, className = "external-url-link") {
    const a = el("a", className, label);
    a.href = href;
    a.target = "_blank";
    a.rel = "noopener noreferrer";
    return a;
  }

  function formatMoney(paise) {
    const rupees = Number(paise || 0) / 100;
    return `Rs.${rupees.toLocaleString("en-IN", { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  }

  function buildGarmentSvg(garmentType, colorHex, accentHex, sizePx = 152) {
    const svg = document.createElementNS(SVG_NS, "svg");
    svg.setAttribute("viewBox", "0 0 220 200");
    svg.setAttribute("width", String(sizePx));
    svg.setAttribute("height", String(Math.round(sizePx * 0.91)));
    svg.setAttribute("aria-hidden", "true");

    const glow = document.createElementNS(SVG_NS, "circle");
    glow.setAttribute("cx", "110");
    glow.setAttribute("cy", "102");
    glow.setAttribute("r", "66");
    glow.setAttribute("fill", accentHex || "#bd8863");
    glow.setAttribute("fill-opacity", "0.24");
    svg.appendChild(glow);

    for (const d of GARMENT_PATHS[garmentType] || GARMENT_PATHS.tee) {
      const shape = document.createElementNS(SVG_NS, "path");
      shape.setAttribute("d", d);
      shape.setAttribute("fill", colorHex || "#473020");
      shape.setAttribute("stroke", "rgba(71,48,32,0.5)");
      shape.setAttribute("stroke-width", "2.2");
      shape.setAttribute("stroke-linejoin", "round");
      svg.appendChild(shape);
    }

    const highlight = document.createElementNS(SVG_NS, "line");
    highlight.setAttribute("x1", "88");
    highlight.setAttribute("y1", "50");
    highlight.setAttribute("x2", "124");
    highlight.setAttribute("y2", "50");
    highlight.setAttribute("stroke", "rgba(255,255,255,0.55)");
    highlight.setAttribute("stroke-width", "2");
    highlight.setAttribute("stroke-linecap", "round");
    svg.appendChild(highlight);
    return svg;
  }

  function buildProductMedia(product, sizePx = 152) {
    if (product && product.imageUrl) {
      const img = el("img", "product-photo");
      img.src = product.imageUrl;
      img.alt = product.name || "Style Points clothing";
      img.loading = "lazy";
      return img;
    }
    return buildGarmentSvg(
      product ? product.garmentType : "tee",
      product ? product.colorHex : "#473020",
      product ? product.accentHex : "#bd8863",
      sizePx
    );
  }

  function showToast(message, isError = false) {
    const stack = document.getElementById("toastStack");
    const toast = el("div", isError ? "toast-item is-error" : "toast-item", message);
    stack.appendChild(toast);
    window.setTimeout(() => toast.remove(), 3200);
  }

  async function apiRequest(url, options = {}) {
    const method = (options.method || "GET").toUpperCase();
    const headers = new Headers(options.headers || {});
    if (options.body !== undefined) headers.set("Content-Type", "application/json");
    if (method !== "GET" && method !== "HEAD" && state.csrfToken) {
      headers.set("X-CSRF-Token", state.csrfToken);
    }
    const res = await fetch(url, {
      method,
      headers,
      credentials: "same-origin",
      body: options.body !== undefined ? JSON.stringify(options.body) : undefined,
    });
    const data = await res.json().catch(() => ({}));
    if (data && typeof data.csrfToken === "string") state.csrfToken = data.csrfToken;
    if (!res.ok) throw new Error(data.error || `Request failed (${res.status})`);
    return data;
  }

  function currentRoutePath() {
    const hash = window.location.hash || "";
    if (hash.startsWith("#/")) return hash.slice(1);
    const path = window.location.pathname || "/";
    if (path.endsWith("index.html")) return "/";
    return path || "/";
  }

  function navigateTo(route) {
    window.location.hash = route.startsWith("/") ? `#${route}` : `#/${route}`;
  }

  function renderActivePage() {
    const route = currentRoutePath();
    state.route = route;

    const views = {
      "/": "pageHome",
      "/products": "pageProducts",
      "/brands": "pageBrands",
      "/trending": "pageTrending",
      "/blog": "pageBlog",
      "/about": "pageAbout",
      "/faq": "pageFaq",
      "/contact": "pageContact",
    };

    Object.values(views).forEach((id) => document.getElementById(id).classList.add("is-hidden"));
    document.getElementById("pageProductDetail").classList.add("is-hidden");

    document.querySelectorAll(".subnav-link").forEach((a) => {
      a.classList.toggle("is-active", a.dataset.route === route);
    });
    document.querySelectorAll("[data-mob-route]").forEach((btn) => {
      btn.classList.toggle("is-active", btn.dataset.mobRoute === route);
    });

    if (route.startsWith("/product/")) {
      const slug = route.slice("/product/".length);
      document.getElementById("pageProductDetail").classList.remove("is-hidden");
      renderProductDetailPage(slug);
    } else {
      const targetId = views[route] || "pageHome";
      document.getElementById(targetId).classList.remove("is-hidden");
      if (route === "/trending") renderTrendingPage();
    }
    window.scrollTo({ top: 0, behavior: "instant" });
  }

  function createProductCard(product) {
    const card = el("article", "product-card");
    const visual = el("div", "card-visual");
    visual.setAttribute("role", "button");
    visual.setAttribute("tabindex", "0");
    visual.setAttribute("aria-label", `Inspect ${product.name}`);
    visual.appendChild(buildProductMedia(product, 150));
    if (product.badge) visual.appendChild(el("span", "card-badge", product.badge));

    const quickTools = el("div", "card-quick-tools");
    const wishBtn = el("button", state.wishlist.has(product.id) ? "icon-tool-btn is-active" : "icon-tool-btn", "♡");
    wishBtn.type = "button";
    wishBtn.setAttribute("aria-label", `Save ${product.name} to wishlist`);
    wishBtn.addEventListener("click", (ev) => {
      ev.stopPropagation();
      toggleWishlist(product.id);
    });

    const cmpBtn = el("button", state.compare.has(product.id) ? "icon-tool-btn is-active" : "icon-tool-btn", "⇄");
    cmpBtn.type = "button";
    cmpBtn.setAttribute("aria-label", `Compare ${product.name}`);
    cmpBtn.addEventListener("click", (ev) => {
      ev.stopPropagation();
      toggleCompare(product.id);
    });

    quickTools.append(wishBtn, cmpBtn);
    visual.appendChild(quickTools);
    visual.addEventListener("click", () => openProductModal(product));
    visual.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        openProductModal(product);
      }
    });

    const body = el("div", "card-body");
    const metaRow = el("div", "card-meta-row");
    metaRow.appendChild(el("span", "brand-chip", product.brandLine));
    metaRow.appendChild(el("span", "", product.category));

    const title = el("h3", "card-title", product.name);
    title.tabIndex = 0;
    title.addEventListener("click", () => openProductModal(product));
    title.addEventListener("keydown", (ev) => {
      if (ev.key === "Enter" || ev.key === " ") {
        ev.preventDefault();
        openProductModal(product);
      }
    });
    const tagline = el("p", "card-tagline", product.tagline);

    const ratingRow = el("div", "rating-row");
    ratingRow.appendChild(el("span", "rating-pill", `${(product.rating || 4.5).toFixed(1)} ★`));
    ratingRow.appendChild(
      el("span", "reviews-count", `(${Number(product.reviewsCount || 120).toLocaleString("en-IN")})`)
    );
    if (product.priceCents >= 150000) {
      ratingRow.appendChild(el("span", "delivery-tag", "Free Delivery"));
    } else {
      ratingRow.appendChild(el("span", "delivery-tag", "COD Available"));
    }

    const sizesWrap = el("div", "size-pills");
    const selectedSize = state.selectedSizes.get(product.id) || product.sizes[0] || "M";
    state.selectedSizes.set(product.id, selectedSize);

    for (const size of product.sizes) {
      const pill = el("button", size === selectedSize ? "size-pill is-selected" : "size-pill", size);
      pill.type = "button";
      pill.setAttribute("aria-pressed", size === selectedSize ? "true" : "false");
      pill.addEventListener("click", () => {
        state.selectedSizes.set(product.id, size);
        for (const sibling of sizesWrap.children) {
          const active = sibling.textContent === size;
          sibling.classList.toggle("is-selected", active);
          sibling.setAttribute("aria-pressed", active ? "true" : "false");
        }
      });
      sizesWrap.appendChild(pill);
    }

    const footer = el("div", "card-footer");
    const priceStack = el("div", "price-stack");
    const priceLine = el("div", "price-inline-row");
    priceLine.appendChild(el("span", "card-price", formatMoney(product.priceCents)));
    if (product.discountPct > 0) {
      priceLine.appendChild(el("span", "discount-pct", `${product.discountPct}% off`));
    }
    priceStack.appendChild(priceLine);
    if (product.mrpCents) priceStack.appendChild(el("span", "mrp-price", formatMoney(product.mrpCents)));

    const actions = el("div", "card-actions");
    const viewBtn = el("button", "utility-pill btn-sm", "Details");
    viewBtn.type = "button";
    viewBtn.addEventListener("click", () => navigateTo(`/product/${product.slug}`));

    const addBtn = el("button", "btn-espresso btn-sm", product.stock > 0 ? "Add to Cart" : "Sold Out");
    addBtn.type = "button";
    addBtn.disabled = product.stock <= 0;
    addBtn.addEventListener("click", async () => {
      const chosenSize = state.selectedSizes.get(product.id) || product.sizes[0];
      await addToCart(product.id, chosenSize, 1);
    });

    const buyBtn = el("button", "btn-camel btn-sm", "Buy Now");
    buyBtn.type = "button";
    buyBtn.disabled = product.stock <= 0;
    buyBtn.addEventListener("click", async () => {
      const chosenSize = state.selectedSizes.get(product.id) || product.sizes[0];
      await buyNowProduct(product.id, chosenSize, 1);
    });

    actions.append(viewBtn, addBtn, buyBtn);
    footer.append(priceStack, actions);

    body.append(metaRow, title, tagline, ratingRow, sizesWrap, footer);
    card.append(visual, body);
    attachCard3dTilt(card);
    return card;
  }

  function renderEliteCategories() {
    const grid = document.getElementById("eliteCategoriesGrid");
    grid.replaceChildren();
    for (const item of ELITE_CATEGORIES) {
      const card = el("button", "elite-cat-card");
      card.type = "button";
      const thumbWrap = el("div", "elite-cat-thumb");
      thumbWrap.appendChild(buildProductMedia({ name: item.category, imageUrl: item.imageUrl, garmentType: item.type, colorHex: item.color, accentHex: item.accent }, 68));
      card.appendChild(thumbWrap);
      card.appendChild(el("span", "elite-cat-title", item.category));
      card.appendChild(el("span", "elite-cat-sub", item.sub));
      card.addEventListener("click", () => {
        setCategoryFilter(item.category);
        navigateTo("/products");
      });
      grid.appendChild(card);
    }
  }

  function renderBrandsSections() {
    const homeGrid = document.getElementById("homeBrandDirectory");
    const pageGrid = document.getElementById("brandsDirectoryGrid");
    const contactList = document.getElementById("contactPartnerLinks");

    homeGrid.replaceChildren();
    pageGrid.replaceChildren();
    contactList.replaceChildren();

    for (const b of BRAND_CATALOG) {
      const count = state.allProducts.filter((p) => p.brandLine === b.name).length;

      // Full Brands Page Card
      const card = el("article", "brand-dir-card glass-panel");
      const top = el("div");
      top.appendChild(el("span", "brand-chip", `${count} styles in store`));
      top.appendChild(el("h3", "", b.name));
      top.appendChild(el("p", "muted-sub", b.tagline));
      top.appendChild(el("p", "", b.description));

      const actions = el("div", "brand-dir-actions");
      const shopBtn = el("button", "btn-espresso btn-sm", `Shop ${b.name}`);
      shopBtn.type = "button";
      shopBtn.addEventListener("click", () => {
        setBrandFilter(b.name);
        navigateTo("/products");
      });
      actions.append(shopBtn, externalLink(b.url, `Official: ${b.siteLabel} ↗`));
      card.append(top, actions);
      pageGrid.appendChild(card);

      // Compact Home Card
      const hCard = el("article", "brand-dir-card glass-panel");
      const hTop = el("div");
      hTop.appendChild(el("h3", "", b.name));
      hTop.appendChild(el("p", "", b.tagline));
      const hActions = el("div", "brand-dir-actions");
      const hShopBtn = el("button", "btn-camel btn-sm", `${count} Pieces`);
      hShopBtn.type = "button";
      hShopBtn.addEventListener("click", () => {
        setBrandFilter(b.name);
        navigateTo("/products");
      });
      hActions.append(hShopBtn, externalLink(b.url, `${b.siteLabel} ↗`));
      hCard.append(hTop, hActions);
      homeGrid.appendChild(hCard);

      // Contact Page Partner URLs
      contactList.appendChild(externalLink(b.url, `${b.name} — ${b.url} ↗`));
    }
  }

  function renderGenZFlipkartSections() {
    const shortcutsEl = document.getElementById("genzShortcutsRow");
    if (shortcutsEl) {
      shortcutsEl.replaceChildren();
      for (const item of GENZ_SHORTCUTS) {
        if (item.externalUrl) {
          const link = el("a", "fk-shortcut-tile");
          link.href = item.externalUrl;
          link.target = "_blank";
          link.rel = "noopener noreferrer";
          const imgWrap = el("div", "fk-shortcut-img");
          imgWrap.appendChild(buildProductMedia({ name: item.label, imageUrl: item.imageUrl }, 74));
          link.append(imgWrap, el("span", "fk-shortcut-tag", item.tag), el("strong", "", item.label));
          attachCard3dTilt(link);
          shortcutsEl.appendChild(link);
        } else {
          const btn = el("button", "fk-shortcut-tile");
          btn.type = "button";
          const imgWrap = el("div", "fk-shortcut-img");
          imgWrap.appendChild(buildProductMedia({ name: item.label, imageUrl: item.imageUrl }, 74));
          btn.append(imgWrap, el("span", "fk-shortcut-tag", item.tag), el("strong", "", item.label));
          btn.addEventListener("click", () => {
            state.selectedBrand = item.brand || "All";
            state.selectedCategory = item.category || "All";
            document.querySelectorAll(".brand-pill").forEach((p) => {
              const active = p.dataset.brand === state.selectedBrand;
              p.classList.toggle("is-active", active);
              p.setAttribute("aria-pressed", active ? "true" : "false");
            });
            document.querySelectorAll(".cat-pill").forEach((p) => {
              const active = p.dataset.category === state.selectedCategory;
              p.classList.toggle("is-active", active);
              p.setAttribute("aria-pressed", active ? "true" : "false");
            });
            loadProducts().catch((e) => showToast(e.message, true));
            navigateTo("/products");
          });
          attachCard3dTilt(btn);
          shortcutsEl.appendChild(btn);
        }
      }
    }

    const binderEl = document.getElementById("genzTrendBinderGrid");
    if (binderEl) {
      binderEl.replaceChildren();
      for (const t of GENZ_TREND_CARDS) {
        const card = el("button", "fk-binder-card glass-panel");
        card.type = "button";
        const rings = el("div", "fk-binder-rings");
        rings.setAttribute("aria-hidden", "true");
        rings.append(el("span"), el("span"), el("span"), el("span"));
        const media = el("div", "fk-binder-media");
        media.appendChild(buildProductMedia({ name: t.title, imageUrl: t.imageUrl }, 150));
        card.append(
          rings,
          media,
          el("span", "fk-off-ribbon", t.offer),
          el("h3", "", t.title),
          el("p", "muted-sub", t.note)
        );
        card.addEventListener("click", () => {
          const found = state.allProducts.find((p) => p.slug === t.slug);
          if (found) {
            openProductModal(found);
          } else {
            navigateTo(`/product/${t.slug}`);
          }
        });
        attachCard3dTilt(card);
        binderEl.appendChild(card);
      }
    }

    const stealsEl = document.getElementById("priceStealsGrid");
    if (stealsEl) {
      stealsEl.replaceChildren();
      for (const tier of PRICE_STEAL_TIERS) {
        const card = el("button", "fk-steal-card glass-panel");
        card.type = "button";
        card.append(
          el("span", "cat-chip", tier.badge),
          el("strong", "fk-steal-price", tier.label),
          el("span", "muted-sub", tier.sub)
        );
        card.addEventListener("click", () => {
          state.selectedBrand = "All";
          state.selectedCategory = "All";
          state.maxPriceRupees = tier.maxRupees;
          document.getElementById("maxPriceRange").value = String(tier.maxRupees);
          document.getElementById("maxPriceLabel").textContent = formatMoney(tier.maxRupees * 100);
          loadProducts().catch((e) => showToast(e.message, true));
          navigateTo("/products");
        });
        attachCard3dTilt(card);
        stealsEl.appendChild(card);
      }
    }
  }

  function renderBlogGrids() {
    for (const id of ["homeBlogGrid", "blogPageGrid"]) {
      const grid = document.getElementById(id);
      grid.replaceChildren();
      for (const post of BLOG_POSTS) {
        const card = el("article", "blog-card glass-panel");
        card.appendChild(el("span", "cat-chip", post.tag));
        card.appendChild(el("h3", "", post.title));
        card.appendChild(el("p", "drawer-sub", post.meta));
        card.appendChild(el("p", "", post.body));
        grid.appendChild(card);
      }
    }
  }

  function renderFaqList() {
    const list = document.getElementById("faqList");
    list.replaceChildren();
    FAQ_ITEMS.forEach((item, idx) => {
      const details = el("details", "faq-item glass-panel");
      if (idx === 0) details.open = true;
      details.appendChild(el("summary", "", item.q));
      details.appendChild(el("p", "", item.a));
      list.appendChild(details);
    });
  }

  function renderShowcaseColumns() {
    const groups = {
      trending: document.getElementById("trendingColumn"),
      recent: document.getElementById("recentColumn"),
      featured: document.getElementById("featuredColumn"),
    };
    for (const [key, container] of Object.entries(groups)) {
      container.replaceChildren();
      for (const product of state.allProducts.filter((p) => p.sectionTag === key).slice(0, 4)) {
        const row = el("button", "mini-product-row");
        row.type = "button";
        const thumb = el("div", "mini-thumb");
        thumb.appendChild(buildProductMedia(product, 42));
        const info = el("div");
        info.appendChild(el("div", "mini-title", product.name));
        const priceRow = el("div", "mini-price-row");
        priceRow.appendChild(el("strong", "card-price", formatMoney(product.priceCents)));
        if (product.mrpCents) priceRow.appendChild(el("span", "mrp-price", formatMoney(product.mrpCents)));
        info.appendChild(priceRow);
        row.append(thumb, info);
        row.addEventListener("click", () => navigateTo(`/product/${product.slug}`));
        container.appendChild(row);
      }
    }

    const homeFeatured = document.getElementById("homeFeaturedGrid");
    homeFeatured.replaceChildren();
    for (const p of state.allProducts.filter((item) => item.featured).slice(0, 4)) {
      homeFeatured.appendChild(createProductCard(p));
    }
    const countLink = document.getElementById("homeFeaturedCountLink");
    if (countLink && state.allProducts.length > 0) {
      countLink.textContent = `View All ${state.allProducts.length} Pieces →`;
    }

    const doomsdayGrid = document.getElementById("doomsdayDropGrid");
    if (doomsdayGrid) {
      doomsdayGrid.replaceChildren();
      const streetDrops = state.allProducts.filter(
        (p) => p.category === "T-Shirts & Streetwear" || p.category === "Jackets & Sweatshirts"
      );
      const curatedOrder = [
        "doomsday-oversized-drop-tee",
        "doomsday-quilted-puffer-jacket",
        "wrogn-acidwash-street-tee",
        "puma-varsity-street-bomber",
      ];
      const picks = curatedOrder
        .map((s) => streetDrops.find((p) => p.slug === s))
        .filter(Boolean);
      const fallbackPicks = picks.length > 0 ? picks : streetDrops.slice(0, 4);
      for (const p of fallbackPicks) {
        doomsdayGrid.appendChild(createProductCard(p));
      }
    }

    function createSpotlightCard(item, starSymbol, fallbackAlt) {
      const found = state.allProducts.find((p) => p.slug === item.slug);
      const card = el("button", `shoe-brand-card ${item.theme}`);
      card.type = "button";
      card.setAttribute("aria-label", `Inspect ${item.brandMark} ${item.offer}`);

      const stage = el("div", "shoe-brand-stage");
      const img = el("img", "shoe-brand-photo women-brand-photo");
      img.src = item.imageUrl;
      img.alt = `${item.brandMark} ${fallbackAlt}`;
      img.loading = "lazy";

      const pill = el("span", "shoe-brand-pill", item.brandMark);
      pill.style.color = item.accentColor;

      if (starSymbol) {
        const accent = el("span", "shoe-leaf-accent");
        accent.setAttribute("aria-hidden", "true");
        accent.textContent = starSymbol;
        stage.append(img, pill, accent);
      } else {
        stage.append(img, pill);
      }

      const caption = el("span", "shoe-brand-offer", item.offer);
      card.append(stage, caption);

      const sizesList = found && Array.isArray(found.sizes) ? found.sizes : [];
      if (sizesList.length > 0) {
        const sizesRow = el("div", "shoe-brand-sizes");
        for (const sz of sizesList.slice(0, 6)) {
          sizesRow.appendChild(el("span", "mini-size-chip", sz));
        }
        card.appendChild(sizesRow);
      }

      card.addEventListener("click", () => {
        if (found) {
          openProductModal(found);
        } else {
          navigateTo(`/product/${item.slug}`);
        }
      });
      return card;
    }

    const shoesGrid = document.getElementById("shoesBrandGrid");
    if (shoesGrid) {
      shoesGrid.replaceChildren();
      for (const sb of SHOE_BRAND_SPOTLIGHT) {
        shoesGrid.appendChild(createSpotlightCard(sb, "🌿", "Sports Shoes"));
      }
    }

    const womenGrid = document.getElementById("womenBrandGrid");
    if (womenGrid) {
      womenGrid.replaceChildren();
      const filteredWomen = activeWomenGroup === "All"
        ? WOMEN_FASHION_SPOTLIGHT
        : WOMEN_FASHION_SPOTLIGHT.filter((w) => w.group === activeWomenGroup);
      for (const wb of filteredWomen) {
        womenGrid.appendChild(createSpotlightCard(wb, "✦", wb.group));
      }
    }

    const menWatchesGrid = document.getElementById("menWatchesBrandGrid");
    if (menWatchesGrid) {
      menWatchesGrid.replaceChildren();
      const filteredMen = activeMenGroup === "All"
        ? MEN_WATCH_SPOTLIGHT
        : MEN_WATCH_SPOTLIGHT.filter((m) => m.group === activeMenGroup);
      for (const mb of filteredMen) {
        menWatchesGrid.appendChild(createSpotlightCard(mb, mb.group === "Sports Watches" ? "⏱" : "★", mb.group));
      }
    }
  }

  function renderTrendingPage() {
    const grid = document.getElementById("trendingPageGrid");
    grid.replaceChildren();
    const list = state.allProducts.filter((p) => p.sectionTag === state.trendingSection);
    for (const p of list) {
      grid.appendChild(createProductCard(p));
    }
  }

  async function renderProductDetailPage(slug) {
    const box = document.getElementById("productDetailContainer");
    const relGrid = document.getElementById("relatedProductsGrid");
    box.replaceChildren(el("p", "drawer-sub", "Loading product details..."));
    relGrid.replaceChildren();

    try {
      const data = await apiRequest(`/api/clothes/${encodeURIComponent(slug)}`);
      const product = data.cloth || data.product;
      const brandInfo = BRAND_URL_MAP.get(product.brandLine);
      let chosenSize = state.selectedSizes.get(product.id) || product.sizes[0] || "M";

      box.replaceChildren();
      const crumb = el("div", "detail-breadcrumb");
      const homeA = el("a", "", "Home");
      homeA.href = "#/";
      const shopA = el("a", "", product.category);
      shopA.href = "#/products";
      crumb.append(homeA, el("span", "", "/"), shopA, el("span", "", `/ ${product.name}`));
      box.appendChild(crumb);

      const layout = el("div", "modal-product-layout");
      const stage = el("div", "modal-garment-stage");
      stage.appendChild(buildProductMedia(product, 240));

      const info = el("div", "modal-product-info");
      const row = el("div", "modal-eyebrow-row");
      row.append(el("span", "brand-chip", product.brandLine), el("span", "cat-chip", product.category));
      if (brandInfo) row.appendChild(externalLink(brandInfo.url, `Visit ${brandInfo.siteLabel} ↗`));

      const ratingLine = el("div", "rating-row");
      ratingLine.append(
        el("span", "rating-pill", `${(product.rating || 4.5).toFixed(1)} ★`),
        el("span", "reviews-count", `${Number(product.reviewsCount || 120).toLocaleString("en-IN")} verified ratings`)
      );

      const priceRow = el("div", "modal-price-row");
      priceRow.appendChild(el("strong", "modal-price", formatMoney(product.priceCents)));
      if (product.mrpCents) priceRow.appendChild(el("span", "mrp-price", formatMoney(product.mrpCents)));
      if (product.discountPct > 0) priceRow.appendChild(el("span", "discount-pct", `${product.discountPct}% off`));
      priceRow.appendChild(el("span", "stock-pill", product.stock > 0 ? `${product.stock} in stock` : "Out of stock"));

      const trustRow = el("div", "trust-badges-row");
      trustRow.append(
        el("span", "trust-badge-chip", product.priceCents >= 150000 ? "✓ Free Express Delivery" : "✓ Fast Delivery (Rs.99)"),
        el("span", "trust-badge-chip", "✓ Cash on Delivery"),
        el("span", "trust-badge-chip", "✓ 7-Day Easy Exchange")
      );

      const colorRow = el("div", "modal-color-row");
      const dot = el("span", "color-swatch");
      dot.style.backgroundColor = product.colorHex;
      colorRow.append(dot, el("span", "", `Shade: ${product.colorName}`));

      const sizeBlock = el("div", "modal-size-block");
      sizeBlock.appendChild(el("span", "field-label", "Select Size"));
      const sizePills = el("div", "size-pills");
      for (const sz of product.sizes) {
        const btn = el("button", sz === chosenSize ? "size-pill is-selected" : "size-pill", sz);
        btn.type = "button";
        btn.setAttribute("aria-pressed", sz === chosenSize ? "true" : "false");
        btn.addEventListener("click", () => {
          chosenSize = sz;
          state.selectedSizes.set(product.id, sz);
          for (const sib of sizePills.children) {
            const act = sib.textContent === sz;
            sib.classList.toggle("is-selected", act);
            sib.setAttribute("aria-pressed", act ? "true" : "false");
          }
        });
        sizePills.appendChild(btn);
      }
      sizeBlock.appendChild(sizePills);

      let detailQty = 1;
      const qtyBlock = el("div", "modal-size-block");
      qtyBlock.appendChild(el("span", "field-label", "Quantity"));
      const qtyRow = el("div", "qty-controls");
      const qtyValEl = el("span", "qty-readout", "1");
      const decQ = el("button", "qty-btn", "−");
      decQ.type = "button";
      decQ.addEventListener("click", () => {
        detailQty = Math.max(1, detailQty - 1);
        qtyValEl.textContent = String(detailQty);
      });
      const incQ = el("button", "qty-btn", "+");
      incQ.type = "button";
      incQ.addEventListener("click", () => {
        detailQty = Math.min(Math.max(1, product.stock), 20, detailQty + 1);
        qtyValEl.textContent = String(detailQty);
      });
      qtyRow.append(decQ, qtyValEl, incQ);
      qtyBlock.appendChild(qtyRow);

      const ctaPair = el("div", "modal-cta-pair");
      const addBtn = el("button", "btn-espresso btn-lg", product.stock > 0 ? "Add to Cart" : "Out of Stock");
      addBtn.type = "button";
      addBtn.disabled = product.stock <= 0;
      addBtn.addEventListener("click", () => addToCart(product.id, chosenSize, detailQty));

      const buyBtn = el("button", "btn-camel btn-lg", `Buy at ${formatMoney(product.priceCents)}`);
      buyBtn.type = "button";
      buyBtn.disabled = product.stock <= 0;
      buyBtn.addEventListener("click", () => buyNowProduct(product.id, chosenSize, detailQty));
      ctaPair.append(addBtn, buyBtn);

      info.append(
        row,
        el("h1", "", product.name),
        el("p", "modal-tagline", product.tagline),
        ratingLine,
        priceRow,
        trustRow,
        el("p", "modal-desc", product.description),
        colorRow,
        sizeBlock,
        qtyBlock,
        ctaPair
      );
      layout.append(stage, info);
      box.appendChild(layout);
      box.appendChild(buildRichDetailsSection(product));

      const related = Array.isArray(data.related) && data.related.length > 0
        ? data.related
        : state.allProducts
            .filter((p) => p.id !== product.id && (p.brandLine === product.brandLine || p.category === product.category))
            .slice(0, 4);
      for (const rel of related) relGrid.appendChild(createProductCard(rel));
    } catch (err) {
      box.replaceChildren(el("p", "form-error", err.message));
    }
  }

  function updateHeroPreview() {
    const stage = document.getElementById("heroGarmentPreview");
    const item = state.allProducts[0] || state.products[0];
    if (!stage || !item) return;
    stage.replaceChildren(buildProductMedia(item, 182));
    document.getElementById("heroPreviewBrand").textContent = item.brandLine;
    document.getElementById("heroPreviewTitle").textContent = item.name;
    document.getElementById("heroPreviewSub").textContent = `${item.category} · ${item.colorName}`;
    document.getElementById("heroPreviewPrice").textContent = formatMoney(item.priceCents);
  }

  function collapseFilterDrawer() {
    const drawer = document.getElementById("filterPillsDrawer");
    const btn = document.getElementById("toggleFilterDrawerBtn");
    if (drawer && !drawer.classList.contains("is-hidden")) {
      drawer.classList.add("is-hidden");
    }
    if (btn) {
      btn.setAttribute("aria-expanded", "false");
      btn.textContent = "Browse Pills ▾";
    }
  }

  function setCategoryFilter(category) {
    state.selectedCategory = category;
    document.querySelectorAll(".cat-pill").forEach((p) => {
      const active = p.dataset.category === category;
      p.classList.toggle("is-active", active);
      p.setAttribute("aria-pressed", active ? "true" : "false");
    });
    const catSelect = document.getElementById("filterCategorySelect");
    if (catSelect) catSelect.value = category;
    collapseFilterDrawer();
    loadProducts().catch((e) => showToast(e.message, true));
  }

  function setBrandFilter(brand) {
    state.selectedBrand = brand;
    document.querySelectorAll(".brand-pill").forEach((p) => {
      const active = p.dataset.brand === brand;
      p.classList.toggle("is-active", active);
      p.setAttribute("aria-pressed", active ? "true" : "false");
    });
    const brandSelect = document.getElementById("filterBrandSelect");
    if (brandSelect) brandSelect.value = brand;
    collapseFilterDrawer();
    loadProducts().catch((e) => showToast(e.message, true));
  }

  async function loadProducts() {
    const params = new URLSearchParams();
    if (state.selectedCategory !== "All") params.set("category", state.selectedCategory);
    if (state.selectedBrand !== "All") params.set("brand", state.selectedBrand);
    if (state.searchQuery.trim()) params.set("q", state.searchQuery.trim());
    if (state.featuredOnly) params.set("featured", "1");
    if (state.maxPriceRupees < 2000) params.set("maxPrice", String(state.maxPriceRupees * 100));
    params.set("sort", state.sortBy);

    const data = await apiRequest(`/api/clothes?${params.toString()}`);
    state.products = data.clothes || data.products || [];
    if (
      state.allProducts.length === 0 &&
      state.selectedCategory === "All" &&
      state.selectedBrand === "All" &&
      !state.searchQuery.trim() &&
      !state.featuredOnly &&
      state.maxPriceRupees >= 2000
    ) {
      state.allProducts = state.products.slice();
      renderBrandsSections();
      renderShowcaseColumns();
      renderRunwayStage();
      renderClothingRail();
      renderGenZFlipkartSections();
      if (state.route === "/trending") renderTrendingPage();
    }
    renderProducts();
    updateHeroPreview();
  }

  function renderProducts() {
    const grid = document.getElementById("productGrid");
    const emptyState = document.getElementById("emptyState");
    const meta = document.getElementById("resultsMeta");
    const readout = document.getElementById("activeFilterReadout");

    grid.replaceChildren();
    meta.textContent = `${state.products.length} ${state.products.length === 1 ? "item" : "items"}`;
    readout.textContent = `${state.selectedCategory === "All" ? "All Categories" : state.selectedCategory} · ${state.selectedBrand === "All" ? "All Brands" : state.selectedBrand}`;

    if (state.products.length === 0) {
      emptyState.classList.remove("is-hidden");
      return;
    }
    emptyState.classList.add("is-hidden");
    for (const product of state.products) {
      grid.appendChild(createProductCard(product));
    }
  }

  function toggleWishlist(productId) {
    if (state.wishlist.has(productId)) {
      state.wishlist.delete(productId);
      showToast("Removed from Wishlist");
    } else {
      state.wishlist.add(productId);
      showToast("Saved to Wishlist");
    }
    document.getElementById("wishlistCountBadge").textContent = String(state.wishlist.size);
    renderProducts();
  }

  function toggleCompare(productId) {
    if (state.compare.has(productId)) {
      state.compare.delete(productId);
      showToast("Removed from Compare");
    } else if (state.compare.size >= 4) {
      showToast("Compare up to 4 garments at a time", true);
      return;
    } else {
      state.compare.add(productId);
      showToast("Added to Compare");
    }
    document.getElementById("compareCountBadge").textContent = String(state.compare.size);
    renderProducts();
  }

  function openListModal(mode) {
    const title = document.getElementById("listModalTitle");
    const body = document.getElementById("listModalBody");
    body.replaceChildren();
    const ids = mode === "wishlist" ? state.wishlist : state.compare;
    title.textContent = mode === "wishlist" ? `Your Wishlist (${ids.size})` : `Compare Garments (${ids.size})`;

    const items = state.allProducts.filter((p) => ids.has(p.id));
    if (items.length === 0) {
      body.appendChild(el("p", "drawer-sub", `No items in ${mode} yet.`));
    } else {
      for (const p of items) {
        const row = el("div", "order-card");
        const top = el("div", "order-card-top");
        top.append(el("span", "", `${p.brandLine} — ${p.name}`), el("span", "", formatMoney(p.priceCents)));
        row.append(top, el("div", "drawer-sub", `${p.category} · ${p.colorName} · ${p.tagline}`));
        const btn = el("button", "btn-espresso btn-sm", "View Product");
        btn.type = "button";
        btn.addEventListener("click", () => {
          document.getElementById("listModalBackdrop").classList.add("is-hidden");
        document.getElementById("outfitModalBackdrop").classList.add("is-hidden");
          navigateTo(`/product/${p.slug}`);
        });
        row.appendChild(btn);
        body.appendChild(row);
      }
    }
    document.getElementById("listModalBackdrop").classList.remove("is-hidden");
  }

  function openProductModal(product) {
    collapseFilterDrawer();
    state.activeModalProduct = product;
    state.activeModalSize = state.selectedSizes.get(product.id) || product.sizes[0] || "M";
    state.activeModalQty = 1;
    document.getElementById("modalQtyValue").textContent = "1";

    document.getElementById("modalGarmentStage").replaceChildren(
      buildProductMedia(product, 210)
    );
    document.getElementById("modalProductBrand").textContent = product.brandLine;
    document.getElementById("modalProductCategory").textContent = product.category;
    document.getElementById("modalProductTitle").textContent = product.name;
    document.getElementById("modalProductTagline").textContent = product.tagline;
    document.getElementById("modalProductPrice").textContent = formatMoney(product.priceCents);
    document.getElementById("modalProductMrp").textContent = product.mrpCents ? formatMoney(product.mrpCents) : "";
    document.getElementById("modalProductStock").textContent =
      product.stock > 0 ? `${product.stock} available` : "Out of stock";
    document.getElementById("modalProductDesc").textContent = product.description;
    document.getElementById("modalFullPageLink").href = `#/product/${product.slug}`;

    document.getElementById("modalColorDot").style.backgroundColor = product.colorHex;
    document.getElementById("modalColorName").textContent = product.colorName;

    const sizeWrap = document.getElementById("modalSizeButtons");
    sizeWrap.replaceChildren();
    for (const size of product.sizes) {
      const btn = el("button", size === state.activeModalSize ? "size-pill is-selected" : "size-pill", size);
      btn.type = "button";
      btn.setAttribute("aria-pressed", size === state.activeModalSize ? "true" : "false");
      btn.addEventListener("click", () => {
        state.activeModalSize = size;
        state.selectedSizes.set(product.id, size);
        for (const sibling of sizeWrap.children) {
          const active = sibling.textContent === size;
          sibling.classList.toggle("is-selected", active);
          sibling.setAttribute("aria-pressed", active ? "true" : "false");
        }
      });
      sizeWrap.appendChild(btn);
    }

    const addBtn = document.getElementById("modalAddToBagBtn");
    addBtn.disabled = product.stock <= 0;
    addBtn.textContent = product.stock > 0 ? "Add to Cart" : "Out of Stock";

    const buyBtn = document.getElementById("modalBuyNowBtn");
    buyBtn.disabled = product.stock <= 0;
    buyBtn.textContent = `Buy at ${formatMoney(product.priceCents)}`;

    const richHost = document.getElementById("modalRichDetailsHost");
    if (richHost) {
      richHost.replaceChildren(buildRichDetailsSection(product));
    }

    document.getElementById("productModalBackdrop").classList.remove("is-hidden");
  }

  function buildRichDetailsSection(product) {
    const specs = product.specs || {};
    const generalRows = Array.isArray(specs.general) ? specs.general : [];
    const extraRows = Array.isArray(specs.extra) ? specs.extra : [];
    const highlights = Array.isArray(specs.highlights) ? specs.highlights : [product.tagline, product.description];
    const mfg = product.manufacturer || {};

    const stack = el("div", "sp-details-stack");

    // 1. Product highlights accordion
    const hlDetails = el("details", "sp-acc-card glass-panel");
    const hlSummary = el("summary", "sp-acc-summary");
    const hlTitle = el("div");
    hlTitle.append(
      el("strong", "sp-acc-heading", "Product highlights"),
      el("span", "sp-acc-sub", "Key features, specifications and more")
    );
    hlSummary.append(hlTitle, el("span", "sp-acc-chevron", "⌄"));
    const hlBody = el("div", "sp-acc-body");
    const hlList = el("ul", "sp-highlights-list");
    for (const point of highlights) {
      hlList.appendChild(el("li", "", point));
    }
    hlBody.appendChild(hlList);
    hlDetails.append(hlSummary, hlBody);

    // 2. All details accordion (Showcase | Specifications | Manufacturer info)
    const allDetails = el("details", "sp-acc-card glass-panel");
    allDetails.open = true;
    const allSummary = el("summary", "sp-acc-summary");
    const allTitle = el("div");
    allTitle.appendChild(el("strong", "sp-acc-heading", "All details"));
    allSummary.append(allTitle, el("span", "sp-acc-chevron", "⌄"));

    const allBody = el("div", "sp-acc-body");
    const tabsBar = el("div", "sp-detail-tabs");
    tabsBar.setAttribute("role", "tablist");

    const tabNames = [
      { id: "showcase", label: "Showcase" },
      { id: "specifications", label: "Specifications" },
      { id: "manufacturer", label: "Manufacturer info" },
    ];

    const panelShowcase = el("div", "sp-tab-panel is-hidden");
    panelShowcase.append(
      el("h4", "sp-section-label", "Authentic Design & Craft"),
      el("p", "modal-desc", `${product.tagline} — ${product.description}`)
    );
    const scList = el("ul", "sp-highlights-list");
    for (const pt of highlights) scList.appendChild(el("li", "", pt));
    panelShowcase.appendChild(scList);

    const panelSpecs = el("div", "sp-tab-panel");
    panelSpecs.appendChild(el("h4", "sp-section-label", "General"));
    const specGrid = el("div", "sp-spec-grid");
    for (const row of generalRows) {
      const cell = el("div", "sp-spec-cell");
      cell.append(
        el("span", "sp-spec-label", row.label),
        el("strong", "sp-spec-value", row.value)
      );
      specGrid.appendChild(cell);
    }
    panelSpecs.appendChild(specGrid);

    if (extraRows.length > 0) {
      const extraGrid = el("div", "sp-spec-grid sp-spec-extra is-hidden");
      for (const row of extraRows) {
        const cell = el("div", "sp-spec-cell");
        cell.append(
          el("span", "sp-spec-label", row.label),
          el("strong", "sp-spec-value", row.value)
        );
        extraGrid.appendChild(cell);
      }
      const seeMoreBtn = el("button", "sp-see-more-btn", "See more ⌄");
      seeMoreBtn.type = "button";
      seeMoreBtn.addEventListener("click", () => {
        const isCollapsed = extraGrid.classList.toggle("is-hidden");
        seeMoreBtn.textContent = isCollapsed ? "See more ⌄" : "See less ⌃";
      });
      panelSpecs.append(extraGrid, seeMoreBtn);
    }

    const panelMfg = el("div", "sp-tab-panel is-hidden");
    panelMfg.appendChild(el("h4", "sp-section-label", "Verified Manufacturer & Seller Details"));
    const mfgGrid = el("div", "sp-spec-grid");
    const mfgEntries = [
      { label: "Brand", value: mfg.brand || product.brandLine },
      { label: "Manufactured / Marketed By", value: mfg.legalEntity || "Nextinca Solutions" },
      { label: "Registered / Corporate Office", value: mfg.address || "Electronic City, Bengaluru, India" },
      { label: "Country of Origin", value: mfg.countryOfOrigin || "India" },
      { label: "Customer Care", value: mfg.customerCare || "Style Points Support · +91 9347910938" },
      { label: "Category", value: product.category },
    ];
    for (const entry of mfgEntries) {
      const cell = el("div", "sp-spec-cell");
      cell.append(
        el("span", "sp-spec-label", entry.label),
        el("strong", "sp-spec-value", entry.value)
      );
      mfgGrid.appendChild(cell);
    }
    panelMfg.appendChild(mfgGrid);
    if (mfg.officialUrl) {
      const mfgLinkWrap = el("div", "sp-mfg-link-row");
      mfgLinkWrap.appendChild(externalLink(mfg.officialUrl, `Verify Official ${product.brandLine} Site ↗`));
      panelMfg.appendChild(mfgLinkWrap);
    }

    const panels = {
      showcase: panelShowcase,
      specifications: panelSpecs,
      manufacturer: panelMfg,
    };

    for (const t of tabNames) {
      const isDefault = t.id === "specifications";
      const tBtn = el("button", isDefault ? "sp-detail-tab is-active" : "sp-detail-tab", t.label);
      tBtn.type = "button";
      tBtn.setAttribute("role", "tab");
      tBtn.setAttribute("aria-selected", isDefault ? "true" : "false");
      tBtn.addEventListener("click", () => {
        for (const sib of tabsBar.children) {
          sib.classList.remove("is-active");
          sib.setAttribute("aria-selected", "false");
        }
        tBtn.classList.add("is-active");
        tBtn.setAttribute("aria-selected", "true");
        for (const [key, pNode] of Object.entries(panels)) {
          pNode.classList.toggle("is-hidden", key !== t.id);
        }
      });
      tabsBar.appendChild(tBtn);
    }

    allBody.append(tabsBar, panelShowcase, panelSpecs, panelMfg);
    allDetails.append(allSummary, allBody);

    // 3. Ratings and reviews accordion
    const revDetails = el("details", "sp-acc-card glass-panel");
    const revSummary = el("summary", "sp-acc-summary");
    const revTitle = el("div");
    revTitle.append(
      el("strong", "sp-acc-heading", "Ratings and reviews"),
      el("span", "sp-acc-sub", `${(product.rating || 4.6).toFixed(1)} ★ · ${Number(product.reviewsCount || 120).toLocaleString("en-IN")} verified buyers`)
    );
    revSummary.append(revTitle, el("span", "sp-acc-chevron", "⌄"));
    const revBody = el("div", "sp-acc-body");
    const ratingVal = product.rating || 4.6;
    const revWrap = el("div", "sp-rating-summary-box");
    revWrap.append(
      el("div", "sp-rating-score", `${ratingVal.toFixed(1)} ★`),
      el("div", "sp-rating-caption", `Verified average across ${Number(product.reviewsCount || 120).toLocaleString("en-IN")} Style Points orders`)
    );
    revBody.appendChild(revWrap);
    revDetails.append(revSummary, revBody);

    stack.append(hlDetails, allDetails, revDetails);
    return stack;
  }

  function closeProductModal() {
    document.getElementById("productModalBackdrop").classList.add("is-hidden");
    state.activeModalProduct = null;
    state.modalSpinning = false;
    document.getElementById("modalGarmentStage").classList.remove("is-spinning");
    document.getElementById("modalSpin3dBtn").setAttribute("aria-pressed", "false");
  }

  function stepModalProduct(delta) {
    if (!state.activeModalProduct || state.allProducts.length === 0) return;
    const list = state.products.length > 0 ? state.products : state.allProducts;
    const idx = list.findIndex((p) => p.id === state.activeModalProduct.id);
    const nextIdx = (idx + delta + list.length) % list.length;
    openProductModal(list[nextIdx]);
  }

  /* ==================== REEL SHOWROOM: CURTAIN, 3D RUNWAY, RAIL & OUTFIT BUILDER ==================== */
  function dismissCurtain() {
    const overlay = document.getElementById("curtainOverlay");
    if (!overlay) return;
    overlay.classList.add("is-parting");
    window.setTimeout(() => {
      overlay.classList.add("is-hidden");
    }, 1150);
  }

  function playCurtainReveal(forceReplay = false) {
    const overlay = document.getElementById("curtainOverlay");
    if (!overlay) return;
    const reduced = window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches;
    if (reduced && !forceReplay) {
      overlay.classList.add("is-hidden");
      return;
    }
    if (!forceReplay && window.sessionStorage.getItem("sp_curtain_seen") === "1") {
      overlay.classList.add("is-hidden");
      return;
    }
    window.sessionStorage.setItem("sp_curtain_seen", "1");
    overlay.classList.remove("is-hidden", "is-parting");
    window.setTimeout(dismissCurtain, 650);
  }

  function getRunwayLooks() {
    const featured = state.allProducts.filter((p) => p.featured);
    return (featured.length >= 8 ? featured : state.allProducts).slice(0, 8);
  }

  function renderRunwayStage() {
    const looks = getRunwayLooks();
    if (looks.length === 0) return;
    const idx = ((state.runwayIndex % looks.length) + looks.length) % looks.length;
    state.runwayIndex = idx;
    const product = looks[idx];

    document.getElementById("runwayLookCounter").textContent =
      `LOOK ${String(idx + 1).padStart(2, "0")} / ${String(looks.length).padStart(2, "0")}`;

    const mediaBox = document.getElementById("runwayStageMedia");
    mediaBox.style.transform = "";
    mediaBox.replaceChildren(buildProductMedia(product, 240));

    document.getElementById("runwayItemBrand").textContent = product.brandLine;
    document.getElementById("runwayItemName").textContent = product.name;
    document.getElementById("runwayItemPrice").textContent = formatMoney(product.priceCents);
    document.getElementById("runwayItemMrp").textContent = product.mrpCents ? formatMoney(product.mrpCents) : "";

    const sizesWrap = document.getElementById("runwaySizePills");
    sizesWrap.replaceChildren();
    state.runwaySize = state.selectedSizes.get(product.id) || product.sizes[0] || "M";
    for (const sz of product.sizes) {
      const btn = el("button", sz === state.runwaySize ? "size-pill is-selected" : "size-pill", sz);
      btn.type = "button";
      btn.setAttribute("aria-pressed", sz === state.runwaySize ? "true" : "false");
      btn.addEventListener("click", () => {
        state.runwaySize = sz;
        state.selectedSizes.set(product.id, sz);
        for (const sib of sizesWrap.children) {
          const active = sib.textContent === sz;
          sib.classList.toggle("is-selected", active);
          sib.setAttribute("aria-pressed", active ? "true" : "false");
        }
      });
      sizesWrap.appendChild(btn);
    }
  }

  function renderClothingRail() {
    const track = document.getElementById("clothingRailTrack");
    if (!track) return;
    track.replaceChildren();
    const railItems = state.allProducts.slice(0, 16);
    document.getElementById("railCountBadge").textContent = `${railItems.length} Hanging`;

    for (const product of railItems) {
      const hanger = el("button", "rail-hanger-card");
      hanger.type = "button";
      hanger.setAttribute("aria-label", `Inspect ${product.name} on clothing rail`);
      hanger.appendChild(el("span", "hanger-hook"));
      hanger.appendChild(el("span", "hanger-bar"));

      const box = el("div", "hanger-garment-box");
      const thumb = el("div", "hanger-thumb");
      thumb.appendChild(buildProductMedia(product, 140));
      box.appendChild(thumb);
      box.appendChild(el("span", "brand-chip", product.brandLine));
      box.appendChild(el("strong", "mini-title", product.name));
      box.appendChild(el("span", "card-price", formatMoney(product.priceCents)));

      hanger.appendChild(box);
      hanger.addEventListener("click", () => openProductModal(product));
      track.appendChild(hanger);
    }
  }

  function getOutfitPools() {
    const tops = state.allProducts.filter((p) =>
      ["Women Ethnic", "Women Western", "Men Formal & Casual", "Men Traditional"].includes(p.category)
    );
    const bottoms = state.allProducts.filter((p) =>
      ["Denim & Bottoms", "Active & Inners"].includes(p.category)
    );
    const acc = state.allProducts.filter((p) => p.category === "Accessories");
    return {
      top: tops.length ? tops : state.allProducts,
      bottom: bottoms.length ? bottoms : state.allProducts,
      acc: acc.length ? acc : state.allProducts,
    };
  }

  function renderOutfitBuilder() {
    const pools = getOutfitPools();
    const topItem = pools.top[((state.outfitIndexes.top % pools.top.length) + pools.top.length) % pools.top.length];
    const bottomItem = pools.bottom[((state.outfitIndexes.bottom % pools.bottom.length) + pools.bottom.length) % pools.bottom.length];
    const accItem = pools.acc[((state.outfitIndexes.acc % pools.acc.length) + pools.acc.length) % pools.acc.length];

    if (!topItem || !bottomItem || !accItem) return;

    document.getElementById("outfitSlotTop").replaceChildren(buildProductMedia(topItem, 130));
    document.getElementById("outfitTopTitle").textContent = topItem.name;
    document.getElementById("outfitTopPrice").textContent = formatMoney(topItem.priceCents);

    document.getElementById("outfitSlotBottom").replaceChildren(buildProductMedia(bottomItem, 130));
    document.getElementById("outfitBottomTitle").textContent = bottomItem.name;
    document.getElementById("outfitBottomPrice").textContent = formatMoney(bottomItem.priceCents);

    document.getElementById("outfitSlotAcc").replaceChildren(buildProductMedia(accItem, 130));
    document.getElementById("outfitAccTitle").textContent = accItem.name;
    document.getElementById("outfitAccPrice").textContent = formatMoney(accItem.priceCents);

    const total = topItem.priceCents + bottomItem.priceCents + accItem.priceCents;
    document.getElementById("outfitTotalPrice").textContent = formatMoney(total);
  }

  function attachCard3dTilt() {
    // Standard stationary cards: dynamic pointer tilt disabled for crisp e-commerce stability
  }

  function attach3dDragTilt(viewportEl, innerSelector) {
    if (!viewportEl) return;
    let dragging = false;
    let startX = 0;
    let startY = 0;

    viewportEl.addEventListener("pointerdown", (ev) => {
      dragging = true;
      startX = ev.clientX;
      startY = ev.clientY;
    });
    window.addEventListener("pointermove", (ev) => {
      if (!dragging) return;
      const target = innerSelector ? viewportEl.querySelector(innerSelector) : viewportEl.firstElementChild;
      if (!target) return;
      const dx = Math.max(-28, Math.min(28, (ev.clientX - startX) * 0.25));
      const dy = Math.max(-16, Math.min(16, (startY - ev.clientY) * 0.15));
      target.style.transform = `rotateY(${dx}deg) rotateX(${dy}deg) scale(1.03)`;
    });
    window.addEventListener("pointerup", () => {
      if (!dragging) return;
      dragging = false;
      const target = innerSelector ? viewportEl.querySelector(innerSelector) : viewportEl.firstElementChild;
      if (target) target.style.transform = "";
    });
  }

  async function initSessionAndCart() {
    const authData = await apiRequest("/api/auth/me");
    state.user = authData.user || null;
    updateAccountButton();
    await refreshCart();
  }

  function updateAccountButton() {
    document.getElementById("accountBtnLabel").textContent =
      state.user ? (state.user.fullName.split(/\s+/)[0] || "Account") : "Account";
  }

  async function refreshCart() {
    state.cart = await apiRequest("/api/cart");
    renderCart();
  }

  async function addToCart(productId, size, quantity) {
    try {
      state.cart = await apiRequest("/api/cart/items", { method: "POST", body: { productId, size, quantity } });
      renderCart();
      showToast("Added to your Style Points cart");
      return true;
    } catch (err) {
      showToast(err.message, true);
      return false;
    }
  }

  function openCheckoutModal() {
    document.getElementById("cartDrawerBackdrop").classList.add("is-hidden");
    document.getElementById("checkoutFormSection").classList.remove("is-hidden");
    document.getElementById("orderSuccessSection").classList.add("is-hidden");
    document.getElementById("checkoutError").classList.add("is-hidden");

    const summary = document.getElementById("checkoutOrderSummary");
    if (summary) {
      summary.replaceChildren();
      for (const item of state.cart.items || []) {
        const line = el("div", "checkout-summary-row");
        line.append(
          el("span", "", `${item.quantity}× ${item.name} (${item.size})`),
          el("strong", "", formatMoney(item.lineTotalCents))
        );
        summary.appendChild(line);
      }
    }
    if (state.user) {
      document.getElementById("chkName").value = state.user.fullName;
      document.getElementById("chkEmail").value = state.user.email;
    }
    document.getElementById("checkoutModalBackdrop").classList.remove("is-hidden");
  }

  async function buyNowProduct(productId, size, quantity) {
    const ok = await addToCart(productId, size, quantity || 1);
    if (!ok) return;
    closeProductModal();
    document.getElementById("aiStylistModalBackdrop").classList.add("is-hidden");
    openCheckoutModal();
  }

  function renderAiStylistResult(data) {
    const panel = document.getElementById("aiStylistResult");
    const modeBadge = document.getElementById("aiStylistModeBadge");
    const replyEl = document.getElementById("aiStylistReply");
    const hintEl = document.getElementById("aiStylistHint");
    const grid = document.getElementById("aiStylistProducts");

    state.aiInteractionId = data.interactionId || null;
    modeBadge.textContent = data.mode === "gemini" ? `Gemini (${data.model || "gemini-helium"})` : "Catalog Smart Match";
    replyEl.textContent = data.reply || "";
    hintEl.textContent = data.followUpHint || "";
    grid.replaceChildren();

    for (const product of data.recommendations || []) {
      const card = el("article", "ai-rec-card");
      const thumb = el("div", "ai-rec-thumb");
      thumb.appendChild(buildProductMedia(product, 96));
      thumb.addEventListener("click", () => {
        document.getElementById("aiStylistModalBackdrop").classList.add("is-hidden");
        openProductModal(product);
      });

      const info = el("div", "ai-rec-info");
      info.append(
        el("span", "brand-chip", product.brandLine),
        el("strong", "mini-title", product.name),
        el("span", "card-price", `${formatMoney(product.priceCents)} · ${product.category}`)
      );

      const actions = el("div", "card-actions");
      const chosenSize = (product.sizes && product.sizes[0]) || "M";
      const detailsBtn = el("button", "utility-pill btn-sm", "Details");
      detailsBtn.type = "button";
      detailsBtn.addEventListener("click", () => {
        document.getElementById("aiStylistModalBackdrop").classList.add("is-hidden");
        navigateTo(`/product/${product.slug}`);
      });
      const addBtn = el("button", "btn-espresso btn-sm", "Add to Cart");
      addBtn.type = "button";
      addBtn.addEventListener("click", () => addToCart(product.id, chosenSize, 1));
      const buyBtn = el("button", "btn-camel btn-sm", "Buy Now");
      buyBtn.type = "button";
      buyBtn.addEventListener("click", () => buyNowProduct(product.id, chosenSize, 1));

      actions.append(detailsBtn, addBtn, buyBtn);
      info.appendChild(actions);
      card.append(thumb, info);
      grid.appendChild(card);
    }

    panel.classList.remove("is-hidden");
  }

  async function askAiStylist(promptText) {
    const errEl = document.getElementById("aiStylistError");
    const submitBtn = document.getElementById("aiStylistSubmitBtn");
    errEl.classList.add("is-hidden");
    submitBtn.disabled = true;
    submitBtn.textContent = "Thinking...";
    try {
      const data = await apiRequest("/api/ai/stylist", {
        method: "POST",
        body: {
          prompt: promptText,
          previousInteractionId: state.aiInteractionId,
        },
      });
      renderAiStylistResult(data);
    } catch (err) {
      errEl.textContent = err.message;
      errEl.classList.remove("is-hidden");
    } finally {
      submitBtn.disabled = false;
      submitBtn.textContent = "Ask AI";
    }
  }

  async function updateCartQty(itemId, quantity) {
    try {
      state.cart = await apiRequest(`/api/cart/items/${itemId}`, { method: "PATCH", body: { quantity } });
      renderCart();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  async function removeCartItem(itemId) {
    try {
      state.cart = await apiRequest(`/api/cart/items/${itemId}`, { method: "DELETE" });
      renderCart();
    } catch (err) {
      showToast(err.message, true);
    }
  }

  function renderCart() {
    const cart = state.cart;
    document.getElementById("cartCountBadge").textContent = String(cart.itemCount || 0);
    const mobBadge = document.getElementById("mobileCartCountBadge");
    if (mobBadge) mobBadge.textContent = String(cart.itemCount || 0);
    document.getElementById("cartSubtotal").textContent = formatMoney(cart.subtotalCents);
    document.getElementById("cartShipping").textContent =
      cart.subtotalCents === 0 ? "Rs.0.00" : cart.shippingCents === 0 ? "Free" : formatMoney(cart.shippingCents);
    document.getElementById("cartTax").textContent = formatMoney(cart.taxCents);
    document.getElementById("cartTotal").textContent = formatMoney(cart.totalCents);
    document.getElementById("checkoutTotalAmount").textContent = formatMoney(cart.totalCents);

    const threshold = 150000;
    const progressPct = Math.min(100, Math.round(((cart.subtotalCents || 0) / threshold) * 100));
    document.getElementById("shippingBarFill").style.width = `${progressPct}%`;
    const remaining = Math.max(0, threshold - (cart.subtotalCents || 0));
    document.getElementById("shippingProgressText").textContent =
      remaining === 0 && cart.subtotalCents > 0
        ? "Complimentary express shipping unlocked"
        : `${formatMoney(remaining)} away from free express shipping`;

    const container = document.getElementById("cartItemsContainer");
    container.replaceChildren();
    document.getElementById("openCheckoutBtn").disabled = !cart.items || cart.items.length === 0;

    const bagStack = document.getElementById("bagPackedItems");
    if (bagStack) {
      bagStack.replaceChildren();
      for (const item of (cart.items || []).slice(0, 4)) {
        const peek = el("div", "bag-peek-thumb");
        peek.appendChild(buildProductMedia(item, 40));
        bagStack.appendChild(peek);
      }
    }

    if (!cart.items || cart.items.length === 0) {
      container.appendChild(el("p", "drawer-sub", "Your cart is currently empty."));
      return;
    }

    for (const item of cart.items) {
      const card = el("div", "cart-item-card");
      const thumb = el("div", "cart-thumb");
      thumb.appendChild(buildProductMedia(item, 42));

      const info = el("div");
      info.appendChild(el("div", "cart-item-title", item.name));
      info.appendChild(el("div", "cart-item-meta", `Size ${item.size} · ${formatMoney(item.priceCents)}`));

      const qtyRow = el("div", "qty-controls");
      const decBtn = el("button", "qty-btn", "−");
      decBtn.type = "button";
      decBtn.addEventListener("click", () => (item.quantity <= 1 ? removeCartItem(item.id) : updateCartQty(item.id, item.quantity - 1)));
      const incBtn = el("button", "qty-btn", "+");
      incBtn.type = "button";
      incBtn.addEventListener("click", () => updateCartQty(item.id, item.quantity + 1));
      qtyRow.append(decBtn, el("span", "", String(item.quantity)), incBtn);
      info.appendChild(qtyRow);

      const rightCol = el("div");
      rightCol.appendChild(el("div", "cart-item-title", formatMoney(item.lineTotalCents)));
      const rmBtn = el("button", "remove-btn", "Remove");
      rmBtn.type = "button";
      rmBtn.addEventListener("click", () => removeCartItem(item.id));
      rightCol.appendChild(rmBtn);

      card.append(thumb, info, rightCol);
      container.appendChild(card);
    }
  }

  async function openAccountModal() {
    const backdrop = document.getElementById("accountModalBackdrop");
    const authSec = document.getElementById("authSection");
    const profSec = document.getElementById("profileSection");
    if (state.user) {
      authSec.classList.add("is-hidden");
      profSec.classList.remove("is-hidden");
      document.getElementById("profileName").textContent = state.user.fullName;
      document.getElementById("profileEmail").textContent = state.user.email;
      await loadUserOrders();
    } else {
      profSec.classList.add("is-hidden");
      authSec.classList.remove("is-hidden");
    }
    backdrop.classList.remove("is-hidden");
  }

  async function loadUserOrders() {
    const list = document.getElementById("ordersList");
    list.replaceChildren(el("p", "drawer-sub", "Loading orders..."));
    try {
      const data = await apiRequest("/api/orders");
      list.replaceChildren();
      if (!data.orders || data.orders.length === 0) {
        list.appendChild(el("p", "drawer-sub", "No orders placed yet."));
        return;
      }
      for (const order of data.orders) {
        const card = el("div", "order-card");
        const top = el("div", "order-card-top");
        top.append(el("span", "", order.orderNumber), el("span", "", formatMoney(order.totalCents)));
        const itemsSummary = order.items.map((it) => `${it.quantity}× ${it.productName} (${it.size})`).join(", ");
        card.append(top, el("div", "drawer-sub", `${order.status.toUpperCase()} · ${itemsSummary}`));
        list.appendChild(card);
      }
    } catch (err) {
      list.replaceChildren(el("p", "form-error", err.message));
    }
  }

  function resetAllFilters() {
    state.selectedCategory = "All";
    state.selectedBrand = "All";
    state.searchQuery = "";
    state.featuredOnly = false;
    state.maxPriceRupees = 2000;
    state.sortBy = "featured";
    document.getElementById("searchInput").value = "";
    document.getElementById("featuredOnlyToggle").checked = false;
    document.getElementById("maxPriceRange").value = "2000";
    document.getElementById("maxPriceLabel").textContent = "Rs.2,000.00";
    document.getElementById("sortSelect").value = "featured";
    setBrandFilter("All");
    setCategoryFilter("All");
  }

  function wireEvents() {
    window.addEventListener("hashchange", renderActivePage);

    const browseBtn = document.getElementById("browseCategoriesBtn");
    const catDropdown = document.getElementById("categoriesDropdown");
    browseBtn.addEventListener("click", () => {
      const open = catDropdown.classList.toggle("is-hidden");
      browseBtn.setAttribute("aria-expanded", open ? "false" : "true");
    });

    document.querySelectorAll(".mega-cat-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        catDropdown.classList.add("is-hidden");
        browseBtn.setAttribute("aria-expanded", "false");
        setCategoryFilter(btn.dataset.category || "All");
        navigateTo("/products");
      });
    });

    document.addEventListener("click", (ev) => {
      if (!browseBtn.contains(ev.target) && !catDropdown.contains(ev.target)) {
        catDropdown.classList.add("is-hidden");
        browseBtn.setAttribute("aria-expanded", "false");
      }
    });

    document.querySelectorAll(".cat-pill").forEach((btn) => {
      btn.addEventListener("click", () => setCategoryFilter(btn.dataset.category || "All"));
    });

    const catSelect = document.getElementById("filterCategorySelect");
    const brandSelect = document.getElementById("filterBrandSelect");
    if (catSelect) {
      document.querySelectorAll(".cat-pill").forEach((pill) => {
        const val = pill.dataset.category || "";
        if (!val || val === "All") return;
        const opt = document.createElement("option");
        opt.value = val;
        opt.textContent = pill.textContent.trim();
        catSelect.appendChild(opt);
      });
      catSelect.value = state.selectedCategory;
      catSelect.addEventListener("change", () => setCategoryFilter(catSelect.value || "All"));
    }
    if (brandSelect) {
      document.querySelectorAll(".brand-pill").forEach((pill) => {
        const val = pill.dataset.brand || "";
        if (!val || val === "All") return;
        const opt = document.createElement("option");
        opt.value = val;
        opt.textContent = pill.textContent.trim();
        brandSelect.appendChild(opt);
      });
      brandSelect.value = state.selectedBrand;
      brandSelect.addEventListener("change", () => setBrandFilter(brandSelect.value || "All"));
    }

    const filterDrawer = document.getElementById("filterPillsDrawer");
    const toggleDrawerBtn = document.getElementById("toggleFilterDrawerBtn");
    if (toggleDrawerBtn && filterDrawer) {
      toggleDrawerBtn.addEventListener("click", () => {
        const hiddenNow = filterDrawer.classList.toggle("is-hidden");
        toggleDrawerBtn.setAttribute("aria-expanded", hiddenNow ? "false" : "true");
        toggleDrawerBtn.textContent = hiddenNow ? "Browse Pills ▾" : "Hide Pills ▴";
      });
    }
    document.querySelectorAll("[data-women-group]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeWomenGroup = btn.dataset.womenGroup || "All";
        document.querySelectorAll("[data-women-group]").forEach((p) => p.classList.remove("is-active"));
        btn.classList.add("is-active");
        renderShowcaseColumns();
      });
    });
    document.querySelectorAll("[data-men-group]").forEach((btn) => {
      btn.addEventListener("click", () => {
        activeMenGroup = btn.dataset.menGroup || "All";
        document.querySelectorAll("[data-men-group]").forEach((p) => p.classList.remove("is-active"));
        btn.classList.add("is-active");
        renderShowcaseColumns();
      });
    });
    document.querySelectorAll(".top-cat-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll(".top-cat-pill").forEach((p) => p.classList.remove("is-active"));
        btn.classList.add("is-active");
        if (btn.dataset.topBrand) {
          state.selectedCategory = "All";
          setBrandFilter(btn.dataset.topBrand);
        } else {
          state.selectedBrand = "All";
          document.querySelectorAll(".brand-pill").forEach((p) => {
            const active = p.dataset.brand === "All";
            p.classList.toggle("is-active", active);
            p.setAttribute("aria-pressed", active ? "true" : "false");
          });
          setCategoryFilter(btn.dataset.topCategory || "All");
        }
        navigateTo("/products");
      });
    });
    document.querySelectorAll(".brand-pill").forEach((btn) => {
      btn.addEventListener("click", () => setBrandFilter(btn.dataset.brand || "All"));
    });
    document.querySelectorAll("[data-jump-category]").forEach((btn) => {
      btn.addEventListener("click", () => {
        setCategoryFilter(btn.dataset.jumpCategory || "All");
        navigateTo("/products");
      });
    });

    const exploreGenZBtn = document.getElementById("exploreGenZBrandBtn");
    if (exploreGenZBtn) {
      exploreGenZBtn.addEventListener("click", () => {
        setBrandFilter("FLIPKART GEN-Z MEN");
        navigateTo("/products");
      });
    }
    const shopDoomsdayBtn = document.getElementById("shopDoomsdayBtn");
    if (shopDoomsdayBtn) {
      shopDoomsdayBtn.addEventListener("click", () => {
        state.selectedBrand = "All";
        setCategoryFilter("T-Shirts & Streetwear");
        navigateTo("/products");
      });
    }
    const shopDoomsdayJacketsBtn = document.getElementById("shopDoomsdayJacketsBtn");
    if (shopDoomsdayJacketsBtn) {
      shopDoomsdayJacketsBtn.addEventListener("click", () => {
        state.selectedBrand = "All";
        setCategoryFilter("Jackets & Sweatshirts");
        navigateTo("/products");
      });
    }

    document.querySelectorAll("[data-section-tab]").forEach((btn) => {
      btn.addEventListener("click", () => {
        document.querySelectorAll("[data-section-tab]").forEach((t) => t.classList.remove("is-active"));
        btn.classList.add("is-active");
        state.trendingSection = btn.dataset.sectionTab || "trending";
        renderTrendingPage();
      });
    });

    let searchTimer = null;
    document.getElementById("searchInput").addEventListener("input", (ev) => {
      window.clearTimeout(searchTimer);
      searchTimer = window.setTimeout(() => {
        state.searchQuery = ev.target.value;
        loadProducts().catch((e) => showToast(e.message, true));
        if (state.searchQuery.trim() && state.route !== "/products") {
          navigateTo("/products");
        }
      }, 240);
    });

    document.getElementById("maxPriceRange").addEventListener("input", (ev) => {
      state.maxPriceRupees = Number(ev.target.value || 2000);
      document.getElementById("maxPriceLabel").textContent = formatMoney(state.maxPriceRupees * 100);
      loadProducts().catch((e) => showToast(e.message, true));
    });

    document.getElementById("featuredOnlyToggle").addEventListener("change", (ev) => {
      state.featuredOnly = Boolean(ev.target.checked);
      loadProducts().catch((e) => showToast(e.message, true));
    });

    document.getElementById("sortSelect").addEventListener("change", (ev) => {
      state.sortBy = ev.target.value;
      loadProducts().catch((e) => showToast(e.message, true));
    });

    document.getElementById("resetFiltersBtn").addEventListener("click", resetAllFilters);
    document.getElementById("sidebarResetBtn").addEventListener("click", resetAllFilters);

    document.getElementById("closeProductModal").addEventListener("click", closeProductModal);
    document.getElementById("modalPrevProductBtn").addEventListener("click", () => stepModalProduct(-1));
    document.getElementById("modalNextProductBtn").addEventListener("click", () => stepModalProduct(1));
    document.getElementById("modalSpin3dBtn").addEventListener("click", (ev) => {
      state.modalSpinning = !state.modalSpinning;
      document.getElementById("modalGarmentStage").classList.toggle("is-spinning", state.modalSpinning);
      ev.currentTarget.setAttribute("aria-pressed", state.modalSpinning ? "true" : "false");
    });
    attach3dDragTilt(document.getElementById("modalGarmentStage"), null);

    // Curtain, 3D Runway Showcase & Clothing Rail
    document.getElementById("skipCurtainBtn").addEventListener("click", dismissCurtain);
    document.getElementById("replayCurtainBtn").addEventListener("click", () => playCurtainReveal(true));

    document.getElementById("tabRunwayMode").addEventListener("click", () => {
      document.getElementById("tabRunwayMode").classList.add("is-active");
      document.getElementById("tabRunwayMode").setAttribute("aria-selected", "true");
      document.getElementById("tabRailMode").classList.remove("is-active");
      document.getElementById("tabRailMode").setAttribute("aria-selected", "false");
      document.getElementById("runwayModePanel").classList.remove("is-hidden");
      document.getElementById("railModePanel").classList.add("is-hidden");
    });

    document.getElementById("tabRailMode").addEventListener("click", () => {
      document.getElementById("tabRailMode").classList.add("is-active");
      document.getElementById("tabRailMode").setAttribute("aria-selected", "true");
      document.getElementById("tabRunwayMode").classList.remove("is-active");
      document.getElementById("tabRunwayMode").setAttribute("aria-selected", "false");
      document.getElementById("railModePanel").classList.remove("is-hidden");
      document.getElementById("runwayModePanel").classList.add("is-hidden");
    });

    document.getElementById("runwayPrevBtn").addEventListener("click", () => {
      state.runwayIndex -= 1;
      renderRunwayStage();
    });
    document.getElementById("runwayNextBtn").addEventListener("click", () => {
      state.runwayIndex += 1;
      renderRunwayStage();
    });
    document.getElementById("runwaySpinBtn").addEventListener("click", (ev) => {
      state.runwaySpinning = !state.runwaySpinning;
      document.getElementById("runway3dCard").classList.toggle("is-spinning", state.runwaySpinning);
      ev.currentTarget.classList.toggle("is-active", state.runwaySpinning);
      ev.currentTarget.setAttribute("aria-pressed", state.runwaySpinning ? "true" : "false");
    });
    document.getElementById("runwayDetailsBtn").addEventListener("click", () => {
      const looks = getRunwayLooks();
      const current = looks[state.runwayIndex];
      if (current) openProductModal(current);
    });
    document.getElementById("runwayAddBagBtn").addEventListener("click", async () => {
      const looks = getRunwayLooks();
      const current = looks[state.runwayIndex];
      if (current) {
        await addToCart(current.id, state.runwaySize || current.sizes[0], 1);
      }
    });
    document.getElementById("runwayBuyNowBtn").addEventListener("click", async () => {
      const looks = getRunwayLooks();
      const current = looks[state.runwayIndex];
      if (current) {
        await buyNowProduct(current.id, state.runwaySize || current.sizes[0], 1);
      }
    });
    attach3dDragTilt(document.getElementById("runway3dCard"), ".runway-stage-media");
    attachCard3dTilt(document.querySelector(".hero-glass-card"));

    // 3D Outfit Studio Modal
    document.getElementById("openOutfitBuilderBtn").addEventListener("click", () => {
      renderOutfitBuilder();
      document.getElementById("outfitModalBackdrop").classList.remove("is-hidden");
    });
    document.getElementById("closeOutfitModal").addEventListener("click", () => {
      document.getElementById("outfitModalBackdrop").classList.add("is-hidden");
    });
    document.getElementById("outfitModalBackdrop").addEventListener("click", (ev) => {
      if (ev.target === ev.currentTarget) ev.currentTarget.classList.add("is-hidden");
    });
    document.querySelectorAll("[data-outfit-prev]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const slot = btn.dataset.outfitPrev;
        state.outfitIndexes[slot] = (state.outfitIndexes[slot] || 0) - 1;
        renderOutfitBuilder();
      });
    });
    document.querySelectorAll("[data-outfit-next]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const slot = btn.dataset.outfitNext;
        state.outfitIndexes[slot] = (state.outfitIndexes[slot] || 0) + 1;
        renderOutfitBuilder();
      });
    });
    document.getElementById("addOutfitToBagBtn").addEventListener("click", async () => {
      const pools = getOutfitPools();
      const picks = [
        pools.top[((state.outfitIndexes.top % pools.top.length) + pools.top.length) % pools.top.length],
        pools.bottom[((state.outfitIndexes.bottom % pools.bottom.length) + pools.bottom.length) % pools.bottom.length],
        pools.acc[((state.outfitIndexes.acc % pools.acc.length) + pools.acc.length) % pools.acc.length],
      ];
      for (const item of picks) {
        if (item) await addToCart(item.id, item.sizes[0], 1);
      }
      document.getElementById("outfitModalBackdrop").classList.add("is-hidden");
      document.getElementById("cartDrawerBackdrop").classList.remove("is-hidden");
    });
    document.getElementById("productModalBackdrop").addEventListener("click", (ev) => {
      if (ev.target === ev.currentTarget) closeProductModal();
    });
    document.getElementById("modalFullPageLink").addEventListener("click", closeProductModal);
    document.getElementById("modalQtyMinus").addEventListener("click", () => {
      state.activeModalQty = Math.max(1, (state.activeModalQty || 1) - 1);
      document.getElementById("modalQtyValue").textContent = String(state.activeModalQty);
    });
    document.getElementById("modalQtyPlus").addEventListener("click", () => {
      const maxStock = state.activeModalProduct ? Math.max(1, state.activeModalProduct.stock) : 20;
      state.activeModalQty = Math.min(maxStock, 20, (state.activeModalQty || 1) + 1);
      document.getElementById("modalQtyValue").textContent = String(state.activeModalQty);
    });
    document.getElementById("modalAddToBagBtn").addEventListener("click", async () => {
      if (!state.activeModalProduct) return;
      const ok = await addToCart(state.activeModalProduct.id, state.activeModalSize, state.activeModalQty || 1);
      if (ok) {
        closeProductModal();
        document.getElementById("cartDrawerBackdrop").classList.remove("is-hidden");
      }
    });
    document.getElementById("modalBuyNowBtn").addEventListener("click", async () => {
      if (!state.activeModalProduct) return;
      await buyNowProduct(state.activeModalProduct.id, state.activeModalSize, state.activeModalQty || 1);
    });

    document.getElementById("cartBtn").addEventListener("click", () => {
      document.getElementById("cartDrawerBackdrop").classList.remove("is-hidden");
    });
    document.getElementById("closeCartBtn").addEventListener("click", () => {
      document.getElementById("cartDrawerBackdrop").classList.add("is-hidden");
    });
    document.getElementById("cartDrawerBackdrop").addEventListener("click", (ev) => {
      if (ev.target === ev.currentTarget) ev.currentTarget.classList.add("is-hidden");
    });

    document.getElementById("openCheckoutBtn").addEventListener("click", openCheckoutModal);

    document.getElementById("wishlistBtn").addEventListener("click", () => openListModal("wishlist"));
    document.getElementById("compareBtn").addEventListener("click", () => openListModal("compare"));
    document.getElementById("closeListModal").addEventListener("click", () => {
      document.getElementById("listModalBackdrop").classList.add("is-hidden");
    });
    document.getElementById("listModalBackdrop").addEventListener("click", (ev) => {
      if (ev.target === ev.currentTarget) ev.currentTarget.classList.add("is-hidden");
    });

    document.getElementById("accountBtn").addEventListener("click", openAccountModal);
    document.getElementById("closeAccountModal").addEventListener("click", () => {
      document.getElementById("accountModalBackdrop").classList.add("is-hidden");
    });
    document.getElementById("accountModalBackdrop").addEventListener("click", (ev) => {
      if (ev.target === ev.currentTarget) ev.currentTarget.classList.add("is-hidden");
    });

    document.getElementById("tabSignIn").addEventListener("click", () => {
      document.getElementById("tabSignIn").classList.add("is-active");
      document.getElementById("tabRegister").classList.remove("is-active");
      document.getElementById("loginForm").classList.remove("is-hidden");
      document.getElementById("registerForm").classList.add("is-hidden");
    });
    document.getElementById("tabRegister").addEventListener("click", () => {
      document.getElementById("tabRegister").classList.add("is-active");
      document.getElementById("tabSignIn").classList.remove("is-active");
      document.getElementById("registerForm").classList.remove("is-hidden");
      document.getElementById("loginForm").classList.add("is-hidden");
    });

    document.getElementById("loginForm").addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const errEl = document.getElementById("loginError");
      errEl.classList.add("is-hidden");
      try {
        const data = await apiRequest("/api/auth/login", {
          method: "POST",
          body: {
            email: document.getElementById("loginEmail").value,
            password: document.getElementById("loginPassword").value,
          },
        });
        state.user = data.user;
        updateAccountButton();
        await refreshCart();
        document.getElementById("accountModalBackdrop").classList.add("is-hidden");
        showToast(`Welcome back, ${data.user.fullName}`);
      } catch (err) {
        errEl.textContent = err.message;
        errEl.classList.remove("is-hidden");
      }
    });

    document.getElementById("registerForm").addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const errEl = document.getElementById("registerError");
      errEl.classList.add("is-hidden");
      try {
        const data = await apiRequest("/api/auth/register", {
          method: "POST",
          body: {
            fullName: document.getElementById("regName").value,
            email: document.getElementById("regEmail").value,
            password: document.getElementById("regPassword").value,
          },
        });
        state.user = data.user;
        updateAccountButton();
        await refreshCart();
        document.getElementById("accountModalBackdrop").classList.add("is-hidden");
        showToast(`Account created for ${data.user.fullName}`);
      } catch (err) {
        errEl.textContent = err.message;
        errEl.classList.remove("is-hidden");
      }
    });

    document.getElementById("logoutBtn").addEventListener("click", async () => {
      try {
        await apiRequest("/api/auth/logout", { method: "POST", body: {} });
        state.user = null;
        updateAccountButton();
        await refreshCart();
        document.getElementById("accountModalBackdrop").classList.add("is-hidden");
        showToast("Signed out safely");
      } catch (err) {
        showToast(err.message, true);
      }
    });

    document.getElementById("closeCheckoutModal").addEventListener("click", () => {
      document.getElementById("checkoutModalBackdrop").classList.add("is-hidden");
    });
    document.getElementById("checkoutModalBackdrop").addEventListener("click", (ev) => {
      if (ev.target === ev.currentTarget) ev.currentTarget.classList.add("is-hidden");
    });
    document.getElementById("continueShoppingBtn").addEventListener("click", () => {
      document.getElementById("checkoutModalBackdrop").classList.add("is-hidden");
    });

    document.getElementById("checkoutForm").addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const errEl = document.getElementById("checkoutError");
      errEl.classList.add("is-hidden");
      try {
        const data = await apiRequest("/api/orders", {
          method: "POST",
          body: {
            customerName: document.getElementById("chkName").value,
            customerEmail: document.getElementById("chkEmail").value,
            shippingAddress: document.getElementById("chkAddress").value,
            city: document.getElementById("chkCity").value,
            postalCode: document.getElementById("chkPostal").value,
          },
        });
        const order = data.order;
        document.getElementById("checkoutFormSection").classList.add("is-hidden");
        document.getElementById("orderSuccessSection").classList.remove("is-hidden");
        document.getElementById("orderSuccessNumber").textContent = `Order ${order.orderNumber} · Total ${formatMoney(order.totalCents)}`;

        const receipt = document.getElementById("orderSuccessItems");
        receipt.replaceChildren();
        for (const item of order.items) {
          const row = el("div", "order-card");
          row.textContent = `${item.quantity}× ${item.productName} (${item.size}) — ${formatMoney(item.unitPriceCents * item.quantity)}`;
          receipt.appendChild(row);
        }
        await refreshCart();
        state.allProducts = [];
        await loadProducts();
        apiRequest("/api/clothes/summary").catch(() => null);
        showToast(`Order ${order.orderNumber} confirmed`);
      } catch (err) {
        errEl.textContent = err.message;
        errEl.classList.remove("is-hidden");
      }
    });

    document.getElementById("contactForm").addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const errEl = document.getElementById("contactError");
      errEl.classList.add("is-hidden");
      try {
        const res = await apiRequest("/api/contact", {
          method: "POST",
          body: {
            fullName: document.getElementById("cntName").value,
            email: document.getElementById("cntEmail").value,
            subject: document.getElementById("cntSubject").value,
            message: document.getElementById("cntMessage").value,
          },
        });
        ev.target.reset();
        showToast(res.message || "Message received");
      } catch (err) {
        errEl.textContent = err.message;
        errEl.classList.remove("is-hidden");
      }
    });

    document.getElementById("newsletterForm").addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const input = document.getElementById("newsletterEmail");
      try {
        const res = await apiRequest("/api/newsletter", { method: "POST", body: { email: input.value } });
        input.value = "";
        showToast(res.message || "Subscribed to Style Points");
      } catch (err) {
        showToast(err.message, true);
      }
    });

    document.getElementById("aiStylistBtn").addEventListener("click", () => {
      document.getElementById("aiStylistError").classList.add("is-hidden");
      document.getElementById("aiStylistModalBackdrop").classList.remove("is-hidden");
      document.getElementById("aiStylistInput").focus();
    });
    document.getElementById("closeAiStylistModal").addEventListener("click", () => {
      document.getElementById("aiStylistModalBackdrop").classList.add("is-hidden");
    });
    document.getElementById("aiStylistModalBackdrop").addEventListener("click", (ev) => {
      if (ev.target === ev.currentTarget) ev.currentTarget.classList.add("is-hidden");
    });
    document.querySelectorAll(".ai-prompt-chip").forEach((btn) => {
      btn.addEventListener("click", async () => {
        const q = btn.dataset.aiPrompt || "";
        document.getElementById("aiStylistInput").value = q;
        if (q) await askAiStylist(q);
      });
    });
    document.getElementById("aiStylistForm").addEventListener("submit", async (ev) => {
      ev.preventDefault();
      const q = document.getElementById("aiStylistInput").value.trim();
      if (q.length < 3) {
        const errEl = document.getElementById("aiStylistError");
        errEl.textContent = "Please type at least 3 characters (e.g. 'wedding kurta').";
        errEl.classList.remove("is-hidden");
        return;
      }
      await askAiStylist(q);
    });
    document.getElementById("aiStylistResetBtn").addEventListener("click", () => {
      state.aiInteractionId = null;
      document.getElementById("aiStylistInput").value = "";
      document.getElementById("aiStylistResult").classList.add("is-hidden");
      document.getElementById("aiStylistError").classList.add("is-hidden");
      document.getElementById("aiStylistModeBadge").textContent = "Ready";
    });

    document.querySelectorAll("[data-mob-route]").forEach((btn) => {
      btn.addEventListener("click", () => navigateTo(btn.dataset.mobRoute || "/"));
    });
    document.querySelectorAll("[data-mob-action]").forEach((btn) => {
      btn.addEventListener("click", () => {
        const act = btn.dataset.mobAction;
        if (act === "wishlist") document.getElementById("wishlistBtn").click();
        else if (act === "cart") document.getElementById("cartBtn").click();
        else if (act === "account") document.getElementById("accountBtn").click();
      });
    });

    const heroScrollBtn = document.getElementById("heroScrollDownBtn");
    if (heroScrollBtn) {
      heroScrollBtn.addEventListener("click", () => {
        const target = document.getElementById("womenBrandsSection") || document.getElementById("shoesBrandsSection");
        if (target) target.scrollIntoView({ behavior: "smooth" });
      });
    }

    document.addEventListener("keydown", (ev) => {
      if (ev.key === "Escape") {
        closeProductModal();
        document.getElementById("cartDrawerBackdrop").classList.add("is-hidden");
        document.getElementById("accountModalBackdrop").classList.add("is-hidden");
        document.getElementById("checkoutModalBackdrop").classList.add("is-hidden");
        document.getElementById("listModalBackdrop").classList.add("is-hidden");
        document.getElementById("outfitModalBackdrop").classList.add("is-hidden");
        document.getElementById("aiStylistModalBackdrop").classList.add("is-hidden");
        catDropdown.classList.add("is-hidden");
        browseBtn.setAttribute("aria-expanded", "false");
      }
    });
  }

  function startRunwayAutoPlay() {
    if (state.runwayAutoTimer) return;
    const spinBtn = document.getElementById("runwaySpinBtn");
    const card3d = document.getElementById("runway3dCard");
    state.runwaySpinning = true;
    if (card3d) card3d.classList.add("is-spinning");
    if (spinBtn) {
      spinBtn.classList.add("is-active");
      spinBtn.setAttribute("aria-pressed", "true");
    }
    state.runwayAutoTimer = window.setInterval(() => {
      if (state.runwaySpinning) {
        state.runwayIndex += 1;
        renderRunwayStage();
      }
    }, 3800);
  }

  async function bootstrap() {
    renderEliteCategories();
    renderGenZFlipkartSections();
    renderBlogGrids();
    renderFaqList();
    wireEvents();
    startRunwayAutoPlay();
    playCurtainReveal(false);
    if (!window.location.hash && window.location.pathname && window.location.pathname !== "/" && !window.location.pathname.endsWith("index.html")) {
      window.location.hash = `#${window.location.pathname}`;
    }
    try {
      await initSessionAndCart();
      await loadProducts();
    } catch (err) {
      showToast(err.message || "Unable to connect to store backend", true);
    }
    renderActivePage();
  }

  bootstrap();
})();
