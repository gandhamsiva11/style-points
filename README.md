# STYLE POINT — Glassmorphic Clothing Store

Full-stack e-commerce web application for **STYLE POINT** featuring a frosted-glass (glassmorphism) frontend, hardened Python REST backend, and MySQL 8.0+ database schema (with automatic SQLite fallback for zero-setup local preview).

## Project Structure

- `database/schema.sql` — MySQL 8.0+ DDL (`users`, `sessions`, `products`, `cart_items`, `orders`, `order_items`, `newsletter_subscribers`) and initial seed catalog.
- `backend/config.py` — Environment and cryptographic secret configuration.
- `backend/db.py` — Parameterized database abstraction (`mysql` via `mysql-connector-python` and `sqlite` fallback).
- `backend/security.py` — Scrypt password hashing, HMAC-SHA256 signed tokens, input validators, sliding-window rate limiter, and strict HTTP security headers.
- `backend/app.py` — Thread-safe HTTP server, REST API, and path-traversal-protected static file server.
- `frontend/` — Glassmorphic UI (`index.html`, `styles.css`, `app.js`) with zero inline scripts or `innerHTML` sinks.
- `tests/test_security_and_api.py` — Automated security and API integration test suite.

## Quick Start (Zero-Setup Local Preview)

```powershell
python server.py
```

Then open `http://127.0.0.1:8000` in your browser.

## Using VS Code & Live Server

This project includes preconfigured VS Code settings in `.vscode/`:
1. Open `C:\Users\HP\.gemini\antigravity\scratch\style-point` in **VS Code**.
2. Start the backend API server via **Terminal → Run Task → Start STYLE POINT Backend Server** (or press `F5`).
3. Open `frontend/index.html` and click **Go Live** in the bottom-right VS Code status bar — `.vscode/settings.json` serves `/frontend` on `http://127.0.0.1:5500` and proxies `/api/*` directly to `http://127.0.0.1:8000/api`.

## Running Permanently with MySQL 8.0+

1. Import all master tables (`categories`, `brands`, `products`) and transactional tables into MySQL:
   ```powershell
   & "C:\Program Files\MySQL\MySQL Server 8.0\bin\mysql.exe" -u root -p < database\schema.sql
   ```
2. Install the Python MySQL connector:
   ```powershell
   pip install -r requirements.txt
   ```
3. (Optional) Migrate any existing local SQLite orders, users, and messages into MySQL:
   ```powershell
   python scripts\setup_mysql.py --user root
   ```
4. Copy `.env.example` to `.env`, set `DB_ENGINE=mysql`, and fill in `MYSQL_USER`, `MYSQL_PASSWORD`, and `APP_SECRET`.
5. Start the server:
   ```powershell
   python -u server.py
   ```

## Running Tests

```powershell
python -m unittest discover -s tests -v
```

## Public Deployment (Render, Railway, or Docker)

- **Render (`render.yaml`):** Push this repository to GitHub, select **New → Blueprint** in Render, and point to the repo. Render automatically configures `HOST=0.0.0.0`, `COOKIE_SECURE=true`, `TRUST_PROXY=true`, `/api/health`, and a generated `APP_SECRET`.
- **Railway (`railway.toml` / `Procfile`):** Connect the GitHub repo in Railway and set `APP_SECRET` (or attach a Railway MySQL service and set `DB_ENGINE=mysql`, `MYSQL_HOST`, `MYSQL_PORT`, `MYSQL_USER`, `MYSQL_PASSWORD`, `MYSQL_DATABASE` after importing `database/schema.sql`).
- **Docker (`Dockerfile`):**
  ```powershell
  docker build -t style-points .
  docker run -p 8000:8000 -e APP_SECRET=replace_with_64_hex_chars -e COOKIE_SECURE=false style-points
  ```

