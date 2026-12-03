# BiblioTech

A full-stack bookstore application for technical books: a FastAPI + MySQL REST API and a
React + TypeScript frontend, with JWT authentication, catalog browsing, ratings/comments,
a shopping cart, and wishlists.

Originally built for **CEN 4010 – Software Engineering**, since hardened into a
production-shaped portfolio project: authenticated/authorized REST API, automated tests,
type checking with mypy, versioned database migrations, a Docker image, CI, and a hosted
demo (Render + TiDB Cloud, see [Deployment](#deployment)).

**Live demo:** [bibliotech-demo.onrender.com](https://bibliotech-demo.onrender.com) ·
**API docs:** [bibliotech-api-l96n.onrender.com/docs](https://bibliotech-api-l96n.onrender.com/docs)
· Log in with the shared demo account (`demo` / `bibliotech-demo`) or the one-click button
on the login page. The free API sleeps when idle, so the first request can take about a
minute.

For a from-first-principles walkthrough of how and why this project is built the way it
is — REST design, auth vs. authorization, migrations, testing strategy, a Docker primer,
and a playbook for building something similar yourself — see
[`docs/BiblioTech-Development-Guide.pdf`](docs/BiblioTech-Development-Guide.pdf).

<table>
<tr>
<td width="50%"><img src="docs/screenshots/catalog.jpg" alt="Catalog page"><br><sub>Catalog — search/genre filter</sub></td>
<td width="50%"><img src="docs/screenshots/book-detail.jpg" alt="Book detail page"><br><sub>Book detail — rating, comments</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/screenshots/cart.jpg" alt="Cart page"><br><sub>Cart — quantity + live subtotal</sub></td>
<td width="50%"><img src="docs/screenshots/wishlist.jpg" alt="Wishlist page"><br><sub>Wishlist</sub></td>
</tr>
<tr>
<td width="50%"><img src="docs/screenshots/admin.jpg" alt="Admin add-a-book page"><br><sub>Admin — add a book</sub></td>
<td width="50%"><img src="docs/screenshots/login.jpg" alt="Login page"><br><sub>Login</sub></td>
</tr>
</table>

---

## Features

- **Catalog** — browse/search books by title and genre, paginated; top sellers; filter by
  minimum rating; admin page for adding books, plus per-publisher discounts via `/docs`.
- **Auth** — registration, JWT login (OAuth2 password flow), bcrypt-hashed passwords, and
  role-based access (regular users vs. admins who manage the catalog).
- **Ratings & comments** — one rating per user per book (create-or-update), threaded
  comments, computed average rating.
- **Shopping cart** — per-user cart with quantity aggregation and live subtotal.
- **Wishlists** — up to 3 named wishlists per user, each holding any number of books.
- **Authorization** — every endpoint that touches a user's data (cart, wishlist, profile,
  ratings, comments) verifies the request is authenticated as that user; catalog mutations
  are admin-only.

---

## Architecture

**Backend** — FastAPI, SQLAlchemy 2.0 (typed `Mapped[...]` models), MySQL, Alembic
migrations, JWT auth (`python-jose` + `passlib`), pytest, mypy.

```text
app/
├── main.py              # FastAPI app, CORS, router registration, /health
├── database.py           # engine/session setup
├── seed.py               # idempotent demo catalog + demo account
├── core/
│   └── security.py       # password hashing, JWT encode/decode
├── api/
│   ├── deps.py            # get_db, get_current_user, get_current_admin_user
│   └── routers/           # HTTP layer — request/response handling only
├── services/               # business logic + DB queries
├── models/                  # SQLAlchemy ORM models
└── schemas/                  # Pydantic request/response models
alembic/                        # versioned schema migrations
tests/                            # pytest suite (SQLite, isolated per test)
```

The routers are a thin HTTP layer; business logic and query construction live in
`services/`, which keeps the routers testable and the ORM usage in one place per domain.

**Frontend** — React 19, TypeScript, Vite, React Router. A small typed `api/` client
wraps `fetch`, attaches the JWT from `localStorage`, and normalizes API errors; an
`AuthContext` exposes `login`/`register`/`logout`/`user` to the rest of the app.

```text
frontend/src/
├── api/            # typed fetch client + one module per resource
├── context/         # AuthContext (JWT + current user)
├── components/        # NavBar, BookCard, StarRating, ProtectedRoute
└── pages/               # Catalog, book detail, cart, wishlist, auth, profile
```

---

## Running locally

Backend setup is the same first four steps regardless of path — only the database
differs:

```bash
python -m venv .venv
.venv\Scripts\activate         # .venv/bin/activate on macOS/Linux
pip install -r requirements-dev.txt   # runtime deps + pytest + mypy

cp .env.example .env
```

### Option A — SQLite (fastest, zero external dependencies)

In `.env`, set:

```text
DATABASE_URL=sqlite:///./dev.db
SECRET_KEY=dev-secret-change-me
```

```bash
alembic upgrade head
python -m app.seed --force    # optional: demo catalog + demo/bibliotech-demo account
uvicorn app.main:app --reload
```

> **Windows PowerShell note:** if you write `.env` with `echo ... > .env` instead of
> editing it in a text editor, PowerShell's default redirection encoding is UTF-16,
> which `python-dotenv` can't parse and `alembic`/`uvicorn` will fail with a
> `UnicodeDecodeError`. Edit the file directly (or use `Set-Content -Encoding ascii`)
> instead of `echo >`.

### Option B — MySQL (closest to production, which runs on MySQL-compatible TiDB)

Either run MySQL yourself and fill in the `DB_*` values in `.env`, or use Docker Compose
to get both MySQL and the API in one step (migrations and the demo seed run automatically
on container start):

```bash
docker compose up --build
```

API is at `http://localhost:8000` either way; interactive docs at `/docs`.

### Frontend (either backend option)

```bash
cd frontend
cp .env.example .env.local   # VITE_API_URL defaults to http://localhost:8000, fine for local dev
npm install
npm run dev
```

Set `VITE_DEMO_LOGIN=true` in `.env.local` to show the "Log in as the demo user" button
(needs the demo seed).

Visit `http://localhost:5173`.

### Creating an admin user

Catalog writes require `is_admin`: adding a book through the frontend's `/admin` page
(`POST /books/create-book`), plus `PATCH /books/discount` and `POST /authors/create-author`
via `/docs` (there's no in-app UI for those two yet).

There is deliberately no API endpoint for granting admin — it's a privileged action, so it
shouldn't be reachable from the running app at all. Register a normal user, then promote
them with the CLI script instead:

```bash
python scripts/make_admin.py yourusername
```

It runs against whatever database `DATABASE_URL`/`.env` currently points at, so the same
script works locally or against a deployed database (point `DATABASE_URL` at it
temporarily). Once flagged, log back in (or refresh if already logged in) and an **Admin**
link appears in the navbar.

---

## Tests and type checking

```bash
pytest
mypy
```

The suite runs against an isolated in-memory SQLite database (see `tests/conftest.py`) and
covers auth, authorization boundaries (cross-user access, admin-only routes), the catalog,
cart, wishlist, ratings, comments, the demo seed, and the health check — 32 tests, no
external services required.

`mypy` (configured in `mypy.ini`, with `check_untyped_defs`) checks `app/`, `scripts/`,
`alembic/` and `tests/`. The ORM models use SQLAlchemy 2.0's typed `Mapped[...]` style, so
column types flow through to the services and routers.

CI (`.github/workflows/ci.yml`) runs on every push/PR to `main`:

- mypy, then pytest
- Alembic migrations on SQLite, plus `alembic check` (the models match the migrations)
- the same migrations, `alembic check` and the demo seed (run twice, to prove it's
  idempotent) against a real TiDB container, which is what production runs on
- a build of the production Docker image
- a build of the frontend

---

## Database migrations

Schema changes are managed with Alembic rather than `create_all`:

```bash
alembic revision --autogenerate -m "describe the change"
alembic upgrade head
```

---

## Deployment

The hosted demo costs $0/month:

| Piece | Host | Notes |
|---|---|---|
| Frontend | Render static site (`bibliotech-demo`, [bibliotech-demo.onrender.com](https://bibliotech-demo.onrender.com)) | Built from `frontend/` with `VITE_API_URL` pointing at the API |
| API | Render free web service (`bibliotech-api`, [bibliotech-api-l96n.onrender.com](https://bibliotech-api-l96n.onrender.com/docs)) | Built from the `Dockerfile`; health check on `/health` |
| Database | TiDB Cloud Starter | MySQL-compatible, so the same SQLAlchemy/PyMySQL code and migrations |

Both Render services are defined in [`render.yaml`](render.yaml) (a Render Blueprint), so
the deployment is versioned with the code. Pushes to the deployed branch redeploy
automatically.

On every start the container runs `alembic upgrade head`, then `python -m app.seed`
(a no-op unless `SEED_DEMO_DATA=true`), then Uvicorn. Render's free tier has no
pre-deploy step, so migrations run at startup.

Trade-offs of the free tier: the API sleeps after 15 minutes without traffic, and the next
request takes up to about a minute while it wakes. The frontend shows a "waking up" notice
during that wait.

### Setting it up

1. **Database (TiDB Cloud).** Create a TiDB Cloud Starter cluster. In its SQL Editor run
   `CREATE DATABASE bibliotech;`. Under **Connect**, pick *SQLAlchemy* and
   *Debian/Ubuntu/Arch*, generate a password, and copy the connection string. Change the
   database at the end of the path to `bibliotech`. It looks like
   `mysql+pymysql://USER:PASSWORD@HOST:4000/bibliotech?ssl_ca=/etc/ssl/certs/ca-certificates.crt&...`.
   The `ssl_ca` part is required: TiDB Cloud only accepts TLS connections.
2. **Render.** Create a Blueprint from this repository. Render reads `render.yaml`, asks for
   `DATABASE_URL` (paste the string from step 1), generates `SECRET_KEY`, and creates both
   services.
3. If Render had to give a service a different URL than the names in `render.yaml`,
   update `CORS_ORIGINS` (API) and `VITE_API_URL` (frontend) in `render.yaml` to match.

To make an account admin on the hosted database, run `scripts/make_admin.py` locally with
`DATABASE_URL` temporarily set to the TiDB connection string.

The demo account (`demo` / `bibliotech-demo`) is public on purpose: it's shown on the login
page, it's never an admin, and the seed resets its password and admin flag on every start.

---

## Security notes

A few deliberate choices worth calling out, since this project began as a course
assignment where they weren't the default:

- Passwords are bcrypt-hashed (`app/core/security.py`), never stored or returned in plain
  text.
- Credit card numbers are **never persisted in full** — only the last 4 digits are stored,
  matching how real payment UIs display saved cards.
- Every user-scoped endpoint checks that the authenticated user matches the resource
  owner (e.g. you cannot read or modify another user's cart, wishlist, or profile).
- Catalog-mutating endpoints require an admin account, separate from regular users.

---

## Tech stack

| Layer | Tools |
|---|---|
| API | FastAPI, Pydantic v2, Uvicorn |
| ORM / DB | SQLAlchemy 2.0, MySQL / TiDB, Alembic |
| Auth | JWT (python-jose), bcrypt (passlib) |
| Testing & typing | pytest, httpx, SQLite (test-only), mypy |
| Frontend | React, TypeScript, Vite, React Router |
| Infra | Docker, Docker Compose, GitHub Actions, Render, TiDB Cloud |

---

## License

See [LICENSE](LICENSE).
