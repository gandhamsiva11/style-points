"""Initialize MySQL schema/master data and migrate existing SQLite records permanently into MySQL."""

from __future__ import annotations

import argparse
import getpass
import os
import re
import sqlite3
import sys
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
if str(BASE_DIR) not in sys.path:
    sys.path.insert(0, str(BASE_DIR))

from backend.config import load_settings  # noqa: E402


def _split_sql_statements(sql_text: str) -> list[str]:
    statements: list[str] = []
    current: list[str] = []
    in_single_quote = False
    i = 0
    length = len(sql_text)

    while i < length:
        ch = sql_text[i]
        if not in_single_quote and ch == "-" and i + 1 < length and sql_text[i + 1] == "-":
            while i < length and sql_text[i] != "\n":
                i += 1
            continue
        if ch == "'":
            if in_single_quote and i + 1 < length and sql_text[i + 1] == "'":
                current.append("''")
                i += 2
                continue
            in_single_quote = not in_single_quote
        if ch == ";" and not in_single_quote:
            stmt = "".join(current).strip()
            if stmt:
                statements.append(stmt)
            current = []
        else:
            current.append(ch)
        i += 1

    tail = "".join(current).strip()
    if tail:
        statements.append(tail)
    return statements


def apply_schema_and_migrate(
    *,
    host: str,
    port: int,
    user: str,
    password: str,
    database: str,
    sqlite_path: Path,
) -> dict[str, int]:
    try:
        import mysql.connector  # type: ignore[import-not-found]
    except ImportError as exc:
        raise RuntimeError(
            "Missing 'mysql-connector-python'. Run: pip install -r requirements.txt"
        ) from exc

    if not re.match(r"^[A-Za-z0-9_]{1,64}$", database):
        raise ValueError("Invalid MySQL database identifier")

    schema_path = BASE_DIR / "database" / "schema.sql"
    statements = _split_sql_statements(schema_path.read_text(encoding="utf-8"))

    conn = mysql.connector.connect(
        host=host,
        port=port,
        user=user,
        password=password,
        autocommit=False,
        charset="utf8mb4",
        use_unicode=True,
    )
    cur = conn.cursor(dictionary=True)
    try:
        for stmt in statements:
            cur.execute(stmt)
        cur.execute(f"USE `{database}`")
        conn.commit()

        if sqlite_path.is_file():
            sconn = sqlite3.connect(sqlite_path)
            sconn.row_factory = sqlite3.Row
            try:
                # 1. Migrate users (mapping old user_id -> new MySQL user_id by email)
                user_id_map: dict[int, int] = {}
                for u in sconn.execute("SELECT * FROM users").fetchall():
                    cur.execute(
                        """
                        INSERT IGNORE INTO users (
                          full_name, email, phone, accepted_terms_at, password_hash, role
                        ) VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (
                            u["full_name"],
                            u["email"],
                            u["phone"] if "phone" in u.keys() else None,
                            None,
                            u["password_hash"],
                            u["role"],
                        ),
                    )
                    cur.execute("SELECT id FROM users WHERE email = %s", (u["email"],))
                    row = cur.fetchone()
                    if row:
                        user_id_map[int(u["id"])] = int(row["id"])

                # 2. Sync product stock and updated pricing for active slugs
                product_id_map: dict[int, int] = {}
                for p in sconn.execute(
                    "SELECT id, slug, price_cents, mrp_cents, badge, stock FROM products"
                ).fetchall():
                    cur.execute("SELECT id FROM products WHERE slug = %s", (p["slug"],))
                    prow = cur.fetchone()
                    if prow:
                        product_id_map[int(p["id"])] = int(prow["id"])
                        cur.execute(
                            "UPDATE products SET price_cents = %s, mrp_cents = %s, badge = %s, stock = %s WHERE id = %s",
                            (
                                int(p["price_cents"]),
                                int(p["mrp_cents"]) if p["mrp_cents"] is not None else None,
                                p["badge"],
                                int(p["stock"]),
                                int(prow["id"]),
                            ),
                        )

                # 3. Migrate orders & order_items
                for o in sconn.execute("SELECT * FROM orders").fetchall():
                    cur.execute(
                        "SELECT id FROM orders WHERE order_number = %s",
                        (o["order_number"],),
                    )
                    if cur.fetchone():
                        continue
                    mapped_uid = (
                        user_id_map.get(int(o["user_id"]))
                        if o["user_id"] is not None
                        else None
                    )
                    cur.execute(
                        """
                        INSERT INTO orders (
                          order_number, user_id, customer_name, customer_email,
                          shipping_address, city, postal_code,
                          subtotal_cents, shipping_cents, tax_cents, total_cents, status
                        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                        """,
                        (
                            o["order_number"],
                            mapped_uid,
                            o["customer_name"],
                            o["customer_email"],
                            o["shipping_address"],
                            o["city"],
                            o["postal_code"],
                            int(o["subtotal_cents"]),
                            int(o["shipping_cents"]),
                            int(o["tax_cents"]),
                            int(o["total_cents"]),
                            o["status"],
                        ),
                    )
                    new_order_id = int(cur.lastrowid)
                    for oi in sconn.execute(
                        "SELECT * FROM order_items WHERE order_id = ?", (o["id"],)
                    ).fetchall():
                        mapped_pid = product_id_map.get(int(oi["product_id"]))
                        if not mapped_pid:
                            continue
                        cur.execute(
                            """
                            INSERT INTO order_items (
                              order_id, product_id, product_name, size, quantity, unit_price_cents
                            ) VALUES (%s, %s, %s, %s, %s, %s)
                            """,
                            (
                                new_order_id,
                                mapped_pid,
                                oi["product_name"],
                                oi["size"],
                                int(oi["quantity"]),
                                int(oi["unit_price_cents"]),
                            ),
                        )

                # 4. Migrate newsletter_subscribers & contact_messages
                for n in sconn.execute("SELECT email FROM newsletter_subscribers").fetchall():
                    cur.execute(
                        "INSERT IGNORE INTO newsletter_subscribers (email) VALUES (%s)",
                        (n["email"],),
                    )

                for cmsg in sconn.execute("SELECT * FROM contact_messages").fetchall():
                    cur.execute(
                        """
                        SELECT id FROM contact_messages
                        WHERE email = %s AND subject = %s AND message = %s
                        LIMIT 1
                        """,
                        (cmsg["email"], cmsg["subject"], cmsg["message"]),
                    )
                    if not cur.fetchone():
                        cur.execute(
                            """
                            INSERT INTO contact_messages (full_name, email, subject, message)
                            VALUES (%s, %s, %s, %s)
                            """,
                            (
                                cmsg["full_name"],
                                cmsg["email"],
                                cmsg["subject"],
                                cmsg["message"],
                            ),
                        )
            finally:
                sconn.close()

        conn.commit()

        counts: dict[str, int] = {}
        for tbl in (
            "categories",
            "brands",
            "products",
            "users",
            "orders",
            "order_items",
            "newsletter_subscribers",
            "contact_messages",
        ):
            cur.execute(f"SELECT COUNT(*) AS cnt FROM `{tbl}`")
            counts[tbl] = int(cur.fetchone()["cnt"])
        return counts
    except Exception:
        conn.rollback()
        raise
    finally:
        cur.close()
        conn.close()


def main() -> None:
    settings = load_settings()
    parser = argparse.ArgumentParser(
        description="Load Style Points schema & master data permanently into MySQL 8.0+."
    )
    parser.add_argument("--host", default=os.environ.get("MYSQL_HOST", settings.mysql_host))
    parser.add_argument(
        "--port", type=int, default=int(os.environ.get("MYSQL_PORT", settings.mysql_port))
    )
    parser.add_argument("--user", default=os.environ.get("MYSQL_USER", "root"))
    parser.add_argument(
        "--database", default=os.environ.get("MYSQL_DATABASE", settings.mysql_database)
    )
    args = parser.parse_args()

    password = os.environ.get("MYSQL_PASSWORD", "")
    if not password:
        password = getpass.getpass(f"Enter MySQL password for '{args.user}': ")

    counts = apply_schema_and_migrate(
        host=args.host,
        port=args.port,
        user=args.user,
        password=password,
        database=args.database,
        sqlite_path=settings.sqlite_path,
    )
    print("MySQL database 'style_point' updated permanently. Table counts:")
    for tbl, cnt in counts.items():
        print(f"  - {tbl}: {cnt}")


if __name__ == "__main__":
    main()
