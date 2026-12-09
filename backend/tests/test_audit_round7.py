"""Regression tests for the round-8 audit (BUG-006)."""

import pytest
from pydantic import ValidationError

from app.schemas.auth import RegisterRequest


def _req(username: str) -> RegisterRequest:
    return RegisterRequest(
        full_name="Test User", username=username, email="a@b.com", password="secretpass1"
    )


def test_username_that_grows_when_lowercased_is_rejected_not_500():
    # "İ".lower() is 2 code points, so 50 of them become 100 and would
    # overflow the String(50) column (DataError -> HTTP 500 on register).
    with pytest.raises(ValidationError):
        _req("İ" * 50)


def test_normal_username_still_accepted_and_lowercased():
    assert _req("AliVeli42").username == "aliveli42"
