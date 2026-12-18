"""Tests for target ownership verification."""

from unittest.mock import Mock, patch

import pytest

from ishastra.core.ownership import (
    CHALLENGE_PREFIX,
    generate_challenge,
    is_local_host,
    normalize_host,
    verify_ownership,
)


class TestOwnershipValidation:
    def test_generate_challenge_is_random_and_clean(self):
        first = generate_challenge()
        second = generate_challenge()
        assert first != second
        assert first and not any(ch.isspace() for ch in first)

    @pytest.mark.parametrize(
        "host",
        [
            "https://example.com/path",
            "user@example.com",
            "example.com/path",
            "exa mple.com",
            "[::1]",
            "",
        ],
    )
    def test_invalid_hosts_rejected(self, host):
        with pytest.raises(ValueError):
            normalize_host(host)

    def test_normalize_host_lowercases_and_strips_dot(self):
        assert normalize_host("Example.COM.") == "example.com"

    @pytest.mark.parametrize("host", ["localhost", "app.local", "10.0.0.5", "127.0.0.1"])
    def test_local_targets_need_no_proof(self, host):
        assert is_local_host(host)


class TestOwnershipVerification:
    def test_local_target_bypasses_network(self):
        with patch("ishastra.core.ownership.httpx.get") as get:
            ok, detail = verify_ownership("localhost", "token", method="dns")
        assert ok is True
        assert "local target" in detail
        get.assert_not_called()

    def test_dns_txt_success(self):
        response = Mock(status_code=200)
        response.json.return_value = {"Answer": [{"type": 16, "data": f'"{CHALLENGE_PREFIX}abc123"'}]}
        with patch("ishastra.core.ownership.httpx.get", return_value=response) as get:
            ok, detail = verify_ownership("example.com", "abc123", method="dns")
        assert ok is True
        assert "DNS TXT" in detail
        assert get.call_args.kwargs["params"]["name"] == "_ishastra-challenge.example.com"

    def test_dns_txt_wrong_token_fails(self):
        response = Mock(status_code=200)
        response.json.return_value = {"Answer": [{"type": 16, "data": '"wrong"'}]}
        with patch("ishastra.core.ownership.httpx.get", return_value=response):
            ok, detail = verify_ownership("example.com", "abc123", method="dns")
        assert ok is False
        assert "not found" in detail

    def test_http_file_success(self):
        response = Mock(status_code=200, text=f"{CHALLENGE_PREFIX}abc123\n")
        with patch("ishastra.core.ownership.httpx.get", return_value=response) as get:
            ok, detail = verify_ownership("example.com", "abc123", method="http")
        assert ok is True
        assert "HTTP file" in detail
        assert get.call_args.args[0] == "https://example.com/.well-known/ishastra-verification.txt"
        assert get.call_args.kwargs["follow_redirects"] is False

    def test_http_file_wrong_body_fails(self):
        response = Mock(status_code=200, text="other-token")
        with patch("ishastra.core.ownership.httpx.get", return_value=response):
            ok, detail = verify_ownership("example.com", "abc123", method="http")
        assert ok is False
        assert "does not match" in detail

    def test_network_error_fails_closed(self):
        import httpx

        with patch("ishastra.core.ownership.httpx.get", side_effect=httpx.ConnectError("no route")):
            ok, detail = verify_ownership("example.com", "abc123", method="http")
        assert ok is False
        assert "ConnectError" in detail

    def test_invalid_method_rejected(self):
        with pytest.raises(ValueError, match="method"):
            verify_ownership("example.com", "abc123", method="ftp")
