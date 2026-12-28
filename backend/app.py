"""STYLE POINT HTTP server and secure REST API."""

from __future__ import annotations

import hmac
import json
import mimetypes
import re
import secrets
from datetime import datetime, timedelta, timezone
from http import HTTPStatus
from http.cookies import SimpleCookie
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

from backend.ai_stylist import generate_stylist_advice
from backend.config import FRONTEND_DIR, Settings, load_settings
from backend.db import Database, Transaction, build_product_metadata
from backend.security import (
    POSTAL_RE,
    SECURITY_HEADERS,
    SLUG_RE,
    RateLimiter,
    generate_token,
    hash_password,
    sign_value,
    validate_email,
    validate_password,
    validate_positive_int,
    validate_text,
    verify_password,
    verify_signed_value,
)

SORT_CLAUSES: dict[str, str] = {
    "featured": "featured DESC, id ASC",
    "price_asc": "price_cents ASC, id ASC",
    "price_desc": "price_cents DESC, id ASC",
    "newest": "created_at DESC, id DESC",
}

ALLOWED_CATEGORIES = frozenset(
    {
        "Women Ethnic",
        "Women Western",
        "Men Formal & Casual",
        "Men Traditional",
        "Denim & Bottoms",
        "Active & Inners",
        "Accessories",
        "Watches",
        "Winter Store",
        "Jackets & Sweatshirts",
        "Formal Shoes",
        "Sports Shoes",
        "College & Travel Bags",
        "T-Shirts & Streetwear",
        "Women Sarees",
        "Women Shirts",
        "Women Jeans",
        "Sports Watches",
        "Men Polos & Co-Ords",
    }
)
ALLOWED_BRANDS = frozenset(
    {
        "STYLE POINTS",
        "RAYMOND",
        "MANYAVAR",
        "FABINDIA",
        "ALLEN SOLLY",
        "LEVI'S",
        "NIKE ACTIVE",
        "ZARA STUDIO",
        "H&M ESSENTIALS",
        "PETER ENGLAND",
        "BIBA",
        "PUMA SPORT",
        "FLIPKART GEN-Z MEN",
        "CURREN & LOUIS DEVIN",
        "FLIPKART WINTER STORE",
        "WROGN & METRONAUT",
        "BATA & LIBERTY",
        "AP ROYALE",
        "FASTRACK",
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
    }
)
ALLOWED_SECTIONS = frozenset({"trending", "recent", "featured"})
SPA_ROUTES = frozenset(
    {"/", "/products", "/brands", "/trending", "/blog", "/about", "/faq", "/contact"}
)
AUTH_PAGE_ROUTES: dict[str, str] = {
    "/login": "login.html",
    "/signin": "login.html",
    "/signup": "signup.html",
    "/register": "signup.html",
    "/terms": "terms.html",
}
PHONE_RE = re.compile(r"^\d{10}$")

# Pre-computed dummy scrypt hash to keep login timing uniform when email is unknown
DUMMY_PASSWORD_HASH = hash_password("StylePointDummyPass123")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _format_dt(dt: datetime, engine: str) -> str:
    if engine == "mysql":
        return dt.strftime("%Y-%m-%d %H:%M:%S")
    return dt.isoformat()


def _parse_dt(raw: Any) -> datetime:
    if isinstance(raw, datetime):
        return raw if raw.tzinfo else raw.replace(tzinfo=timezone.utc)
    text = str(raw).strip()
    if text.endswith("Z"):
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.fromisoformat(text)
    except ValueError:
        parsed = datetime.strptime(text, "%Y-%m-%d %H:%M:%S")
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=timezone.utc)


def _serialize_product(row: dict[str, Any]) -> dict[str, Any]:
    price_cents = int(row["price_cents"])
    mrp_raw = row.get("mrp_cents")
    mrp_cents = int(mrp_raw) if mrp_raw is not None else None
    discount_pct = 0
    if mrp_cents and mrp_cents > price_cents:
        discount_pct = round(((mrp_cents - price_cents) / mrp_cents) * 100)
    sizes = json.loads(row["sizes_json"])
    brand_line = row.get("brand_line") or "STYLE POINTS"
    specs_raw = row.get("specs_json")
    mfg_raw = row.get("manufacturer_json")
    if specs_raw and mfg_raw:
        specs = json.loads(specs_raw)
        manufacturer = json.loads(mfg_raw)
    else:
        specs, manufacturer = build_product_metadata(
            slug=row["slug"],
            name=row["name"],
            brand_line=brand_line,
            category=row["category"],
            tagline=row["tagline"],
            description=row["description"],
            color_name=row["color_name"],
            garment_type=row["garment_type"],
            sizes=sizes,
        )
    return {
        "id": int(row["id"]),
        "slug": row["slug"],
        "name": row["name"],
        "brandLine": brand_line,
        "category": row["category"],
        "tagline": row["tagline"],
        "description": row["description"],
        "priceCents": price_cents,
        "mrpCents": mrp_cents,
        "discountPct": discount_pct,
        "badge": row["badge"],
        "sectionTag": row.get("section_tag") or "featured",
        "colorName": row["color_name"],
        "colorHex": row["color_hex"],
        "accentHex": row["accent_hex"],
        "garmentType": row["garment_type"],
        "imageUrl": row.get("image_url"),
        "rating": round(int(row.get("rating_tenths") or 45) / 10, 1),
        "reviewsCount": int(row.get("reviews_count") or 120),
        "sizes": sizes,
        "stock": int(row["stock"]),
        "featured": bool(row["featured"]),
        "specs": specs,
        "manufacturer": manufacturer,
    }


def _compute_totals(items: list[dict[str, Any]]) -> dict[str, int]:
    subtotal = sum(int(item["price_cents"]) * int(item["quantity"]) for item in items)
    if subtotal == 0:
        return {
            "subtotalCents": 0,
            "shippingCents": 0,
            "taxCents": 0,
            "totalCents": 0,
        }
    # Free shipping over Rs.1,500 (150000 paise), otherwise Rs.99 shipping + 5% apparel GST
    shipping = 0 if subtotal >= 150000 else 9900
    tax = round(subtotal * 0.05)
    return {
        "subtotalCents": subtotal,
        "shippingCents": shipping,
        "taxCents": tax,
        "totalCents": subtotal + shipping + tax,
    }


class ApiError(Exception):
    def __init__(self, status: int, message: str) -> None:
        super().__init__(message)
        self.status = status
        self.message = message


