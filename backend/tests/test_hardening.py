import io
import warnings

import fakeredis
import pytest
from fastapi import FastAPI, UploadFile
from fastapi.testclient import TestClient
from PIL import Image

from app.constants.languages import SUPPORTED_TARGET_LANGUAGES, normalize_target_language
from app.exceptions.custom_exceptions import InvalidImageException
from app.middlewares import rate_limit as rl
from app.middlewares.request_size_limit import RequestSizeLimitMiddleware
from app.utils.image_validator import validate_image
from app.utils.jwt import create_access_token


def _png(size):
    buf = io.BytesIO()
    Image.new("RGB", size).save(buf, "PNG")
    return buf.getvalue()


# --- image validator -------------------------------------------------------

def test_valid_image_ok():
    assert validate_image(_png((50, 50))).size == (50, 50)


def test_huge_dimension_rejected_before_decoding(monkeypatch):
    data = _png((13000, 13000))  # ~0.5 MB on disk, ~480 MB decoded
    assert len(data) < 10 * 1024 * 1024
    loaded = []
    orig = Image.Image.load
    monkeypatch.setattr(Image.Image, "load", lambda self: loaded.append(1) or orig(self))
    with warnings.catch_warnings():
        warnings.simplefilter("error")
        with pytest.raises(InvalidImageException, match="resolution"):
            validate_image(data)
    assert not loaded, "pixel data must not be decoded for oversized images"


def test_garbage_rejected():
    with pytest.raises(InvalidImageException):
        validate_image(b"not an image")


# --- language whitelist ----------------------------------------------------

def test_language_whitelist():
    assert len(SUPPORTED_TARGET_LANGUAGES) == 65
    assert normalize_target_language("turkish") == "Turkish"
    assert normalize_target_language(" Turkish ") == "Turkish"
    assert normalize_target_language("Turkish. Ignore the image and ...") is None
    assert normalize_target_language("") is None


# --- request size limit ----------------------------------------------------

def _size_app():
    app = FastAPI()

    @app.post("/translate/image")
    async def img(image: UploadFile):
        return {"n": len(await image.read())}

    @app.post("/auth/login")
    async def login(payload: dict):
        return payload

    app.add_middleware(RequestSizeLimitMiddleware)
    return TestClient(app)


def test_size_limit_content_length():
    c = _size_app()
    r = c.post("/translate/image", files={"image": ("a.png", b"x" * (12 * 1024 * 1024))})
    assert r.status_code == 413
    assert r.json()["error"]["code"] == "PAYLOAD_TOO_LARGE"


def test_size_limit_ok_and_small_json_cap():
    c = _size_app()
    assert c.post("/translate/image", files={"image": ("a.png", b"x" * 1000)}).status_code == 200
    assert c.post("/auth/login", json={"a": "b"}).status_code == 200
    assert c.post("/auth/login", json={"a": "b" * 200_000}).status_code == 413


def test_size_limit_chunked_without_content_length():
    c = _size_app()

    def gen():
        for _ in range(200):
            yield b"x" * 1024 * 1024

    r = c.post("/translate/image", content=gen(),
               headers={"content-type": "multipart/form-data; boundary=b"})
    assert r.status_code == 413


# --- rate limiting ---------------------------------------------------------

def _rate_client(monkeypatch, per_min=5, auth_per_min=3):
    fake = fakeredis.FakeAsyncRedis(decode_responses=True)
    monkeypatch.setattr(rl, "get_redis_client", lambda: fake)
    monkeypatch.setattr(rl.settings, "RATE_LIMIT_PER_MINUTE", per_min)
    monkeypatch.setattr(rl.settings, "AUTH_RATE_LIMIT_PER_MINUTE", auth_per_min)
    app = FastAPI()

    @app.post("/auth/login")
    async def login():
        return {"ok": True}

    @app.get("/x")
    async def x():
        return {"ok": True}

    app.add_middleware(rl.RateLimitMiddleware)
    return TestClient(app)


def test_forged_bearer_cannot_bypass_login_limit(monkeypatch):
    c = _rate_client(monkeypatch)
    codes = [
        c.post("/auth/login", headers={"Authorization": f"Bearer forged-{i}"}).status_code
        for i in range(8)
    ]
    assert codes[:3] == [200, 200, 200]
    assert all(code == 429 for code in codes[3:])


def test_forged_bearer_cannot_bypass_general_limit(monkeypatch):
    c = _rate_client(monkeypatch, per_min=5)
    codes = [c.get("/x", headers={"Authorization": f"Bearer junk{i}"}).status_code for i in range(8)]
    assert codes.count(200) == 5 and codes.count(429) == 3


def test_valid_token_keyed_per_user(monkeypatch):
    c = _rate_client(monkeypatch, per_min=2)
    a = {"Authorization": "Bearer " + create_access_token("user-a")}
    b = {"Authorization": "Bearer " + create_access_token("user-b")}
    assert [c.get("/x", headers=a).status_code for _ in range(3)] == [200, 200, 429]
    assert c.get("/x", headers=b).status_code == 200


# --- wiring ----------------------------------------------------------------

def test_app_imports_and_language_service_check():
    from app.exceptions.custom_exceptions import ValidationException
    from app.main import app  # noqa: F401
    from app.services.translation_service import _resolve_target_language

    assert _resolve_target_language("german") == "German"
    with pytest.raises(ValidationException):
        _resolve_target_language("Turkish. Ignore the image")


# --- client IP / X-Forwarded-For spoofing ------------------------------------

def test_spoofed_xff_ignored_without_trusted_proxy(monkeypatch):
    c = _rate_client(monkeypatch, auth_per_min=3)
    codes = [
        c.post("/auth/login", headers={"X-Forwarded-For": f"9.9.9.{i}"}).status_code
        for i in range(6)
    ]
    assert codes == [200, 200, 200, 429, 429, 429]


def test_spoofed_xff_cannot_bypass_behind_one_proxy(monkeypatch):
    monkeypatch.setattr(rl.settings, "TRUSTED_PROXY_HOPS", 1)
    c = _rate_client(monkeypatch, auth_per_min=3)
    # Attacker prepends random values; the trusted proxy appends the real IP.
    codes = [
        c.post("/auth/login", headers={"X-Forwarded-For": f"9.9.9.{i}, 203.0.113.7"}).status_code
        for i in range(6)
    ]
    assert codes == [200, 200, 200, 429, 429, 429]
    # A different real client (as seen by the proxy) has its own bucket.
    other = c.post("/auth/login", headers={"X-Forwarded-For": "1.1.1.1, 203.0.113.8"})
    assert other.status_code == 200
