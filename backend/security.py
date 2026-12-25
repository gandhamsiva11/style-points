"""Cryptographic, validation, rate-limiting, and HTTP security helpers."""

from __future__ import annotations

import hashlib
import hmac
import re
import secrets
import threading
import time
from collections import defaultdict, deque

EMAIL_RE = re.compile(r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,63}$")
SLUG_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
POSTAL_RE = re.compile(r"^[A-Za-z0-9 \-]{3,20}$")
ALLOWED_SIZES = frozenset({"XS", "S", "M", "L", "XL", "ONE SIZE"})

SCRYPT_N = 16384
SCRYPT_R = 8
SCRYPT_P = 1
SCRYPT_DKLEN = 32


def hash_password(password: str) -> str:
    """Hash a password with scrypt and a 16-byte random salt."""
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=SCRYPT_N,
        r=SCRYPT_R,
        p=SCRYPT_P,
        dklen=SCRYPT_DKLEN,
    )
    return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${salt.hex()}${derived.hex()}"


def verify_password(password: str, stored_hash: str) -> bool:
    """Verify a plaintext password against a stored scrypt hash in constant time."""
    try:
        algo, n_str, r_str, p_str, salt_hex, hash_hex = stored_hash.split("$")
        if algo != "scrypt":
            return False
        salt = bytes.fromhex(salt_hex)
        expected = bytes.fromhex(hash_hex)
        derived = hashlib.scrypt(
            password.encode("utf-8"),
            salt=salt,
            n=int(n_str),
            r=int(r_str),
            p=int(p_str),
            dklen=len(expected),
        )
        return hmac.compare_digest(derived, expected)
    except (ValueError, TypeError):
        return False


def generate_token(num_bytes: int = 32) -> str:
    return secrets.token_urlsafe(num_bytes)


def sign_value(value: str, secret: str) -> str:
    mac = hmac.new(secret.encode("utf-8"), value.encode("utf-8"), hashlib.sha256).hexdigest()
    return f"{value}.{mac}"


def verify_signed_value(signed_value: str | None, secret: str) -> str | None:
    if not signed_value or "." not in signed_value:
        return None
    value, _, provided_mac = signed_value.rpartition(".")
    if not value or not provided_mac:
        return None
    expected_mac = hmac.new(
        secret.encode("utf-8"), value.encode("utf-8"), hashlib.sha256
    ).hexdigest()
    if hmac.compare_digest(provided_mac, expected_mac):
        return value
    return None


def validate_email(raw: object) -> str | None:
    if not isinstance(raw, str):
        return None
    cleaned = raw.strip().lower()
    if len(cleaned) > 190 or not EMAIL_RE.match(cleaned):
        return None
    return cleaned


def validate_password(raw: object) -> str | None:
    if not isinstance(raw, str):
        return None
    if len(raw) < 8 or len(raw) > 128:
        return None
    has_letter = any(ch.isalpha() for ch in raw)
    has_digit = any(ch.isdigit() for ch in raw)
    if not (has_letter and has_digit):
        return None
    return raw


def validate_text(raw: object, *, min_len: int = 1, max_len: int = 120) -> str | None:
    if not isinstance(raw, str):
        return None
    # Strip ASCII control characters while preserving printable spaces
    cleaned = "".join(ch for ch in raw.strip() if ch >= " ")
    if len(cleaned) < min_len or len(cleaned) > max_len:
        return None
    return cleaned


def validate_positive_int(raw: object, *, min_val: int = 1, max_val: int = 99) -> int | None:
    if isinstance(raw, bool):
        return None
    try:
        val = int(raw)  # type: ignore[arg-type]
    except (TypeError, ValueError):
        return None
    if val < min_val or val > max_val:
        return None
    return val


class RateLimiter:
    """Thread-safe sliding-window rate limiter keyed by (bucket, client_ip)."""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._hits: dict[tuple[str, str], deque[float]] = defaultdict(deque)

    def allow(self, bucket: str, client_ip: str, *, limit: int, window_seconds: int) -> bool:
        now = time.monotonic()
        cutoff = now - window_seconds
        key = (bucket, client_ip)
        with self._lock:
            if len(self._hits) > 2000:
                stale = [
                    k for k, d in self._hits.items() if not d or d[-1] < cutoff
                ]
                for k in stale:
                    del self._hits[k]
            dq = self._hits[key]
            while dq and dq[0] < cutoff:
                dq.popleft()
            if len(dq) >= limit:
                return False
            dq.append(now)
            return True


SECURITY_HEADERS: dict[str, str] = {
    "Content-Security-Policy": (
        "default-src 'self'; "
        "script-src 'self'; "
        "style-src 'self'; "
        "img-src 'self' data:; "
        "font-src 'self'; "
        "connect-src 'self'; "
        "object-src 'none'; "
        "base-uri 'self'; "
        "frame-ancestors 'none'; "
        "form-action 'self'"
    ),
    "X-Content-Type-Options": "nosniff",
    "X-Frame-Options": "DENY",
    "Referrer-Policy": "strict-origin-when-cross-origin",
    "Permissions-Policy": "geolocation=(), microphone=(), camera=()",
}