class StylePointApp:
    """Application container holding settings, DB, and rate limiter."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings
        self.db = Database(settings)
        self.db.init_schema()
        self.rate_limiter = RateLimiter()


def create_handler(app: StylePointApp) -> type[BaseHTTPRequestHandler]:
    frontend_root = FRONTEND_DIR.resolve()

    class RequestHandler(BaseHTTPRequestHandler):
        server_version = "StylePointHTTP/1.0"
        sys_version = ""

        def log_message(self, format: str, *args: Any) -> None:
            # Keep logs concise and free of sensitive headers/tokens
            return

        def _client_ip(self) -> str:
            if app.settings.trust_proxy:
                forwarded = self.headers.get("X-Forwarded-For", "")
                if forwarded:
                    first_ip = forwarded.split(",")[0].strip()
                    if first_ip and len(first_ip) <= 64:
                        return first_ip
            return self.client_address[0] if self.client_address else "unknown"

        def _parse_cookies(self) -> dict[str, str]:
            raw = self.headers.get("Cookie", "")
            cookie = SimpleCookie()
            try:
                cookie.load(raw)
            except Exception:
                return {}
            return {k: v.value for k, v in cookie.items()}

        def _build_cookie_header(
            self, name: str, value: str, *, max_age: int | None = None
        ) -> str:
            parts = [f"{name}={value}", "Path=/", "HttpOnly", "SameSite=Lax"]
            if max_age is not None:
                parts.append(f"Max-Age={max_age}")
            if app.settings.cookie_secure:
                parts.append("Secure")
            return "; ".join(parts)

        def _send_headers(
            self,
            status: int,
            content_type: str,
            content_length: int,
            *,
            extra_cookies: list[str] | None = None,
            is_api: bool = True,
        ) -> None:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(content_length))
            for hdr, val in SECURITY_HEADERS.items():
                self.send_header(hdr, val)
            if app.settings.cookie_secure:
                self.send_header(
                    "Strict-Transport-Security",
                    "max-age=31536000; includeSubDomains",
                )
            if is_api:
                self.send_header("Cache-Control", "no-store")
            else:
                self.send_header("Cache-Control", "no-cache")
            if extra_cookies:
                for cookie_str in extra_cookies:
                    self.send_header("Set-Cookie", cookie_str)
            self.end_headers()

        def _send_json(
            self,
            status: int,
            payload: dict[str, Any],
            *,
            extra_cookies: list[str] | None = None,
        ) -> None:
            body = json.dumps(payload, separators=(",", ":")).encode("utf-8")
            self._send_headers(
                status,
                "application/json; charset=utf-8",
                len(body),
                extra_cookies=extra_cookies,
                is_api=True,
            )
            self.wfile.write(body)

        def _read_json_body(self) -> dict[str, Any]:
            raw_len = self.headers.get("Content-Length")
            if not raw_len:
                return {}
            try:
                length = int(raw_len)
            except ValueError as exc:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Invalid Content-Length") from exc
            if length < 0 or length > app.settings.max_body_bytes:
                raise ApiError(
                    HTTPStatus.REQUEST_ENTITY_TOO_LARGE, "Request payload too large"
                )
            if length == 0:
                return {}
            raw_bytes = self.rfile.read(length)
            try:
                data = json.loads(raw_bytes.decode("utf-8"))
            except (UnicodeDecodeError, json.JSONDecodeError) as exc:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Malformed JSON payload") from exc
            if not isinstance(data, dict):
                raise ApiError(HTTPStatus.BAD_REQUEST, "JSON object expected")
            return data

        def _resolve_context(
            self, tx: Transaction, *, create_guest_tokens: bool = False
        ) -> dict[str, Any]:
            cookies = self._parse_cookies()
            new_cookies: list[str] = []

            user: dict[str, Any] | None = None
            session_id = cookies.get("sp_session")
            session_csrf: str | None = None

            if session_id:
                row = tx.fetchone(
                    """
                    SELECT s.id AS session_id, s.csrf_token, s.expires_at,
                           u.id AS user_id, u.full_name, u.email, u.phone, u.role
                    FROM sessions s
                    JOIN users u ON u.id = s.user_id
                    WHERE s.id = %s
                    """,
                    (session_id,),
                )
                if row and _parse_dt(row["expires_at"]) > _utc_now():
                    user = {
                        "id": int(row["user_id"]),
                        "fullName": row["full_name"],
                        "email": row["email"],
                        "phone": row.get("phone"),
                        "role": row["role"],
                    }
                    session_csrf = row["csrf_token"]
                else:
                    if row:
                        tx.execute("DELETE FROM sessions WHERE id = %s", (session_id,))
                    new_cookies.append(self._build_cookie_header("sp_session", "", max_age=0))

            cart_token = verify_signed_value(
                cookies.get("sp_cart"), app.settings.app_secret
            )
            if not cart_token and create_guest_tokens:
                cart_token = generate_token(24)
                signed_cart = sign_value(cart_token, app.settings.app_secret)
                new_cookies.append(
                    self._build_cookie_header(
                        "sp_cart", signed_cart, max_age=60 * 60 * 24 * 30
                    )
                )

            guest_csrf = verify_signed_value(
                cookies.get("sp_csrf"), app.settings.app_secret
            )
            if not guest_csrf and create_guest_tokens and not session_csrf:
                guest_csrf = generate_token(24)
                signed_csrf = sign_value(guest_csrf, app.settings.app_secret)
                new_cookies.append(
                    self._build_cookie_header(
                        "sp_csrf", signed_csrf, max_age=60 * 60 * 24 * 7
                    )
                )

            active_csrf = session_csrf or guest_csrf
            return {
                "user": user,
                "session_id": session_id if user else None,
                "cart_token": cart_token,
                "csrf_token": active_csrf,
                "new_cookies": new_cookies,
            }

        def _require_csrf(self, ctx: dict[str, Any]) -> None:
            expected = ctx.get("csrf_token")
            provided = self.headers.get("X-CSRF-Token", "").strip()
            if not expected or not provided or not hmac.compare_digest(provided, expected):
                raise ApiError(
                    HTTPStatus.FORBIDDEN, "Missing or invalid CSRF security token"
                )

        def _fetch_cart_payload(
            self, tx: Transaction, ctx: dict[str, Any]
        ) -> dict[str, Any]:
            user = ctx["user"]
            cart_token = ctx["cart_token"]
            if user:
                rows = tx.fetchall(
                    """
                    SELECT ci.id, ci.product_id, ci.size, ci.quantity,
                           p.slug, p.name, p.category, p.price_cents,
                           p.color_name, p.color_hex, p.accent_hex, p.garment_type, p.image_url, p.stock
                    FROM cart_items ci
                    JOIN products p ON p.id = ci.product_id
                    WHERE ci.user_id = %s
                    ORDER BY ci.id ASC
                    """,
                    (user["id"],),
                )
            elif cart_token:
                rows = tx.fetchall(
                    """
                    SELECT ci.id, ci.product_id, ci.size, ci.quantity,
                           p.slug, p.name, p.category, p.price_cents,
                           p.color_name, p.color_hex, p.accent_hex, p.garment_type, p.image_url, p.stock
                    FROM cart_items ci
                    JOIN products p ON p.id = ci.product_id
                    WHERE ci.cart_token = %s AND ci.user_id IS NULL
                    ORDER BY ci.id ASC
                    """,
                    (cart_token,),
                )
            else:
                rows = []

            totals = _compute_totals(rows)
            items = [
                {
                    "id": int(r["id"]),
                    "productId": int(r["product_id"]),
                    "slug": r["slug"],
                    "name": r["name"],
                    "category": r["category"],
                    "size": r["size"],
                    "quantity": int(r["quantity"]),
                    "priceCents": int(r["price_cents"]),
                    "lineTotalCents": int(r["price_cents"]) * int(r["quantity"]),
                    "colorName": r["color_name"],
                    "colorHex": r["color_hex"],
                    "accentHex": r["accent_hex"],
                    "garmentType": r["garment_type"],
                    "imageUrl": r.get("image_url"),
                    "stock": int(r["stock"]),
                }
                for r in rows
            ]
            return {
                "items": items,
                "itemCount": sum(i["quantity"] for i in items),
                **totals,
            }

        def _merge_guest_cart_into_user(
            self, tx: Transaction, cart_token: str | None, user_id: int
        ) -> None:
            if not cart_token:
                return
            guest_rows = tx.fetchall(
                """
                SELECT ci.id, ci.product_id, ci.size, ci.quantity, p.stock
                FROM cart_items ci
                JOIN products p ON p.id = ci.product_id
                WHERE ci.cart_token = %s AND ci.user_id IS NULL
                """,
                (cart_token,),
            )
            for grow in guest_rows:
                existing = tx.fetchone(
                    """
                    SELECT id, quantity FROM cart_items
                    WHERE user_id = %s AND product_id = %s AND size = %s
                    """,
                    (user_id, grow["product_id"], grow["size"]),
                )
                if existing:
                    merged_qty = min(
                        int(existing["quantity"]) + int(grow["quantity"]),
                        int(grow["stock"]),
                        20,
                    )
                    tx.execute(
                        "UPDATE cart_items SET quantity = %s WHERE id = %s",
                        (merged_qty, existing["id"]),
                    )
                    tx.execute("DELETE FROM cart_items WHERE id = %s", (grow["id"],))
                else:
                    tx.execute(
                        "UPDATE cart_items SET user_id = %s WHERE id = %s",
                        (user_id, grow["id"]),
                    )

        def _create_user_session(
            self, tx: Transaction, user_id: int
        ) -> tuple[str, str, list[str]]:
            session_id = generate_token(32)
            csrf_token = generate_token(24)
            expires = _utc_now() + timedelta(hours=app.settings.session_ttl_hours)
            tx.execute(
                """
                INSERT INTO sessions (id, user_id, csrf_token, expires_at)
                VALUES (%s, %s, %s, %s)
                """,
                (
                    session_id,
                    user_id,
                    csrf_token,
                    _format_dt(expires, app.db.engine),
                ),
            )
            cookies = [
                self._build_cookie_header(
                    "sp_session",
                    session_id,
                    max_age=app.settings.session_ttl_hours * 3600,
                )
            ]
            return session_id, csrf_token, cookies

        def _serve_static(self, rel_path: str) -> None:
            clean = rel_path.lstrip("/") or "index.html"
            if "\\" in clean or "\x00" in clean:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid path"})
                return
            candidate = (frontend_root / clean).resolve()
            if frontend_root not in candidate.parents and candidate != frontend_root:
                self._send_json(HTTPStatus.FORBIDDEN, {"error": "Access denied"})
                return
            if not candidate.is_file():
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "File not found"})
                return
            mime_type, _ = mimetypes.guess_type(str(candidate))
            if candidate.suffix == ".js":
                mime_type = "application/javascript; charset=utf-8"
            elif candidate.suffix == ".css":
                mime_type = "text/css; charset=utf-8"
            elif candidate.suffix == ".html":
                mime_type = "text/html; charset=utf-8"
            elif candidate.suffix == ".webmanifest":
                mime_type = "application/manifest+json; charset=utf-8"
            elif not mime_type:
                mime_type = "application/octet-stream"

            data = candidate.read_bytes()
            self._send_headers(HTTPStatus.OK, mime_type, len(data), is_api=False)
            self.wfile.write(data)

        def _handle_api(self, method: str) -> None:
            parsed = urlparse(self.path)
            path = parsed.path
            query = parse_qs(parsed.query)

            try:
                if method == "GET" and path == "/api/health":
                    self._send_json(
                        HTTPStatus.OK,
                        {"ok": True, "engine": app.db.engine, "store": "STYLE POINT"},
                    )
                    return

                if method == "GET" and (path == "/api/products" or path == "/api/clothes"):
                    self._handle_list_products(query)
                    return

                if method == "GET" and path == "/api/clothes/summary":
                    self._handle_clothes_summary()
                    return

                if method == "GET" and path == "/api/categories":
                    self._handle_list_categories()
                    return

                if method == "GET" and path == "/api/brands":
                    self._handle_list_brands()
                    return

                if method == "GET" and path.startswith("/api/products/"):
                    slug = path[len("/api/products/") :].strip("/")
                    self._handle_get_product(slug)
                    return

                if method == "GET" and path.startswith("/api/clothes/"):
                    slug = path[len("/api/clothes/") :].strip("/")
                    self._handle_get_product(slug)
                    return

                if method == "POST" and path == "/api/clothes":
                    self._handle_admin_create_product()
                    return

                if method == "PATCH" and path.startswith("/api/clothes/"):
                    slug = path[len("/api/clothes/") :].strip("/")
                    self._handle_admin_update_cloth(slug)
                    return

                if method == "GET" and path == "/api/auth/me":
                    with app.db.transaction() as tx:
                        ctx = self._resolve_context(tx, create_guest_tokens=True)
                        self._send_json(
                            HTTPStatus.OK,
                            {"user": ctx["user"], "csrfToken": ctx["csrf_token"]},
                            extra_cookies=ctx["new_cookies"],
                        )
                    return

                if method == "POST" and path == "/api/auth/register":
                    self._handle_register()
                    return

                if method == "POST" and path == "/api/auth/login":
                    self._handle_login()
                    return

                if method == "POST" and path == "/api/auth/logout":
                    self._handle_logout()
                    return

                if method == "GET" and path == "/api/cart":
                    with app.db.transaction() as tx:
                        ctx = self._resolve_context(tx, create_guest_tokens=True)
                        payload = self._fetch_cart_payload(tx, ctx)
                        payload["csrfToken"] = ctx["csrf_token"]
                        self._send_json(
                            HTTPStatus.OK, payload, extra_cookies=ctx["new_cookies"]
                        )
                    return

                if method == "POST" and path == "/api/cart/items":
                    self._handle_add_cart_item()
                    return

                if method == "PATCH" and path.startswith("/api/cart/items/"):
                    raw_id = path[len("/api/cart/items/") :].strip("/")
                    self._handle_update_cart_item(raw_id)
                    return

                if method == "DELETE" and path.startswith("/api/cart/items/"):
                    raw_id = path[len("/api/cart/items/") :].strip("/")
                    self._handle_delete_cart_item(raw_id)
                    return

                if method == "POST" and path == "/api/orders":
                    self._handle_create_order()
                    return

                if method == "GET" and path == "/api/orders":
                    self._handle_list_orders()
                    return

                if method == "POST" and path == "/api/admin/products":
                    self._handle_admin_create_product()
                    return

                if method == "POST" and path == "/api/newsletter":
                    self._handle_newsletter()
                    return

                if method == "POST" and path == "/api/contact":
                    self._handle_contact()
                    return

                if method == "POST" and path == "/api/ai/stylist":
                    self._handle_ai_stylist()
                    return

                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Endpoint not found"})
            except ApiError as err:
                self._send_json(err.status, {"error": err.message})
            except Exception:
                self._send_json(
                    HTTPStatus.INTERNAL_SERVER_ERROR,
                    {"error": "An unexpected server error occurred"},
                )

        def _handle_list_categories(self) -> None:
            with app.db.transaction() as tx:
                rows = tx.fetchall(
                    "SELECT id, slug, name, subtitle, garment_type, image_url, display_order "
                    "FROM categories ORDER BY display_order ASC, id ASC"
                )
            self._send_json(
                HTTPStatus.OK,
                {
                    "categories": [
                        {
                            "id": int(r["id"]),
                            "slug": r["slug"],
                            "name": r["name"],
                            "subtitle": r["subtitle"],
                            "garmentType": r["garment_type"],
                            "imageUrl": r["image_url"],
                            "displayOrder": int(r["display_order"]),
                        }
                        for r in rows
                    ]
                },
            )

        def _handle_list_brands(self) -> None:
            with app.db.transaction() as tx:
                rows = tx.fetchall(
                    "SELECT id, slug, name, tagline, description, official_url, site_label "
                    "FROM brands WHERE is_active = 1 ORDER BY id ASC"
                )
            self._send_json(
                HTTPStatus.OK,
                {
                    "brands": [
                        {
                            "id": int(r["id"]),
                            "slug": r["slug"],
                            "name": r["name"],
                            "tagline": r["tagline"],
                            "description": r["description"],
                            "officialUrl": r["official_url"],
                            "siteLabel": r["site_label"],
                        }
                        for r in rows
                    ]
                },
            )

        def _handle_list_products(self, query: dict[str, list[str]]) -> None:
            where_clauses: list[str] = ["is_active = 1"]
            params: list[Any] = []

            category = (query.get("category", [""])[0] or "").strip()
            if category and category != "All":
                if category not in ALLOWED_CATEGORIES:
                    raise ApiError(HTTPStatus.BAD_REQUEST, "Unknown product category")
                where_clauses.append("category = %s")
                params.append(category)

            brand = (query.get("brand", [""])[0] or "").strip()
            if brand and brand != "All":
                if brand not in ALLOWED_BRANDS:
                    raise ApiError(HTTPStatus.BAD_REQUEST, "Unknown brand collection")
                where_clauses.append("brand_line = %s")
                params.append(brand)

            section = (query.get("section", [""])[0] or "").strip().lower()
            if section:
                if section not in ALLOWED_SECTIONS:
                    raise ApiError(HTTPStatus.BAD_REQUEST, "Unknown showcase section")
                where_clauses.append("section_tag = %s")
                params.append(section)

            max_price_raw = (query.get("maxPrice", [""])[0] or "").strip()
            if max_price_raw:
                max_price = validate_positive_int(
                    max_price_raw, min_val=100, max_val=50_000_000
                )
                if max_price is None:
                    raise ApiError(HTTPStatus.BAD_REQUEST, "Invalid maxPrice filter")
                where_clauses.append("price_cents <= %s")
                params.append(max_price)

            search = (query.get("q", [""])[0] or "").strip()
            if search:
                if len(search) > 80:
                    raise ApiError(HTTPStatus.BAD_REQUEST, "Search query too long")
                escaped = (
                    search.replace("!", "!!")
                    .replace("%", "!%")
                    .replace("_", "!_")
                )
                like_pattern = f"%{escaped}%"
                where_clauses.append(
                    "(LOWER(name) LIKE LOWER(%s) ESCAPE '!' "
                    "OR LOWER(tagline) LIKE LOWER(%s) ESCAPE '!' "
                    "OR LOWER(brand_line) LIKE LOWER(%s) ESCAPE '!' "
                    "OR LOWER(category) LIKE LOWER(%s) ESCAPE '!')"
                )
                params.extend([like_pattern, like_pattern, like_pattern, like_pattern])

            featured = (query.get("featured", [""])[0] or "").strip().lower()
            if featured in {"1", "true"}:
                where_clauses.append("featured = 1")

            sort_key = (query.get("sort", ["featured"])[0] or "featured").strip()
            order_by = SORT_CLAUSES.get(sort_key)
            if not order_by:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Invalid sort option")

            where_sql = f"WHERE {' AND '.join(where_clauses)}" if where_clauses else ""
            sql = f"SELECT * FROM products {where_sql} ORDER BY {order_by}"

            with app.db.transaction() as tx:
                rows = tx.fetchall(sql, tuple(params))
            serialized = [_serialize_product(r) for r in rows]
            self._send_json(
                HTTPStatus.OK,
                {
                    "clothes": serialized,
                    "products": serialized,
                    "total": len(serialized),
                },
            )

        def _handle_clothes_summary(self) -> None:
            with app.db.transaction() as tx:
                cat_rows = tx.fetchall(
                    """
                    SELECT category, COUNT(*) AS item_count,
                           MIN(price_cents) AS min_price_cents,
                           MAX(price_cents) AS max_price_cents
                    FROM products
                    WHERE is_active = 1
                    GROUP BY category
                    ORDER BY MIN(id) ASC
                    """
                )
                brand_rows = tx.fetchall(
                    """
                    SELECT brand_line, COUNT(*) AS item_count,
                           MIN(price_cents) AS min_price_cents,
                           MAX(price_cents) AS max_price_cents
                    FROM products
                    WHERE is_active = 1
                    GROUP BY brand_line
                    ORDER BY MIN(id) ASC
                    """
                )
                tot_row = tx.fetchone(
                    "SELECT COUNT(*) AS total_clothes FROM products WHERE is_active = 1"
                )
            self._send_json(
                HTTPStatus.OK,
                {
                    "totalClothes": int((tot_row or {}).get("total_clothes") or 0),
                    "categories": [
                        {
                            "category": r["category"],
                            "count": int(r["item_count"]),
                            "minPriceCents": int(r["min_price_cents"] or 0),
                            "maxPriceCents": int(r["max_price_cents"] or 0),
                        }
                        for r in cat_rows
                    ],
                    "brands": [
                        {
                            "brand": r["brand_line"],
                            "count": int(r["item_count"]),
                            "minPriceCents": int(r["min_price_cents"] or 0),
                            "maxPriceCents": int(r["max_price_cents"] or 0),
                        }
                        for r in brand_rows
                    ],
                },
            )

        def _handle_get_product(self, slug: str) -> None:
            if not SLUG_RE.match(slug):
                raise ApiError(HTTPStatus.BAD_REQUEST, "Invalid product identifier")
            with app.db.transaction() as tx:
                row = tx.fetchone(
                    "SELECT * FROM products WHERE slug = %s AND is_active = 1", (slug,)
                )
                if not row:
                    raise ApiError(HTTPStatus.NOT_FOUND, "Product not found")
                related_rows = tx.fetchall(
                    """
                    SELECT * FROM products
                    WHERE is_active = 1
                      AND id != %s
                      AND (category = %s OR brand_line = %s)
                    ORDER BY CASE WHEN category = %s THEN 0 ELSE 1 END, featured DESC, id ASC
                    LIMIT 4
                    """,
                    (row["id"], row["category"], row["brand_line"], row["category"]),
                )
            product = _serialize_product(row)
            related = [_serialize_product(r) for r in related_rows]
            self._send_json(
                HTTPStatus.OK,
                {"cloth": product, "product": product, "related": related},
            )

        def _handle_register(self) -> None:
            if not app.rate_limiter.allow(
                "register", self._client_ip(), limit=10, window_seconds=60
            ):
                raise ApiError(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    "Too many registration attempts. Please wait a minute.",
                )

            body = self._read_json_body()
            full_name = validate_text(body.get("fullName"), min_len=2, max_len=120)
            email = validate_email(body.get("email"))
            password = validate_password(body.get("password"))
            raw_phone = body.get("phone")
            phone: str | None = None
            if raw_phone not in (None, ""):
                if not isinstance(raw_phone, str) or not PHONE_RE.match(raw_phone.strip()):
                    raise ApiError(
                        HTTPStatus.BAD_REQUEST, "Phone number must be exactly 10 digits"
                    )
                phone = raw_phone.strip()

            accepted_terms_raw = body.get("acceptedTerms")
            if accepted_terms_raw is False:
                raise ApiError(
                    HTTPStatus.BAD_REQUEST, "You must accept the Terms & Conditions"
                )
            accepted_terms_at = (
                _format_dt(_utc_now(), app.db.engine)
                if accepted_terms_raw is True
                else None
            )

            if not full_name:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Full name is required (2-120 chars)")
            if not email:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Valid email address is required")
            if not password:
                raise ApiError(
                    HTTPStatus.BAD_REQUEST,
                    "Password must be 8-128 characters with at least one letter and one number",
                )

            pw_hash = hash_password(password)
            with app.db.transaction() as tx:
                ctx = self._resolve_context(tx, create_guest_tokens=True)
                self._require_csrf(ctx)

                existing = tx.fetchone("SELECT id FROM users WHERE email = %s", (email,))
                if existing:
                    raise ApiError(
                        HTTPStatus.CONFLICT, "An account with this email already exists"
                    )

                tx.execute(
                    """
                    INSERT INTO users (full_name, email, phone, accepted_terms_at, password_hash, role)
                    VALUES (%s, %s, %s, %s, %s, 'customer')
                    """,
                    (full_name, email, phone, accepted_terms_at, pw_hash),
                )
                user_id = tx.lastrowid
                self._merge_guest_cart_into_user(tx, ctx["cart_token"], user_id)
                _, csrf_token, session_cookies = self._create_user_session(tx, user_id)

                user_obj = {
                    "id": user_id,
                    "fullName": full_name,
                    "email": email,
                    "phone": phone,
                    "role": "customer",
                }
                self._send_json(
                    HTTPStatus.CREATED,
                    {"user": user_obj, "csrfToken": csrf_token},
                    extra_cookies=ctx["new_cookies"] + session_cookies,
                )

        def _handle_login(self) -> None:
            if not app.rate_limiter.allow(
                "login", self._client_ip(), limit=12, window_seconds=60
            ):
                raise ApiError(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    "Too many login attempts. Please wait a minute.",
                )

            body = self._read_json_body()
            email = validate_email(body.get("email"))
            password = body.get("password")
            if (
                not email
                or not isinstance(password, str)
                or not password
                or len(password) > 128
            ):
                raise ApiError(HTTPStatus.BAD_REQUEST, "Email and password are required")

            with app.db.transaction() as tx:
                ctx = self._resolve_context(tx, create_guest_tokens=True)
                self._require_csrf(ctx)

                user_row = tx.fetchone(
                    "SELECT id, full_name, email, phone, password_hash, role FROM users WHERE email = %s",
                    (email,),
                )
                if not user_row:
                    verify_password(password, DUMMY_PASSWORD_HASH)
                    raise ApiError(HTTPStatus.UNAUTHORIZED, "Invalid email or password")

                if not verify_password(password, user_row["password_hash"]):
                    raise ApiError(HTTPStatus.UNAUTHORIZED, "Invalid email or password")

                if ctx["session_id"]:
                    tx.execute("DELETE FROM sessions WHERE id = %s", (ctx["session_id"],))

                user_id = int(user_row["id"])
                self._merge_guest_cart_into_user(tx, ctx["cart_token"], user_id)
                _, csrf_token, session_cookies = self._create_user_session(tx, user_id)

                user_obj = {
                    "id": user_id,
                    "fullName": user_row["full_name"],
                    "email": user_row["email"],
                    "phone": user_row.get("phone"),
                    "role": user_row["role"],
                }
                self._send_json(
                    HTTPStatus.OK,
                    {"user": user_obj, "csrfToken": csrf_token},
                    extra_cookies=ctx["new_cookies"] + session_cookies,
                )

        def _handle_logout(self) -> None:
            with app.db.transaction() as tx:
                ctx = self._resolve_context(tx, create_guest_tokens=True)
                self._require_csrf(ctx)
                if ctx["session_id"]:
                    tx.execute("DELETE FROM sessions WHERE id = %s", (ctx["session_id"],))
                guest_csrf = generate_token(24)
                signed_csrf = sign_value(guest_csrf, app.settings.app_secret)
                fresh_cart = generate_token(24)
                signed_cart = sign_value(fresh_cart, app.settings.app_secret)
                cookies = [
                    self._build_cookie_header("sp_session", "", max_age=0),
                    self._build_cookie_header(
                        "sp_csrf", signed_csrf, max_age=60 * 60 * 24 * 7
                    ),
                    self._build_cookie_header(
                        "sp_cart", signed_cart, max_age=60 * 60 * 24 * 30
                    ),
                ]
                self._send_json(
                    HTTPStatus.OK,
                    {"user": None, "csrfToken": guest_csrf},
                    extra_cookies=cookies,
                )

        def _handle_add_cart_item(self) -> None:
            body = self._read_json_body()
            product_id = validate_positive_int(
                body.get("productId"), min_val=1, max_val=10_000_000
            )
            quantity = validate_positive_int(body.get("quantity", 1), min_val=1, max_val=20)
            size = validate_text(body.get("size"), min_len=1, max_len=16)

            if not product_id or not quantity or not size:
                raise ApiError(
                    HTTPStatus.BAD_REQUEST, "Valid productId, size, and quantity are required"
                )

            with app.db.transaction() as tx:
                ctx = self._resolve_context(tx, create_guest_tokens=True)
                self._require_csrf(ctx)

                product = tx.fetchone(
                    "SELECT id, sizes_json, stock FROM products WHERE id = %s",
                    (product_id,),
                )
                if not product:
                    raise ApiError(HTTPStatus.NOT_FOUND, "Product not found")

                valid_sizes = json.loads(product["sizes_json"])
                if size not in valid_sizes:
                    raise ApiError(HTTPStatus.BAD_REQUEST, "Selected size is unavailable")

                stock = int(product["stock"])
                if stock <= 0:
                    raise ApiError(HTTPStatus.CONFLICT, "This item is currently out of stock")

                user_id = ctx["user"]["id"] if ctx["user"] else None
                cart_token = ctx["cart_token"]

                if user_id:
                    existing = tx.fetchone(
                        """
                        SELECT id, quantity FROM cart_items
                        WHERE user_id = %s AND product_id = %s AND size = %s
                        """,
                        (user_id, product_id, size),
                    )
                else:
                    existing = tx.fetchone(
                        """
                        SELECT id, quantity FROM cart_items
                        WHERE cart_token = %s AND user_id IS NULL AND product_id = %s AND size = %s
                        """,
                        (cart_token, product_id, size),
                    )

                new_qty = (int(existing["quantity"]) if existing else 0) + quantity
                if new_qty > 20:
                    raise ApiError(
                        HTTPStatus.BAD_REQUEST, "Maximum 20 units per item in bag"
                    )
                if new_qty > stock:
                    raise ApiError(
                        HTTPStatus.CONFLICT, f"Only {stock} units available in stock"
                    )

                if existing:
                    tx.execute(
                        "UPDATE cart_items SET quantity = %s WHERE id = %s",
                        (new_qty, existing["id"]),
                    )
                else:
                    tx.execute(
                        """
                        INSERT INTO cart_items (cart_token, user_id, product_id, size, quantity)
                        VALUES (%s, %s, %s, %s, %s)
                        """,
                        (cart_token, user_id, product_id, size, new_qty),
                    )

                payload = self._fetch_cart_payload(tx, ctx)
                self._send_json(
                    HTTPStatus.OK, payload, extra_cookies=ctx["new_cookies"]
                )

        def _handle_update_cart_item(self, raw_id: str) -> None:
            item_id = validate_positive_int(raw_id, min_val=1, max_val=10_000_000)
            if not item_id:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Invalid cart item id")

            body = self._read_json_body()
            quantity = validate_positive_int(body.get("quantity"), min_val=1, max_val=20)
            if not quantity:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Quantity must be between 1 and 20")

            with app.db.transaction() as tx:
                ctx = self._resolve_context(tx, create_guest_tokens=False)
                self._require_csrf(ctx)

                item = self._load_owned_cart_item(tx, ctx, item_id)
                if quantity > int(item["stock"]):
                    raise ApiError(
                        HTTPStatus.CONFLICT,
                        f"Only {int(item['stock'])} units available in stock",
                    )

                tx.execute(
                    "UPDATE cart_items SET quantity = %s WHERE id = %s",
                    (quantity, item_id),
                )
                payload = self._fetch_cart_payload(tx, ctx)
                self._send_json(HTTPStatus.OK, payload)

        def _handle_delete_cart_item(self, raw_id: str) -> None:
            item_id = validate_positive_int(raw_id, min_val=1, max_val=10_000_000)
            if not item_id:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Invalid cart item id")

            with app.db.transaction() as tx:
                ctx = self._resolve_context(tx, create_guest_tokens=False)
                self._require_csrf(ctx)
                self._load_owned_cart_item(tx, ctx, item_id)
                tx.execute("DELETE FROM cart_items WHERE id = %s", (item_id,))
                payload = self._fetch_cart_payload(tx, ctx)
                self._send_json(HTTPStatus.OK, payload)

        def _load_owned_cart_item(
            self, tx: Transaction, ctx: dict[str, Any], item_id: int
        ) -> dict[str, Any]:
            user = ctx["user"]
            cart_token = ctx["cart_token"]
            if user:
                row = tx.fetchone(
                    """
                    SELECT ci.id, p.stock
                    FROM cart_items ci
                    JOIN products p ON p.id = ci.product_id
                    WHERE ci.id = %s AND ci.user_id = %s
                    """,
                    (item_id, user["id"]),
                )
            elif cart_token:
                row = tx.fetchone(
                    """
                    SELECT ci.id, p.stock
                    FROM cart_items ci
                    JOIN products p ON p.id = ci.product_id
                    WHERE ci.id = %s AND ci.cart_token = %s AND ci.user_id IS NULL
                    """,
                    (item_id, cart_token),
                )
            else:
                row = None
            if not row:
                raise ApiError(HTTPStatus.NOT_FOUND, "Cart item not found")
            return row

        def _handle_create_order(self) -> None:
            body = self._read_json_body()
            customer_name = validate_text(
                body.get("customerName"), min_len=2, max_len=120
            )
            customer_email = validate_email(body.get("customerEmail"))
            shipping_address = validate_text(
                body.get("shippingAddress"), min_len=5, max_len=300
            )
            city = validate_text(body.get("city"), min_len=2, max_len=100)
            postal_code = validate_text(body.get("postalCode"), min_len=3, max_len=20)

            if not customer_name:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Full name is required")
            if not customer_email:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Valid email is required")
            if not shipping_address:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Shipping address is required")
            if not city:
                raise ApiError(HTTPStatus.BAD_REQUEST, "City is required")
            if not postal_code or not POSTAL_RE.match(postal_code):
                raise ApiError(HTTPStatus.BAD_REQUEST, "Valid postal code is required")

            with app.db.transaction() as tx:
                ctx = self._resolve_context(tx, create_guest_tokens=False)
                self._require_csrf(ctx)

                user = ctx["user"]
                cart_token = ctx["cart_token"]
                if user:
                    cart_rows = tx.fetchall(
                        """
                        SELECT ci.id, ci.product_id, ci.size, ci.quantity,
                               p.name, p.price_cents, p.stock
                        FROM cart_items ci
                        JOIN products p ON p.id = ci.product_id
                        WHERE ci.user_id = %s
                        """,
                        (user["id"],),
                    )
                elif cart_token:
                    cart_rows = tx.fetchall(
                        """
                        SELECT ci.id, ci.product_id, ci.size, ci.quantity,
                               p.name, p.price_cents, p.stock
                        FROM cart_items ci
                        JOIN products p ON p.id = ci.product_id
                        WHERE ci.cart_token = %s AND ci.user_id IS NULL
                        """,
                        (cart_token,),
                    )
                else:
                    cart_rows = []

                if not cart_rows:
                    raise ApiError(HTTPStatus.BAD_REQUEST, "Your shopping bag is empty")

                for item in cart_rows:
                    updated = tx.execute(
                        """
                        UPDATE products
                        SET stock = stock - %s
                        WHERE id = %s AND stock >= %s
                        """,
                        (item["quantity"], item["product_id"], item["quantity"]),
                    )
                    if updated != 1:
                        raise ApiError(
                            HTTPStatus.CONFLICT,
                            f"Insufficient stock for {item['name']}",
                        )

                totals = _compute_totals(cart_rows)
                order_number = f"SP-{secrets.token_hex(4).upper()}"
                user_id = user["id"] if user else None

                tx.execute(
                    """
                    INSERT INTO orders (
                      order_number, user_id, customer_name, customer_email,
                      shipping_address, city, postal_code,
                      subtotal_cents, shipping_cents, tax_cents, total_cents, status
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, 'confirmed')
                    """,
                    (
                        order_number,
                        user_id,
                        customer_name,
                        customer_email,
                        shipping_address,
                        city,
                        postal_code,
                        totals["subtotalCents"],
                        totals["shippingCents"],
                        totals["taxCents"],
                        totals["totalCents"],
                    ),
                )
                order_id = tx.lastrowid

                for item in cart_rows:
                    tx.execute(
                        """
                        INSERT INTO order_items (
                          order_id, product_id, product_name, size, quantity, unit_price_cents
                        ) VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (
                            order_id,
                            item["product_id"],
                            item["name"],
                            item["size"],
                            item["quantity"],
                            item["price_cents"],
                        ),
                    )

                if user:
                    tx.execute(
                        "DELETE FROM cart_items WHERE user_id = %s", (user["id"],)
                    )
                else:
                    tx.execute(
                        "DELETE FROM cart_items WHERE cart_token = %s AND user_id IS NULL",
                        (cart_token,),
                    )

                self._send_json(
                    HTTPStatus.CREATED,
                    {
                        "order": {
                            "orderNumber": order_number,
                            "status": "confirmed",
                            "customerName": customer_name,
                            "customerEmail": customer_email,
                            **totals,
                            "items": [
                                {
                                    "productName": item["name"],
                                    "size": item["size"],
                                    "quantity": int(item["quantity"]),
                                    "unitPriceCents": int(item["price_cents"]),
                                }
                                for item in cart_rows
                            ],
                        }
                    },
                )

        def _handle_list_orders(self) -> None:
            with app.db.transaction() as tx:
                ctx = self._resolve_context(tx, create_guest_tokens=False)
                if not ctx["user"]:
                    raise ApiError(
                        HTTPStatus.UNAUTHORIZED, "Please sign in to view your orders"
                    )
                orders = tx.fetchall(
                    """
                    SELECT id, order_number, subtotal_cents, shipping_cents, tax_cents,
                           total_cents, status, created_at
                    FROM orders
                    WHERE user_id = %s
                    ORDER BY id DESC
                    LIMIT 25
                    """,
                    (ctx["user"]["id"],),
                )
                result = []
                for o in orders:
                    items = tx.fetchall(
                        """
                        SELECT product_name, size, quantity, unit_price_cents
                        FROM order_items
                        WHERE order_id = %s
                        """,
                        (o["id"],),
                    )
                    result.append(
                        {
                            "orderNumber": o["order_number"],
                            "status": o["status"],
                            "subtotalCents": int(o["subtotal_cents"]),
                            "shippingCents": int(o["shipping_cents"]),
                            "taxCents": int(o["tax_cents"]),
                            "totalCents": int(o["total_cents"]),
                            "createdAt": str(o["created_at"]),
                            "items": [
                                {
                                    "productName": it["product_name"],
                                    "size": it["size"],
                                    "quantity": int(it["quantity"]),
                                    "unitPriceCents": int(it["unit_price_cents"]),
                                }
                                for it in items
                            ],
                        }
                    )
            self._send_json(HTTPStatus.OK, {"orders": result})

        def _handle_admin_create_product(self) -> None:
            body = self._read_json_body()
            with app.db.transaction() as tx:
                ctx = self._resolve_context(tx, create_guest_tokens=False)
                self._require_csrf(ctx)
                if not ctx["user"]:
                    raise ApiError(HTTPStatus.UNAUTHORIZED, "Authentication required")
                if ctx["user"]["role"] != "admin":
                    raise ApiError(HTTPStatus.FORBIDDEN, "Admin privileges required")

                slug = validate_text(body.get("slug"), min_len=2, max_len=120)
                name = validate_text(body.get("name"), min_len=2, max_len=160)
                category = validate_text(body.get("category"), min_len=2, max_len=60)
                tagline = validate_text(body.get("tagline"), min_len=2, max_len=200)
                description = validate_text(
                    body.get("description"), min_len=5, max_len=1000
                )
                price_cents = validate_positive_int(
                    body.get("priceCents"), min_val=100, max_val=10_000_000
                )
                stock = validate_positive_int(
                    body.get("stock", 10), min_val=0, max_val=100_000
                )
                if (
                    not slug
                    or not SLUG_RE.match(slug)
                    or not name
                    or category not in ALLOWED_CATEGORIES
                    or not tagline
                    or not description
                    or price_cents is None
                    or stock is None
                ):
                    raise ApiError(HTTPStatus.BAD_REQUEST, "Invalid product payload")

                color_hex = str(body.get("colorHex", "#1e293b"))
                accent_hex = str(body.get("accentHex", "#38bdf8"))
                if not re.match(r"^#[0-9A-Fa-f]{6}$", color_hex) or not re.match(
                    r"^#[0-9A-Fa-f]{6}$", accent_hex
                ):
                    raise ApiError(HTTPStatus.BAD_REQUEST, "Invalid hex color")

                brand_line = validate_text(
                    body.get("brandLine", "STYLE POINTS"), min_len=2, max_len=60
                )
                if brand_line not in ALLOWED_BRANDS:
                    brand_line = "STYLE POINTS"

                tx.execute(
                    """
                    INSERT INTO products (
                      slug, name, brand_line, category, tagline, description, price_cents,
                      badge, color_name, color_hex, accent_hex, garment_type,
                      sizes_json, stock, featured
                    ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    """,
                    (
                        slug,
                        name,
                        brand_line,
                        category,
                        tagline,
                        description,
                        price_cents,
                        validate_text(body.get("badge"), min_len=1, max_len=40),
                        validate_text(body.get("colorName"), min_len=2, max_len=60)
                        or "Midnight",
                        color_hex,
                        accent_hex,
                        "tee",
                        json.dumps(["XS", "S", "M", "L", "XL"]),
                        stock,
                        1 if body.get("featured") else 0,
                    ),
                )
                row = tx.fetchone("SELECT * FROM products WHERE id = %s", (tx.lastrowid,))
                created = _serialize_product(row)
                self._send_json(
                    HTTPStatus.CREATED, {"cloth": created, "product": created}
                )

        def _handle_admin_update_cloth(self, slug: str) -> None:
            if not SLUG_RE.match(slug):
                raise ApiError(HTTPStatus.BAD_REQUEST, "Invalid product identifier")
            body = self._read_json_body()
            with app.db.transaction() as tx:
                ctx = self._resolve_context(tx, create_guest_tokens=False)
                self._require_csrf(ctx)
                if not ctx["user"]:
                    raise ApiError(HTTPStatus.UNAUTHORIZED, "Authentication required")
                if ctx["user"]["role"] != "admin":
                    raise ApiError(HTTPStatus.FORBIDDEN, "Admin privileges required")

                existing = tx.fetchone(
                    "SELECT * FROM products WHERE slug = %s", (slug,)
                )
                if not existing:
                    raise ApiError(HTTPStatus.NOT_FOUND, "Cloth not found")

                updates: list[str] = []
                params: list[Any] = []
                if "priceCents" in body:
                    price_cents = validate_positive_int(
                        body.get("priceCents"), min_val=100, max_val=200000
                    )
                    if price_cents is None:
                        raise ApiError(HTTPStatus.BAD_REQUEST, "Invalid priceCents (must be Rs.1 to Rs.2,000)")
                    updates.append("price_cents = %s")
                    params.append(price_cents)
                if "stock" in body:
                    stock_val = validate_positive_int(
                        body.get("stock"), min_val=0, max_val=100_000
                    )
                    if stock_val is None:
                        raise ApiError(HTTPStatus.BAD_REQUEST, "Invalid stock value")
                    updates.append("stock = %s")
                    params.append(stock_val)
                if "tagline" in body:
                    tagline = validate_text(body.get("tagline"), min_len=2, max_len=200)
                    if not tagline:
                        raise ApiError(HTTPStatus.BAD_REQUEST, "Invalid tagline")
                    updates.append("tagline = %s")
                    params.append(tagline)
                if "badge" in body:
                    badge = validate_text(body.get("badge"), min_len=1, max_len=40)
                    if not badge:
                        raise ApiError(HTTPStatus.BAD_REQUEST, "Invalid badge")
                    updates.append("badge = %s")
                    params.append(badge)
                if "featured" in body:
                    updates.append("featured = %s")
                    params.append(1 if body.get("featured") else 0)
                if "isActive" in body:
                    updates.append("is_active = %s")
                    params.append(1 if body.get("isActive") else 0)

                if not updates:
                    raise ApiError(HTTPStatus.BAD_REQUEST, "No valid fields to update")

                params.append(slug)
                tx.execute(
                    f"UPDATE products SET {', '.join(updates)} WHERE slug = %s",
                    tuple(params),
                )
                row = tx.fetchone("SELECT * FROM products WHERE slug = %s", (slug,))
                updated = _serialize_product(row)
                self._send_json(
                    HTTPStatus.OK, {"cloth": updated, "product": updated}
                )

        def _handle_newsletter(self) -> None:
            if not app.rate_limiter.allow(
                "newsletter", self._client_ip(), limit=8, window_seconds=60
            ):
                raise ApiError(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    "Too many requests. Please wait a moment.",
                )
            body = self._read_json_body()
            email = validate_email(body.get("email"))
            if not email:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Please enter a valid email address")

            with app.db.transaction() as tx:
                ctx = self._resolve_context(tx, create_guest_tokens=True)
                self._require_csrf(ctx)
                existing = tx.fetchone(
                    "SELECT id FROM newsletter_subscribers WHERE email = %s", (email,)
                )
                if not existing:
                    tx.execute(
                        "INSERT INTO newsletter_subscribers (email) VALUES (%s)",
                        (email,),
                    )
                self._send_json(
                    HTTPStatus.OK,
                    {"subscribed": True, "message": "Welcome to the Style Point Inner Circle."},
                    extra_cookies=ctx["new_cookies"],
                )

        def _handle_contact(self) -> None:
            if not app.rate_limiter.allow(
                "contact", self._client_ip(), limit=6, window_seconds=60
            ):
                raise ApiError(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    "Too many contact submissions. Please wait a minute.",
                )
            body = self._read_json_body()
            full_name = validate_text(body.get("fullName"), min_len=2, max_len=120)
            email = validate_email(body.get("email"))
            subject = validate_text(body.get("subject"), min_len=3, max_len=160)
            message = validate_text(body.get("message"), min_len=10, max_len=2000)

            if not full_name:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Full name is required")
            if not email:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Valid email address is required")
            if not subject:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Subject is required (3-160 chars)")
            if not message:
                raise ApiError(HTTPStatus.BAD_REQUEST, "Message must be at least 10 characters")

            with app.db.transaction() as tx:
                ctx = self._resolve_context(tx, create_guest_tokens=True)
                self._require_csrf(ctx)
                tx.execute(
                    """
                    INSERT INTO contact_messages (full_name, email, subject, message)
                    VALUES (%s, %s, %s, %s)
                    """,
                    (full_name, email, subject, message),
                )
                self._send_json(
                    HTTPStatus.CREATED,
                    {
                        "sent": True,
                        "message": "Thank you. Our Style Points team will reply within 24 hours.",
                    },
                    extra_cookies=ctx["new_cookies"],
                )

        def _handle_ai_stylist(self) -> None:
            if not app.rate_limiter.allow(
                "ai_stylist", self._client_ip(), limit=15, window_seconds=60
            ):
                raise ApiError(
                    HTTPStatus.TOO_MANY_REQUESTS,
                    "Too many AI Stylist requests. Please wait a moment.",
                )
            body = self._read_json_body()
            prompt = validate_text(body.get("prompt"), min_len=3, max_len=400)
            prev_id = validate_text(
                body.get("previousInteractionId"), min_len=4, max_len=160
            )
            if not prompt:
                raise ApiError(
                    HTTPStatus.BAD_REQUEST,
                    "Please enter a styling request (3-400 characters).",
                )

            with app.db.transaction() as tx:
                ctx = self._resolve_context(tx, create_guest_tokens=True)
                self._require_csrf(ctx)
                rows = tx.fetchall(
                    "SELECT * FROM products WHERE is_active = 1 ORDER BY featured DESC, id ASC"
                )
                products = [_serialize_product(r) for r in rows]

            try:
                result = generate_stylist_advice(
                    prompt,
                    products,
                    api_key=app.settings.gemini_api_key,
                    model=app.settings.gemini_model,
                    previous_interaction_id=prev_id,
                )
            except Exception:
                result = generate_stylist_advice(
                    prompt,
                    products,
                    api_key="",
                    model=app.settings.gemini_model,
                )
                result["notice"] = "Live Gemini call unavailable; showing catalog smart matches."

            self._send_json(
                HTTPStatus.OK,
                result,
                extra_cookies=ctx["new_cookies"],
            )

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path.startswith("/api/"):
                self._handle_api("GET")
            elif parsed.path in AUTH_PAGE_ROUTES:
                self._serve_static(AUTH_PAGE_ROUTES[parsed.path])
            elif parsed.path in SPA_ROUTES or (
                parsed.path.startswith("/product/")
                and SLUG_RE.match(parsed.path[len("/product/") :].strip("/"))
            ):
                self._serve_static("index.html")
            else:
                self._serve_static(parsed.path)

        def do_POST(self) -> None:
            self._handle_api("POST")

        def do_PATCH(self) -> None:
            self._handle_api("PATCH")

        def do_DELETE(self) -> None:
            self._handle_api("DELETE")

    return RequestHandler


def create_server(settings: Settings | None = None) -> tuple[ThreadingHTTPServer, StylePointApp]:
    resolved = settings or load_settings()
    app = StylePointApp(resolved)
    handler = create_handler(app)
    httpd = ThreadingHTTPServer((resolved.host, resolved.port), handler)
    return httpd, app
