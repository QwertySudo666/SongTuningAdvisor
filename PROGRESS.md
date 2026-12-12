# PROGRESS — SongTuningAdvisor

Living status document for the project. Update it when a feature moves between
states, when a known issue is fixed or discovered, or when the roadmap changes.

**Last updated:** 2026-12-10

## Where things live

| Part | Path | Stack |
| --- | --- | --- |
| Backend | `/home/darkbrother/PycharmProjects/PythonProject` | FastAPI, SQLModel/SQLAlchemy, Alembic, PostgreSQL |
| Frontend | `/home/darkbrother/WebstormProjects/song-tuning-advisor` | React 19, Vite, Axios |
| Product spec | `README.md` (this repo) | — |

The project is split across two independent git repositories. Any change that spans
both (API contract, recommendation output shape) must be made in both.

## Status legend

- ✅ Done — implemented and usable end-to-end
- 🟡 Partial — backend or frontend side exists, but the flow is incomplete or buggy
- ⬜ Not started — no implementation yet

## Feature status

| # | Feature (from README) | Backend | Frontend | Status | Notes |
| --- | --- | --- | --- | --- | --- |
| 1 | Create a song | `POST /songs` | `CreateSongModal` / `AddSongModal` | 🟡 | Auth required; create works, but artist is stored incorrectly (see Known issues) |
| 2 | Add song from public catalog to personal library | `POST /library/songs/{song_id}` | `AddSongModal` | ✅ | Identity comes from the bearer token; `on_conflict_do_nothing` prevents duplicates |
| 3 | Update a song | `PATCH /songs/{song_id}` | `updateSong()` client | 🟡 | Backend + API client done; no song edit UI yet |
| 4 | Create an instrument tuning | `POST /tunings` | `createTuning()` | ✅ | Auth required; notes validated as `list[Note]`, 4–9 strings |
| 5 | Update user-created tunings | `PATCH /tunings/{tuning_id}` | `EditTuningModal` + `updateTuning()` | 🟡 | Backend done; modal updates when `tuning.id` is set, but no page mounts it yet |
| 6 | Tuning statistics (`tuning → song count`) | `GET /tunings/stats` | `TuningStats` on `SetupsPage` | ✅ | Auth required; percent is an integer, rounding may not total 100 |
| 7 | Tuning recommendations | `POST /recommendations`, `GET /recommendations/for-me` | `SetupsPage` + `RecommendedSetup` | 🟡 | Tension engine (guitar 6–8, bass 4–6); picks gauges per scale/feel and closest sets; alternatives UI pending |
| 8 | Authentication (accounts) | `/auth/*` | `LoginPage` + `AuthProvider` | ✅ | Email/password, Argon2 hashes, short-lived JWT (30 min locally, configurable) |

## Architecture snapshot

### Backend (`src/`)

Layered flow: `api/` (routers) → `services/` (business logic) → `repositories/`
(DB access) → `models/` (tables) + `schemas/` (Pydantic I/O).

- `main.py` — app factory; registers `auth`, `recommendations`, `songs`, and `tunings` routers and CORS.
- `api/auth.py` — register/login/me endpoints.
- `api/deps.py` — `get_current_user` / `get_current_active_user`; reads the bearer token.
- `api/songs.py`, `api/tunings.py` — implemented routers; write endpoints require a user.
- `api/recommendations.py` — tension calculator and per-user recommendations.
- `api/users.py` — **stub only** (`Rick`/`Morty`), not registered in `main.py`.
- `core/config.py` — env-driven settings (`SECRET_KEY`, JWT lifetime, DB URL).
- `core/security.py` — Argon2 hashing + JWT encode/decode (`sub`, `exp`, `iat`).
- `core/tension.py` — note→frequency, tension, and ideal-gauge math.
- `core/string_catalog.py` — reference sets, available gauges, feel factors, ready-made sets.
- `services/auth_service.py` — registration, credential checks, token issuing.
- `services/song_service.py`, `services/tuning_service.py` — orchestration.
- `services/recommendation_service.py` — target profile, gauge snapping, scale/feel options, set matching.
- `repositories/user_repository.py`, `song_repository.py`, `tuning_repository.py`, `db_config.py` — queries and session.
- `models/` — `User`, `Artist`, `Song`, `Tuning`, `UserSongs`, `UserTuningStat`.
- `schemas/` — `UserRegister`/`UserResponse`/`Token`, `Note`, `Tuning*`, `Song*`, `PaginationParams`, `Page`, `SongFilters`, `stats`, `Recommendation*`.
- `alembic/` — migrations (`7c91992eaa31_init.py`, `9c2f4e7a1b30_add_auth_fields_to_users.py`).
- `seed/` — dev seed users (with known credentials) and tunings.
- `errors/` — exception handlers (validation/conflict/credentials/not-found/forbidden/unsupported strings).

### Frontend (`src/`)

