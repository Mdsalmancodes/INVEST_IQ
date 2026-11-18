"""Trusted-proxy client IP resolution for FastAPI requests.

When core-api sits behind Cloudflare -> Nginx -> Next.js BFF on a private Docker
network, ``request.client.host`` is always the proxy bridge IP (e.g. 172.18.0.1).
To preserve accurate per-client rate limiting and audit/login-history IPs without
allowing arbitrary header spoofing from untrusted public peers, forwarding
headers (``CF-Connecting-IP``, ``X-Forwarded-For``, ``X-Real-IP``) are only
consulted when the immediate TCP peer is a loopback or private-network proxy.
"""

from __future__ import annotations

import ipaddress

from fastapi import Request


_TRUSTED_PROXY_NETWORKS = (
    ipaddress.ip_network("127.0.0.0/8"),
    ipaddress.ip_network("::1/128"),
    ipaddress.ip_network("10.0.0.0/8"),
    ipaddress.ip_network("172.16.0.0/12"),
    ipaddress.ip_network("192.168.0.0/16"),
    ipaddress.ip_network("fc00::/7"),
)


def _is_trusted_proxy_ip(host: str | None) -> bool:
    if not host or host == "testclient":
        return False
    try:
        addr = ipaddress.ip_address(host)
    except ValueError:
        return False
    return any(addr in net for net in _TRUSTED_PROXY_NETWORKS)


def _parse_valid_ip(raw: str | None) -> str | None:
    if not raw:
        return None
    candidate = raw.strip()
    if not candidate:
        return None
    try:
        return str(ipaddress.ip_address(candidate))
    except ValueError:
        return None


def resolve_client_ip(request: Request) -> str | None:
    peer = request.client.host if request.client is not None else None
    if not _is_trusted_proxy_ip(peer):
        return peer

    cf_ip = _parse_valid_ip(request.headers.get("cf-connecting-ip"))
    if cf_ip is not None:
        return cf_ip

    xff = request.headers.get("x-forwarded-for")
    if xff:
        for part in xff.split(","):
            parsed = _parse_valid_ip(part)
            if parsed is not None:
                return parsed

    real_ip = _parse_valid_ip(request.headers.get("x-real-ip"))
    if real_ip is not None:
        return real_ip

    return peer
