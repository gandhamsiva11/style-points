"""Entry point to launch the STYLE POINT web application."""

from __future__ import annotations

from backend.app import create_server


def main() -> None:
    httpd, app = create_server()
    host, port = httpd.server_address
    print(
        f"STYLE POINT server running at http://{host}:{port} "
        f"(DB engine: {app.db.engine})"
    )
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down STYLE POINT server...")
    finally:
        httpd.server_close()


if __name__ == "__main__":
    main()