- `App.jsx` — auth gate: `LoginPage` when signed out, otherwise tab navigation between `MySongsPage`, `TuningsPage`, `SetupsPage`.
- `auth/` — `AuthProvider`, `useAuth` context, token storage (`localStorage`).
- `pages/LoginPage.jsx` — login/register form.
- `api/` — `axiosInstance` (bearer token + 401 logout), `authApi`, `songsApi`, `tuningsApi`, `recommendationsApi`, `client`.
- `components/` — `TuningStats`, `RecommendedSetup`, `TuningInfo`, modals, selectors, etc.
- `components/selectors/` — controlled `FeelSelector` and `ScaleLengthSelector` used by `SetupsPage`.
- `models/` — `map*FromApi` mappers between API JSON and UI shapes.
- `mock_data/` — mock tunings, songs, stats (no longer used by `SetupsPage`).
- `theme.js` — colors/design tokens.

## Implemented API surface

| Method | Path | Purpose | Status |
| --- | --- | --- | --- |
| `POST` | `/auth/register` | Create an account | ✅ |
| `POST` | `/auth/login` | OAuth2 password form (`username` = email); returns a bearer token | ✅ |
| `GET` | `/auth/me` | Current user profile | ✅ |
| `POST` | `/songs` | Create song (auth) | ✅ |
| `PATCH` | `/songs/{song_id}` | Update own song (auth, partial) | ✅ |
| `POST` | `/songs/search` | Search/filter with pagination | ✅ |
| `POST` | `/library/songs/{song_id}` | Add song to the authenticated user's library | ✅ |
| `POST` | `/tunings` | Create tuning (auth) | ✅ |
| `PATCH` | `/tunings/{tuning_id}` | Update own tuning (auth, partial) | ✅ |
| `GET` | `/tunings` | List all tunings (public) | ✅ |
| `GET` | `/tunings/stats` | Songs-per-tuning stats for the authenticated user | ✅ |
| `POST` | `/recommendations` | Tension-based string/scale calculator (public) | ✅ |
| `GET` | `/recommendations/for-me` | Recommendations for the authenticated user's top tunings | ✅ |
| `GET` | `/` | Health/hello | ✅ |

Write endpoints require `Authorization: Bearer <token>`. Identity comes from the
token's `sub` claim, never from `user_id`/`creator_id` request fields. Ownership is
enforced by matching the authenticated id against the record's `creator_id` (404 if
missing, 403 if not the owner). Update endpoints are partial (`PATCH`): send only the
fields to change, otherwise a 422 is returned. Login is form-encoded so Swagger's
Authorize button works. No endpoints exist yet for deleting, listing the library
explicitly, refreshing tokens, or password reset.

Recommendations use a per-string tension target derived from a reference set:
guitar **10–46 in E Standard at 25.5"** (≈104 lb total) and bass **45–105 at 34"**.
Feel scales that profile (Light 0.90, Medium 1.00, Firm 1.10). For each string the
service solves the ideal gauge, snaps it to a catalog size, and reports the actual
tension, total, closest ready-made sets, and warnings. Options and sets are ranked
by the power mean (`p = 2`) of the per-string relative tension error, so one badly
matched string counts more than several tiny misses. Scale length is a property of
the player's instrument, so the request may pin one; otherwise all common scales are
calculated and the lowest-error option is marked `recommended`. String counts without
a profile (e.g. 5-string guitar) return 422.

## Data model status

Matches the README draft: `User`, `Tuning`, `Song`, `UserLibrarySong` (implemented as
`UserSongs`). Extras in code: `Artist` and `UserTuningStat` (the latter is currently
unused — stats are computed with raw SQL instead).

Field notes:
- `Song.artist_id` is a plain indexed string with **no FK to `artists`**.
- `Tuning.notes` is JSON (`list[{name, octave}]`), low → high string order.
- `User` has `id`, unique `email` (stored lowercase), `hashed_password` (Argon2),
  optional `name`, `is_active`, and optional `current_tuning_id`.
- `User.current_tuning_id` is a plain nullable id without a FK: `users → tunings`
  would cycle with `tunings.creator_id → users`.
- Existing/dev users were backfilled by the migration with placeholder emails and an
  unusable password hash; `python -m seed users` gives the two dev accounts real
  credentials (`alex@example.com` / `sam@example.com`, password `password123`).

## Known issues / tech debt

1. **Artist handling is broken.** `SongService.add_song` sets `artist_id=song.artist`
   (a name, not an ID — the code even has a `#something wrong here` comment), and
   `SongResponse.artist` maps back to `artist_id`. `Artist` is never resolved/created.
   Related: `SongFilters.artist` is accepted but not applied in `build_where_clause`
   (documented by an `xfail` unit test).
2. **Users router not wired.** `api/users.py` is a stub and not included in `main.py`.
3. **No delete flows / edit UI.** PATCH endpoints exist for songs and tunings, but
   there are no delete endpoints and no page exposes the edit modals yet.
4. **Recommendations are v1.** The tension model uses one wound-string power law
   calibrated to D'Addario XL-class sets, not a per-brand catalog; only guitar 6–8 and
   bass 4–6 string counts have reference profiles. Tuning records do not carry an
   instrument, so the header's Guitar/Bass switch decides which profile a tuning uses.
   Multiscale/fanned-fret instruments and the API's alternative-scale options are not
   surfaced in the UI yet.
