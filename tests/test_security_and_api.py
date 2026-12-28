"""Automated API and security verification suite for STYLE POINT."""

from __future__ import annotations

from dataclasses import replace
import http.cookiejar
import json
import tempfile
import threading
import unittest
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

from backend.app import create_server
from backend.config import load_settings
from backend.security import hash_password, verify_password


class HttpClient:
    """Cookie-aware HTTP test client with automatic CSRF tracking."""

    def __init__(self, base_url: str) -> None:
        self.base_url = base_url
        self.cj = http.cookiejar.CookieJar()
        self.opener = urllib.request.build_opener(
            urllib.request.HTTPCookieProcessor(self.cj)
        )
        self.csrf_token: str = ""

    def request(
        self,
        method: str,
        path: str,
        *,
        body: dict | None = None,
        csrf: str | None = None,
        omit_csrf: bool = False,
    ) -> tuple[int, dict, dict[str, str]]:
        headers: dict[str, str] = {}
        data = None
        if body is not None:
            data = json.dumps(body).encode("utf-8")
            headers["Content-Type"] = "application/json"
        if not omit_csrf:
            token = csrf if csrf is not None else self.csrf_token
            if token:
                headers["X-CSRF-Token"] = token

        req = urllib.request.Request(
            f"{self.base_url}{path}", data=data, headers=headers, method=method
        )
        try:
            with self.opener.open(req, timeout=5) as resp:
                raw = resp.read().decode("utf-8")
                resp_headers = {k.lower(): v for k, v in resp.headers.items()}
                payload = json.loads(raw) if raw.startswith("{") else {"raw": raw}
                if isinstance(payload, dict) and isinstance(payload.get("csrfToken"), str):
                    self.csrf_token = payload["csrfToken"]
                return resp.status, payload, resp_headers
        except urllib.error.HTTPError as err:
            raw = err.read().decode("utf-8")
            resp_headers = {k.lower(): v for k, v in err.headers.items()}
            payload = json.loads(raw) if raw.startswith("{") else {"raw": raw}
            return err.code, payload, resp_headers


