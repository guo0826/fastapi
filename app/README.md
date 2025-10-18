Enterprise Finance System Login Example (FastAPI + Jinja2 + Sessions)

Quickstart
- Install requirements for tests/dev: pip install -r requirements-tests.txt
- Run the app: uvicorn app.main:app --reload
- Open http://127.0.0.1:8000/login
- Seed user: admin@example.com with password from env SEED_ADMIN_PASSWORD (defaults to changeme123!)

Environment
- Copy .env.example to .env and adjust as needed.
- Important variables: SECRET_KEY, REMEMBER_ME_TTL, SESSION_TTL, LOGIN_RATE_LIMIT_ATTEMPTS, LOGIN_RATE_LIMIT_WINDOW, LOGIN_BACKOFF_SECONDS.

Notes
- Sessions use Starlette SessionMiddleware with HttpOnly cookie, SameSite=Lax. In production (ENV=prod), Secure is enabled.
- CSRF token is stored in session and required on POST /login.
- Simple in-memory rate limiter protects /login by IP+identifier.