5. **Deployment is placeholder.** `Dockerfile` runs `top`; docker-compose has no
   persistent volume (commented out).
6. **Auth hardening gaps.** Registration is open (no rate limiting or email
   verification), there are no refresh tokens, no password reset, and issued JWTs
   cannot be revoked before expiry; the frontend stores the access token in
   `localStorage`. Notably, **logout is frontend-only** (the token is deleted from
   the browser); there is no `POST /auth/logout`, so server-side revocation still
   has to be implemented. Acceptable for the current stage, revisit before a public
   launch.
7. **Test/lint gaps.** Unit tests and the SQLite-backed API tests cover auth,
   ownership, tension math, and recommendations, but nothing runs HTTP routes against
   Postgres yet; no backend linter/formatter is configured.
8. **CORS production origin is a placeholder.** `https://your-production-domain.com`
   in `main.py` still needs the real deployment origin.
9. **README drift.** The tree in `README.md` mentions `core/database.py` and a
   `repositories/*` layout that differs from the actual code; `auth.py`, `deps.py`, and
   `core/config.py` now exist as described.

## Next steps (suggested order)

1. **Documentation baseline** — this file + `AGENTS.md` in each repo (see below).
2. **Correctness fixes** — ✅ pagination offset, trailing slash, and debug log;
   remaining: artist resolution + artist search filter.
3. **Update flows** — ✅ backend `PATCH /songs/{id}` + `PATCH /tunings/{id}` with
   ownership checks and API clients. Remaining: expose edit UI (component/page) and
   add delete flows.
4. **Recommendation engine** — ✅ tension-based v1 (`POST /recommendations` +
   `GET /recommendations/for-me`) wired into `SetupsPage`. Follow-ups: surface the
   alternative-scale options, add per-brand string catalogs, support multiscale, and
   associate tunings with an instrument. The README's coverage / minimal-re-tuning /
   frequency×priority ideas are still unimplemented.
5. **Auth** — ✅ registration/login, Argon2 hashing, JWT, `get_current_user`, and
   removal of query-param/hardcoded identities. Follow-ups: rate limiting, email
   verification, password reset, refresh tokens/revocation.
6. **Quality** — ✅ unit suite + SQLite-backed API tests; next: Postgres
   integration tests (TestClient + testcontainers), backend lint/format, and a real
   Dockerfile.

## Testing

Unit tests live in `tests/unit` and mock the session/repositories, so they need no
database. API tests live in `tests/integration/`: `conftest.py` builds a throwaway
SQLite file and overrides the session dependencies, `test_auth_api.py` covers
register/login/me, 401 handling, and ownership, and `test_recommendation_api.py`
covers the calculator, validation, and `for-me`. They are marked `integration` but
run by default because SQLite needs no external service.
Configuration lives in `pyproject.toml` (`pythonpath = ["src"]`, `--strict-markers`,
importlib mode).

```bash
cd /home/darkbrother/PycharmProjects/PythonProject
uv run pytest                                        # run the suite
uv run pytest -m "not integration"                   # unit tests only
uv run pytest --cov=src --cov-report=term-missing    # with coverage
```

Current status: **139 passed, 1 xfailed** (the xfail documents the unimplemented
`artist` filter). Schemas, services, query builders, password/JWT helpers, auth
dependencies, tension math, catalog profiles, recommendation options, and the
auth/ownership/recommendation HTTP flows are covered. Repository methods that need
real Postgres are still untested.

## How to run (current state)

**Database**

```bash
cd /home/darkbrother/PycharmProjects/PythonProject
docker compose up -d          # postgres on localhost:5432 (user/password/test)
```

**Backend** — imports are top-level (`from api import songs`), so run from `src/`:

```bash
cd /home/darkbrother/PycharmProjects/PythonProject
cp .env.example .env          # then set a long random SECRET_KEY
uv sync
cd src
alembic upgrade head
python -m seed all            # dev users + tunings
uvicorn main:app --reload     # http://127.0.0.1:8000/docs
```

Dev login after seeding: `alex@example.com` / `password123` (or
`sam@example.com` / `password123`). The seeded UUIDs are still used by the tunings
and songs, but requests no longer send ids — log in and use the bearer token.

**Frontend**

```bash
cd /home/darkbrother/WebstormProjects/song-tuning-advisor
npm install
npm run dev                   # http://localhost:5173 (register or log in)
```

## Notes for AI agents

- Read this file before starting work; update it when the status changes.
- Respect the backend layering: routers must not query the DB directly and services
  must not build SQL. Keep DB access in `repositories/`.
- Use the existing `schemas/` + `map*FromApi` mappers for API shapes; don't invent
  parallel shapes.
- Dev seed IDs are for local development only — never hardcode them in production
  logic; they'll be replaced by authenticated identity.
- The two repos are separate; a contract change must be applied to both.
