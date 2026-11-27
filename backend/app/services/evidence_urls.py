"""Validate evidence references. These URLs are stored, never fetched by the server."""
import ipaddress
from urllib.parse import urlsplit


def validate_evidence_url(value: str | None, *, github: bool = False) -> str | None:
    if not value:
        return None
    if len(value) > 2048 or any(ord(char) < 32 for char in value) or "\\" in value:
        raise ValueError("Invalid evidence URL")
    try:
        parsed = urlsplit(value)
        host = (parsed.hostname or "").lower().rstrip(".")
        port = parsed.port
    except ValueError as exc:
        raise ValueError("Invalid evidence URL") from exc
    if (parsed.scheme != "https" or not host or parsed.username or parsed.password
            or port not in (None, 443)):
        raise ValueError("Evidence URLs require HTTPS without credentials or custom ports")
    if host == "localhost" or host.endswith((".localhost", ".local", ".internal")) or "." not in host:
        raise ValueError("Evidence URL must reference a public host")
    try:
        address = ipaddress.ip_address(host)
    except ValueError:
        address = None
    if address is not None:
        raise ValueError("IP literal evidence URLs are not supported")
    if github and host != "github.com":
        raise ValueError("GitHub URL must use github.com")
    return value