class StylePointSecurityAndApiTests(unittest.TestCase):
    def setUp(self) -> None:
        self._tmp = tempfile.TemporaryDirectory()
        db_path = Path(self._tmp.name) / "test_style_point.db"
        settings = replace(
            load_settings(sqlite_path_override=db_path, db_engine_override="sqlite"),
            port=0,
        )
        self.httpd, self.app = create_server(settings)
        port = self.httpd.server_address[1]
        self.base_url = f"http://127.0.0.1:{port}"
        self.thread = threading.Thread(target=self.httpd.serve_forever, daemon=True)
        self.thread.start()
        self.client = HttpClient(self.base_url)

    def tearDown(self) -> None:
        self.httpd.shutdown()
        self.httpd.server_close()
        self._tmp.cleanup()

    def test_password_hashing_uses_unique_salts_and_verifies(self) -> None:
        h1 = hash_password("SecurePass99")
        h2 = hash_password("SecurePass99")
        self.assertNotEqual(h1, h2)
        self.assertTrue(h1.startswith("scrypt$"))
        self.assertTrue(verify_password("SecurePass99", h1))
        self.assertFalse(verify_password("WrongPass99", h1))

    def test_security_headers_and_path_traversal_blocked(self) -> None:
        status, html_data, headers = self.client.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertEqual(headers.get("x-content-type-options"), "nosniff")
        self.assertEqual(headers.get("x-frame-options"), "DENY")
        self.assertIn("script-src 'self'", headers.get("content-security-policy", ""))
        raw_html = html_data.get("raw", "")
        self.assertNotIn("style=", raw_html)
        for widget_id in ("curtainOverlay", "runway3dCard", "clothingRailTrack", "outfitModalBackdrop", "cartBagVisual"):
            self.assertIn(widget_id, raw_html)

        for bad_path in ("/../backend/config.py", "/..%2fbackend/config.py", "/%5c..%5cserver.py"):
            s, _, _ = self.client.request("GET", bad_path)
            self.assertIn(s, (400, 403, 404))

    def test_sql_injection_attempts_fail_safely(self) -> None:
        q_sqli = urllib.parse.quote("' OR 1=1 --")
        status, data, _ = self.client.request(
            "GET", f"/api/products?q={q_sqli}&sort=featured"
        )
        self.assertEqual(status, 200)
        self.assertEqual(data["products"], [])

        bad_sort = urllib.parse.quote("price_cents;DROP TABLE users")
        status, _, _ = self.client.request("GET", f"/api/products?sort={bad_sort}")
        self.assertEqual(status, 400)

        bad_cat = urllib.parse.quote("Outerwear' OR '1'='1")
        status, _, _ = self.client.request("GET", f"/api/products?category={bad_cat}")
        self.assertEqual(status, 400)

        bad_brand = urllib.parse.quote("RAYMOND' OR '1'='1")
        status, _, _ = self.client.request("GET", f"/api/products?brand={bad_brand}")
        self.assertEqual(status, 400)

    def test_branded_collection_seed_and_brand_filter(self) -> None:
        status, data, _ = self.client.request("GET", "/api/products")
        self.assertEqual(status, 200)
        self.assertEqual(len(data["products"]), 76)

        # Every product must have a unique image (zero copy-type duplicates)
        image_urls = [p.get("imageUrl", "") for p in data["products"]]
        self.assertEqual(len(set(image_urls)), len(data["products"]))

        for brand_name in (
            "RAYMOND",
            "ZARA STUDIO",
            "BIBA",
            "FLIPKART GEN-Z MEN",
            "CURREN & LOUIS DEVIN",
            "AP ROYALE",
            "FASTRACK",
            "ALLEN SOLLY",
            "CAMPUS & SPARX",
            "SKYBAGS",
            "AMERICAN TOURISTER",
            "WILDCRAFT",
            "ASICS",
            "REEBOK",
            "NEW BALANCE",
            "LOTTO",
            "ASIAN",
            "CONVERSE",
            "SG",
            "NIVIA",
            "VECTOR X",
            "DSC",
            "VERO MODA",
            "ONLY",
            "MANGO",
            "AND",
            "W FOR WOMAN",
            "GLOBAL DESI",
            "SOCH",
            "NALLI",
            "CASIO",
            "TIMEX",
            "SONATA",
            "US POLO ASSN.",
            "JACK & JONES",
            "MUFTI",
            "HIGHLANDER",
            "VAN HEUSEN",
            "WROGN & METRONAUT",
            "BATA & LIBERTY",
        ):
            brand_q = urllib.parse.quote(brand_name)
            status, brand_data, _ = self.client.request("GET", f"/api/products?brand={brand_q}")
            self.assertEqual(status, 200)
            self.assertGreaterEqual(len(brand_data["products"]), 1)
            self.assertTrue(all(p["brandLine"] == brand_name for p in brand_data["products"]))

        for cat_name in ("Watches", "Sports Watches", "Men Polos & Co-Ords", "Sports Shoes", "College & Travel Bags", "T-Shirts & Streetwear", "Jackets & Sweatshirts"):
            cat_q = urllib.parse.quote(cat_name)
            status, c_data, _ = self.client.request("GET", f"/api/products?category={cat_q}")
            self.assertEqual(status, 200)
            self.assertGreaterEqual(len(c_data["products"]), 3)

        s_cat, cat_data, _ = self.client.request("GET", "/api/categories")
        self.assertEqual(s_cat, 200)
        self.assertEqual(len(cat_data["categories"]), 19)

        s_br, br_data, _ = self.client.request("GET", "/api/brands")
        self.assertEqual(s_br, 200)
        self.assertEqual(len(br_data["brands"]), 49)

        from scripts.setup_mysql import _split_sql_statements

        schema_sql = (Path(__file__).resolve().parent.parent / "database" / "schema.sql").read_text(encoding="utf-8")
        stmts = _split_sql_statements(schema_sql)
        self.assertGreaterEqual(len(stmts), 14)

        section_q = urllib.parse.quote("trending")
        status, trend_data, _ = self.client.request("GET", f"/api/products?section={section_q}")
        self.assertEqual(status, 200)
        self.assertGreaterEqual(len(trend_data["products"]), 4)

        status, cap_data, _ = self.client.request("GET", "/api/products?maxPrice=100000")
        self.assertEqual(status, 200)
        self.assertTrue(all(p["priceCents"] <= 100000 for p in cap_data["products"]))
        self.assertTrue(all(p["priceCents"] < 200000 for p in data["products"]))
        self.assertTrue(all(p.get("imageUrl", "").startswith("/assets/products/") for p in data["products"]))
        self.assertTrue(all(p.get("rating", 0) >= 4.0 for p in data["products"]))

        status, _, _ = self.client.request("GET", "/api/products?maxPrice=-50")
        self.assertEqual(status, 400)

        with urllib.request.urlopen(f"{self.base_url}/assets/products/chanderi_silk_saree.jpg", timeout=5) as img_resp:
            self.assertEqual(img_resp.status, 200)
            self.assertIn("image/jpeg", img_resp.headers.get("Content-Type", ""))

    def test_spa_pages_and_contact_form_security(self) -> None:
        for route in ("/products", "/brands", "/trending", "/blog", "/about", "/faq", "/contact", "/product/raymond-beige-blazer"):
            status, _, headers = self.client.request("GET", route)
            self.assertEqual(status, 200, f"Route {route} failed")
            self.assertIn("script-src 'self'", headers.get("content-security-policy", ""))

        self.client.request("GET", "/api/auth/me")
        s_nocsrf, _, _ = self.client.request(
            "POST",
            "/api/contact",
            body={
                "fullName": "Priya Nair",
                "email": "priya@example.com",
                "subject": "Size Inquiry",
                "message": "Hello, do you carry size XL in the Chanderi saree set?",
            },
            omit_csrf=True,
        )
        self.assertEqual(s_nocsrf, 403)

        s_ok, contact_resp, _ = self.client.request(
            "POST",
            "/api/contact",
            body={
                "fullName": "Priya Nair",
                "email": "priya@example.com",
                "subject": "Size Inquiry",
                "message": "Hello, do you carry size XL in the Chanderi saree set?",
            },
        )
        self.assertEqual(s_ok, 201)
        self.assertTrue(contact_resp["sent"])

    def test_csrf_required_on_mutating_endpoints(self) -> None:
        self.client.request("GET", "/api/auth/me")
        status, data, _ = self.client.request(
            "POST",
            "/api/cart/items",
            body={"productId": 1, "size": "M", "quantity": 1},
            omit_csrf=True,
        )
        self.assertEqual(status, 403)
        self.assertIn("CSRF", data["error"])

        status, _, _ = self.client.request(
            "POST",
            "/api/cart/items",
            body={"productId": 1, "size": "M", "quantity": 1},
            csrf="forged-token",
        )
        self.assertEqual(status, 403)

    def test_auth_cart_merge_order_and_stock_integrity(self) -> None:
        # 1. Guest adds item to bag (Product 1: Rs.1,819.00, stock 18)
        self.client.request("GET", "/api/auth/me")
        status, cart, _ = self.client.request(
            "POST",
            "/api/cart/items",
            body={"productId": 1, "size": "M", "quantity": 2},
        )
        self.assertEqual(status, 200)
        self.assertEqual(cart["itemCount"], 2)
        self.assertEqual(cart["subtotalCents"], 181900 * 2)
        self.assertEqual(cart["shippingCents"], 0)  # Free shipping >= Rs.1,500

        # 2. Register user (even if client tries passing role='admin', it must stay 'customer')
        status, reg_data, _ = self.client.request(
            "POST",
            "/api/auth/register",
            body={
                "fullName": "Alex Mercer",
                "email": "alex@example.com",
                "password": "Password123",
                "role": "admin",
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(reg_data["user"]["role"], "customer")

        # 3. Non-admin cannot create products
        status, _, _ = self.client.request(
            "POST",
            "/api/admin/products",
            body={
                "slug": "hacked-kurta",
                "name": "Hacked",
                "category": "Women Ethnic",
                "tagline": "test",
                "description": "test desc",
                "priceCents": 10000,
                "stock": 5,
            },
        )
        self.assertEqual(status, 403)

        # 4. Cart persisted after login/register & checkout ignores client-spoofed prices
        status, order_data, _ = self.client.request(
            "POST",
            "/api/orders",
            body={
                "customerName": "Alex Mercer",
                "customerEmail": "alex@example.com",
                "shippingAddress": "Electronic City Phase 1",
                "city": "Bengaluru",
                "postalCode": "560100",
                "totalCents": 1,  # Attempted price tamper
            },
        )
        self.assertEqual(status, 201)
        self.assertEqual(order_data["order"]["subtotalCents"], 181900 * 2)
        self.assertGreater(order_data["order"]["totalCents"], 181900 * 2)

        # 5. Stock decremented from 18 to 16
        status, prod_data, _ = self.client.request("GET", "/api/products/sp-floral-georgette-maxi")
        self.assertEqual(status, 200)
        self.assertEqual(prod_data["product"]["stock"], 16)

        # 6. Order history visible to authenticated owner only
        status, orders_resp, _ = self.client.request("GET", "/api/orders")
        self.assertEqual(status, 200)
        self.assertEqual(len(orders_resp["orders"]), 1)

        other_client = HttpClient(self.base_url)
        status, _, _ = other_client.request("GET", "/api/orders")
        self.assertEqual(status, 401)

    def test_overselling_stock_blocked(self) -> None:
        self.client.request("GET", "/api/auth/me")
        # Product 7 (manyavar-festive-lehenga) has stock = 8
        status, _, _ = self.client.request(
            "POST",
            "/api/cart/items",
            body={"productId": 7, "size": "M", "quantity": 12},
        )
        self.assertEqual(status, 409)

    def test_cart_idor_and_logout_rotation(self) -> None:
        # User A adds an item
        self.client.request("GET", "/api/auth/me")
        status, cart_a, _ = self.client.request(
            "POST",
            "/api/cart/items",
            body={"productId": 2, "size": "M", "quantity": 1},
        )
        self.assertEqual(status, 200)
        item_id = cart_a["items"][0]["id"]

        # User B cannot modify or delete User A's cart item
        attacker = HttpClient(self.base_url)
        attacker.request("GET", "/api/auth/me")
        s_patch, _, _ = attacker.request(
            "PATCH", f"/api/cart/items/{item_id}", body={"quantity": 5}
        )
        self.assertEqual(s_patch, 404)
        s_del, _, _ = attacker.request("DELETE", f"/api/cart/items/{item_id}")
        self.assertEqual(s_del, 404)

        # Register, logout, and add same product as fresh guest without collision
        self.client.request(
            "POST",
            "/api/auth/register",
            body={
                "fullName": "Jordan Lee",
                "email": "jordan@example.com",
                "password": "Password123",
            },
        )
        s_out, _, _ = self.client.request("POST", "/api/auth/logout", body={})
        self.assertEqual(s_out, 200)

        s_guest, guest_cart, _ = self.client.request(
            "POST",
            "/api/cart/items",
            body={"productId": 2, "size": "M", "quantity": 1},
        )
        self.assertEqual(s_guest, 200)
        self.assertEqual(guest_cart["itemCount"], 1)

    def test_login_rate_limiting(self) -> None:
        self.client.request("GET", "/api/auth/me")
        statuses = []
        for _ in range(13):
            s, _, _ = self.client.request(
                "POST",
                "/api/auth/login",
                body={"email": "nobody@example.com", "password": "WrongPassword1"},
            )
            statuses.append(s)
        self.assertIn(401, statuses)
        self.assertEqual(statuses[-1], 429)

    def test_production_https_headers_and_proxy_ip_mode(self) -> None:
        with tempfile.TemporaryDirectory() as tmp_dir:
            prod_settings = replace(
                load_settings(
                    sqlite_path_override=Path(tmp_dir) / "prod.db",
                    db_engine_override="sqlite",
                ),
                port=0,
                cookie_secure=True,
                trust_proxy=True,
            )
            prod_httpd, _ = create_server(prod_settings)
            prod_thread = threading.Thread(
                target=prod_httpd.serve_forever, daemon=True
            )
            prod_thread.start()
            try:
                prod_url = f"http://127.0.0.1:{prod_httpd.server_address[1]}"
                req = urllib.request.Request(
                    f"{prod_url}/api/auth/me",
                    headers={"X-Forwarded-For": "203.0.113.45"},
                )
                with urllib.request.urlopen(req, timeout=5) as resp:
                    self.assertEqual(resp.status, 200)
                    hsts = resp.headers.get("Strict-Transport-Security", "")
                    self.assertIn("max-age=31536000", hsts)
                    cookies = resp.headers.get_all("Set-Cookie") or []
                    self.assertTrue(cookies)
                    self.assertTrue(all("; Secure" in c for c in cookies))
            finally:
                prod_httpd.shutdown()
                prod_httpd.server_close()

    def test_auth_pages_phone_and_terms_validation(self) -> None:
        for route in ("/login", "/signup", "/terms"):
            status, payload, headers = self.client.request("GET", route)
            self.assertEqual(status, 200, f"Auth page {route} failed")
            self.assertIn("script-src 'self'", headers.get("content-security-policy", ""))
            self.assertIn("style-src 'self'", headers.get("content-security-policy", ""))
            self.assertNotIn("style=\"", payload.get("raw", ""))

        self.client.request("GET", "/api/auth/me")

        # Invalid phone rejected
        s_bad_phone, _, _ = self.client.request(
            "POST",
            "/api/auth/register",
            body={
                "fullName": "James Kumar",
                "email": "james@example.com",
                "phone": "12345",
                "password": "Password@123",
                "acceptedTerms": True,
            },
        )
        self.assertEqual(s_bad_phone, 400)

        # Explicitly unaccepted terms rejected
        s_no_terms, _, _ = self.client.request(
            "POST",
            "/api/auth/register",
            body={
                "fullName": "James Kumar",
                "email": "james@example.com",
                "phone": "9843012345",
                "password": "Password@123",
                "acceptedTerms": False,
            },
        )
        self.assertEqual(s_no_terms, 400)

        # Valid registration stores phone and returns it on login and /api/auth/me
        s_ok, reg_data, _ = self.client.request(
            "POST",
            "/api/auth/register",
            body={
                "fullName": "James Kumar",
                "email": "james@example.com",
                "phone": "9843012345",
                "password": "Password@123",
                "acceptedTerms": True,
            },
        )
        self.assertEqual(s_ok, 201)
        self.assertEqual(reg_data["user"]["phone"], "9843012345")

        s_me, me_data, _ = self.client.request("GET", "/api/auth/me")
        self.assertEqual(s_me, 200)
        self.assertEqual(me_data["user"]["phone"], "9843012345")

    def test_gemini_ai_stylist_security_fallback_and_mocked_sdk(self) -> None:
        from unittest.mock import MagicMock, patch
        from backend.ai_stylist import generate_stylist_advice, resolve_gemini_model

        self.assertEqual(resolve_gemini_model("gemini-2.0-flash"), "gemini-helium")
        self.assertEqual(resolve_gemini_model("gemini-1.5-pro"), "gemini-helium")
        self.assertEqual(resolve_gemini_model("gemini-helium"), "gemini-helium")

        self.client.request("GET", "/api/auth/me")
        s_nocsrf, _, _ = self.client.request(
            "POST",
            "/api/ai/stylist",
            body={"prompt": "Suggest a wedding watch outfit"},
            omit_csrf=True,
        )
        self.assertEqual(s_nocsrf, 403)

        s_bad, _, _ = self.client.request(
            "POST", "/api/ai/stylist", body={"prompt": "hi"}
        )
        self.assertEqual(s_bad, 400)

        s_ok, data, _ = self.client.request(
            "POST",
            "/api/ai/stylist",
            body={"prompt": "Wedding kurta with watch and formal shoes under Rs.2,000"},
        )
        self.assertEqual(s_ok, 200)
        self.assertIn(data["mode"], ("catalog-fallback", "gemini"))
        self.assertGreaterEqual(len(data["recommendations"]), 1)
        self.assertTrue(all(p["priceCents"] < 200000 for p in data["recommendations"]))

        _, catalog_resp, _ = self.client.request("GET", "/api/products")
        catalog = catalog_resp["products"]
        mock_interaction = MagicMock()
        mock_interaction.id = "int_mock_123"
        mock_interaction.output_text = json.dumps(
            {
                "reply": "Pair the Curren Chronograph Watch with formal Oxfords.",
                "recommended_slugs": [
                    "curren-emerald-chrono-watch",
                    "liberty-fortune-tan-oxford",
                    "non-existent-hallucinated-slug",
                ],
                "follow_up_hint": "Want to add a blazer?",
            }
        )
        with patch("google.genai.Client") as mock_client_cls:
            mock_client_cls.return_value.interactions.create.return_value = mock_interaction
            gem_res = generate_stylist_advice(
                "Formal watch and shoes",
                catalog,
                api_key="test_fake_key_for_unit_test",
                model="gemini-helium",
                previous_interaction_id="int_prev_1",
            )
        self.assertEqual(gem_res["mode"], "gemini")
        self.assertEqual(gem_res["interactionId"], "int_mock_123")
        self.assertEqual(
            [p["slug"] for p in gem_res["recommendations"]],
            ["curren-emerald-chrono-watch", "liberty-fortune-tan-oxford"],
        )

    def test_complete_clothes_api_endpoints(self) -> None:
        # 1. List & filter via /api/clothes
        s_all, all_data, _ = self.client.request("GET", "/api/clothes")
        self.assertEqual(s_all, 200)
        self.assertEqual(all_data["total"], 76)
        self.assertEqual(len(all_data["clothes"]), 76)

        # 2. Live DB summary counts across categories and brands
        s_sum, sum_data, _ = self.client.request("GET", "/api/clothes/summary")
        self.assertEqual(s_sum, 200)
        self.assertEqual(sum_data["totalClothes"], 76)
        self.assertEqual(len(sum_data["categories"]), 19)
        self.assertEqual(len(sum_data["brands"]), 49)

        # 3. Single cloth detail + related items + authentic specs & manufacturer info
        s_det, det_data, _ = self.client.request("GET", "/api/clothes/biba-mustard-banarasi-suit")
        self.assertEqual(s_det, 200)
        self.assertEqual(det_data["cloth"]["slug"], "biba-mustard-banarasi-suit")
        self.assertGreaterEqual(len(det_data["related"]), 1)
        specs = det_data["cloth"]["specs"]
        mfg = det_data["cloth"]["manufacturer"]
        self.assertIn("highlights", specs)
        self.assertGreaterEqual(len(specs["general"]), 10)
        self.assertEqual(mfg["legalEntity"], "BIBA Fashion Limited")
        self.assertIn("Gurugram", mfg["address"])

        # Verify category-specific Watch and Shoes specs/manufacturers
        s_w, w_data, _ = self.client.request("GET", "/api/clothes/fastrack-styler-chrono-watch")
        self.assertEqual(s_w, 200)
        self.assertEqual(w_data["cloth"]["manufacturer"]["legalEntity"], "Titan Company Limited")
        self.assertTrue(any(row["label"] == "Dial Shape" for row in w_data["cloth"]["specs"]["general"]))

        s_sh, sh_data, _ = self.client.request("GET", "/api/clothes/nike-revolution-running-shoes")
        self.assertEqual(s_sh, 200)
        self.assertEqual(sh_data["cloth"]["manufacturer"]["legalEntity"], "Nike India Pvt. Ltd.")
        self.assertTrue(any(row["label"] == "Outer Material" for row in sh_data["cloth"]["specs"]["general"]))

        # Verify newly added ASICS, SG, DSC real Indian manufacturer info
        for s_slug, expected_entity in (
            ("asics-gel-blue-runner", "ASICS India Private Limited"),
            ("sg-scorch-cricket-shoes", "Sanspareils Greenlands Private Limited (SG)"),
            ("dsc-beanz-lime-shoes", "Delux Sports India Private Limited (DSC)"),
            ("nalli-crimson-kanjeevaram-saree", "Nalli Silk Sarees Private Limited"),
            ("w-woman-crimson-festive-kurta", "TCNS Clothing Co. Limited"),
            ("veromoda-emerald-wrap-dress", "BESTSELLER Fashion India Private Limited"),
            ("only-highrise-wide-jeans", "BESTSELLER Fashion India Private Limited"),
            ("and-noir-satin-dress", "House of Anita Dongre Limited"),
            ("global-desi-indigo-kurta", "Ochre and Black Private Limited (House of Anita Dongre)"),
            ("soch-teal-anarkali-suit", "Soch Apparels Private Limited"),
            ("mango-white-poplin-shirt", "Mango Business (India) Private Limited / Punto Fa, S.L."),
            ("casio-youth-digital-sport-watch", "Casio India Co. Pvt. Ltd."),
            ("timex-marathon-digital-watch", "Timex Group India Limited"),
            ("sonata-sf-ocean-digital-watch", "Titan Company Limited"),
            ("uspolo-emerald-pique-polo", "Arvind Fashions Limited / Arvind Lifestyle Brands Ltd."),
            ("jackjones-indigo-denim-overshirt", "BESTSELLER Fashion India Private Limited"),
            ("mufti-charcoal-cargo-chinos", "Credo Brands Marketing Limited"),
            ("highlander-olive-corduroy-shirt", "Brand Studio Lifestyle Private Limited"),
            ("vanheusen-navy-flex-blazer", "Aditya Birla Fashion and Retail Limited (ABFRL)"),
        ):
            s_code, p_resp, _ = self.client.request("GET", f"/api/clothes/{s_slug}")
            self.assertEqual(s_code, 200)
            self.assertEqual(p_resp["cloth"]["manufacturer"]["legalEntity"], expected_entity)

        # 4. Non-admin cannot create or patch clothes via /api/clothes
        self.client.request("GET", "/api/auth/me")
        s_post, _, _ = self.client.request(
            "POST",
            "/api/clothes",
            body={
                "slug": "test-silk-kurti",
                "name": "Test Silk Kurti",
                "category": "Women Ethnic",
                "tagline": "Crafted weave",
                "description": "Soft silk festive kurti",
                "priceCents": 149900,
                "stock": 10,
            },
        )
        self.assertEqual(s_post, 401)

        # Promote a test user directly in DB and verify POST + PATCH /api/clothes
        self.client.request(
            "POST",
            "/api/auth/register",
            body={
                "fullName": "Store Admin",
                "email": "admin-clothes@example.com",
                "password": "AdminPassword1",
            },
        )
        with self.app.db.transaction() as tx:
            tx.execute(
                "UPDATE users SET role = 'admin' WHERE email = %s",
                ("admin-clothes@example.com",),
            )
        s_create, created_resp, _ = self.client.request(
            "POST",
            "/api/clothes",
            body={
                "slug": "admin-linen-kurta-2026",
                "name": "Admin Curated Linen Kurta",
                "brandLine": "FABINDIA",
                "category": "Men Traditional",
                "tagline": "Pure breathable flax",
                "description": "Handloom flax kurta added via /api/clothes.",
                "priceCents": 149900,
                "stock": 15,
                "featured": True,
            },
        )
        self.assertEqual(s_create, 201)
        self.assertEqual(created_resp["cloth"]["slug"], "admin-linen-kurta-2026")

        s_patch, patched_resp, _ = self.client.request(
            "PATCH",
            "/api/clothes/admin-linen-kurta-2026",
            body={"priceCents": 129900, "stock": 12, "badge": "Updated"},
        )
        self.assertEqual(s_patch, 200)
        self.assertEqual(patched_resp["cloth"]["priceCents"], 129900)
        self.assertEqual(patched_resp["cloth"]["stock"], 12)
        self.assertEqual(patched_resp["cloth"]["badge"], "Updated")


if __name__ == "__main__":
    unittest.main(verbosity=2)
