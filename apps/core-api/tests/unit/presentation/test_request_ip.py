"""Unit tests for trusted-proxy client IP extraction."""

from __future__ import annotations

from starlette.requests import Request

from src.presentation.request_ip import resolve_client_ip


def _make_request(peer: str, headers: dict[str, str] | None = None) -> Request:
    raw_headers = [
        (k.lower().encode("latin-1"), v.encode("latin-1"))
        for k, v in (headers or {}).items()
    ]
    scope = {
        "type": "http",
        "method": "POST",
        "path": "/api/v1/auth/login",
        "headers": raw_headers,
        "client": (peer, 12345),
    }
    return Request(scope)


class TestResolveClientIp:
    def test_extracts_cf_connecting_ip_behind_private_proxy(self) -> None:
        req = _make_request(
            "172.18.0.1",
            {
                "CF-Connecting-IP": "203.0.113.42",
                "X-Forwarded-For": "198.51.100.7, 172.18.0.1",
            },
        )
        assert resolve_client_ip(req) == "203.0.113.42"

    def test_extracts_first_valid_xff_behind_loopback_proxy(self) -> None:
        req = _make_request(
            "127.0.0.1",
            {"X-Forwarded-For": "2409:40f2:101a:55a7::1, 172.18.0.1"},
        )
        assert resolve_client_ip(req) == "2409:40f2:101a:55a7::1"

    def test_ignores_spoofed_headers_from_public_peer(self) -> None:
        req = _make_request(
            "198.51.100.99",
            {"CF-Connecting-IP": "1.2.3.4", "X-Forwarded-For": "5.6.7.8"},
        )
        assert resolve_client_ip(req) == "198.51.100.99"

