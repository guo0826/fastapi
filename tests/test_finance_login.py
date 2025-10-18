import os
import re
from pathlib import Path

from fastapi.testclient import TestClient


def _import_app():
    # Import after env is set
    from app.main import app  # type: ignore

    return app


def _get_csrf(html: str) -> str:
    m = re.search(r'name="csrf_token"\s+value="([^"]+)"', html)
    assert m, "CSRF token not found in login page"
    return m.group(1)


def setup_module(module):  # noqa: D401
    # Ensure test DB is clean
    db_path = Path("test_finance.db")
    if db_path.exists():
        db_path.unlink()
    os.environ.setdefault("DATABASE_URL", "sqlite:///./test_finance.db")
    os.environ.setdefault("SEED_ADMIN_PASSWORD", "changeme123!")


def test_login_success_flow():
    app = _import_app()
    with TestClient(app) as client:
        r = client.get("/login")
        assert r.status_code == 200
        csrf = _get_csrf(r.text)

        r = client.post(
            "/login",
            data={
                "identifier": "admin@example.com",
                "password": "changeme123!",
                "remember_me": "on",
                "csrf_token": csrf,
            },
            allow_redirects=False,
        )
        assert r.status_code == 302
        assert r.headers["location"].endswith("/dashboard")

        r = client.get("/dashboard")
        assert r.status_code == 200


def test_login_bad_credentials_shows_error():
    app = _import_app()
    with TestClient(app) as client:
        r = client.get("/login")
        assert r.status_code == 200
        csrf = _get_csrf(r.text)

        r = client.post(
            "/login",
            data={
                "identifier": "admin@example.com",
                "password": "wrong",
                "csrf_token": csrf,
            },
        )
        assert r.status_code == 400
        assert "账号或密码错误" in r.text


def test_missing_csrf_rejected():
    app = _import_app()
    with TestClient(app) as client:
        r = client.post(
            "/login",
            data={
                "identifier": "admin@example.com",
                "password": "changeme123!",
            },
        )
        assert r.status_code == 400
        assert "CSRF" in r.text


def test_rate_limit_triggers_after_failures():
    app = _import_app()
    with TestClient(app) as client:
        # Prime CSRF
        r = client.get("/login")
        csrf = _get_csrf(r.text)
        # 5 wrong tries -> on next try should be 429
        for _ in range(5):
            r = client.post(
                "/login",
                data={
                    "identifier": "admin@example.com",
                    "password": "wrong",
                    "csrf_token": csrf,
                },
            )
            assert r.status_code == 400
            # get a new CSRF because login re-renders a fresh page
            r = client.get("/login")
            csrf = _get_csrf(r.text)

        r = client.post(
            "/login",
            data={
                "identifier": "admin@example.com",
                "password": "wrong",
                "csrf_token": csrf,
            },
        )
        assert r.status_code == 429


def test_logout_redirect_and_protected_access():
    app = _import_app()
    with TestClient(app) as client:
        r = client.get("/login")
        csrf = _get_csrf(r.text)
        r = client.post(
            "/login",
            data={
                "identifier": "admin@example.com",
                "password": "changeme123!",
                "csrf_token": csrf,
            },
            allow_redirects=False,
        )
        assert r.status_code == 302

        r = client.post("/logout", allow_redirects=False)
        assert r.status_code == 302
        assert r.headers["location"].endswith("/login")

        r = client.get("/dashboard", allow_redirects=False)
        assert r.status_code == 302
        assert r.headers["location"].endswith("/login")
