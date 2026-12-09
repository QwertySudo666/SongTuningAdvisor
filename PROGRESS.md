# PROGRESS — SongTuningAdvisor

Living status document for the project. Update it when a feature moves between
states, when a known issue is fixed or discovered, or when the roadmap changes.

**Last updated:** 2026-12-09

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
| 1 | Create a song | `POST /songs/` | `CreateSongModal` / `AddSongModal` | 🟡 | Create works, but artist is stored incorrectly (see Known issues) |
| 2 | Add song from public catalog to personal library | `POST /library/songs/{song_id}?user_id=` | `AddSongModal` | 🟡 | `on_conflict_do_nothing` exists; identity is a hardcoded/user query param |
| 3 | Update a song | `PATCH /songs/{song_id}?user_id=` | `updateSong()` client | 🟡 | Backend + API client done; no song edit UI yet |
| 4 | Create an instrument tuning | `POST /tunings/` | `createTuning()` | ✅ | Notes are validated as `list[Note]`, 4–9 strings |
| 5 | Update user-created tunings | `PATCH /tunings/{tuning_id}?user_id=` | `EditTuningModal` + `updateTuning()` | 🟡 | Backend done; modal updates when `tuning.id` is set, but no page mounts it yet |
| 6 | Tuning statistics (`tuning → song count`) | `GET /tunings/stats?user_id=` | `TuningStats` on `SetupsPage` | ✅ | Percent is an integer; rounding may not total 100 |
| 7 | Tuning recommendations | — | `RecommendedSetup` (hardcoded) | ⬜ | No recommendation engine or endpoint; mock data only |

## Architecture snapshot

### Backend (`src/`)

Layered flow: `api/` (routers) → `services/` (business logic) → `repositories/`
(DB access) → `models/` (tables) + `schemas/` (Pydantic I/O).

- `main.py` — app factory; registers `songs` and `tunings` routers and CORS.
- `api/songs.py`, `api/tunings.py` — implemented routers.
- `api/users.py` — **stub only** (`Rick`/`Morty`), not registered in `main.py`.
- `services/song_service.py`, `services/tuning_service.py` — orchestration.
- `repositories/song_repository.py`, `tuning_repository.py`, `db_config.py` — queries and session.
- `models/` — `User`, `Artist`, `Song`, `Tuning`, `UserSongs`, `UserTuningStat`.
- `schemas/` — `Note`, `Tuning*`, `Song*`, `PaginationParams`, `Page`, `SongFilters`, `stats`.
- `alembic/` — migrations (`versions/7c91992eaa31_init.py`).
- `seed/` — dev seed users/tunings and constants used in schema examples.
- `errors/` — integrity error handlers (`TuningAlreadyExistsError`).

### Frontend (`src/`)

- `App.jsx` — tab-based navigation between `MySongsPage`, `TuningsPage`, `SetupsPage`.
- `api/` — `axiosInstance`, `songsApi`, `tuningsApi`, `authApi`, `client`.
- `components/` — `TuningStats`, `RecommendedSetup`, `TuningInfo`, modals, selectors, etc.
- `models/` — `map*FromApi` mappers between API JSON and UI shapes.
- `mock_data/` — mock tunings, songs, stats (still used by `SetupsPage` recommendations).
- `theme.js` — colors/design tokens.

## Implemented API surface

| Method | Path | Purpose | Status |
| --- | --- | --- | --- |
| `POST` | `/songs/` | Create song | ✅ |
| `PATCH` | `/songs/{song_id}?user_id=` | Update own song (partial) | ✅ |
| `POST` | `/songs/search` | Search/filter with pagination | 🟡 (pagination offset bug) |
| `POST` | `/library/songs/{song_id}` | Add song to user's library | ✅ |
| `POST` | `/tunings/` | Create tuning | ✅ |
| `PATCH` | `/tunings/{tuning_id}?user_id=` | Update own tuning (partial) | ✅ |
| `GET` | `/tunings/` | List all tunings | ✅ |
| `GET` | `/tunings/stats?user_id=` | Songs-per-tuning stats | ✅ |
| `GET` | `/` | Health/hello | ✅ |

Update endpoints are partial (`PATCH`): send only the fields to change, otherwise a 422
is returned. Ownership is enforced by matching `user_id` against the record's
`creator_id` (404 if missing, 403 if not the owner). No endpoints exist yet for:
deleting, listing a user's library explicitly, or recommending a tuning.

## Data model status

Matches the README draft: `User`, `Tuning`, `Song`, `UserLibrarySong` (implemented as
`UserSongs`). Extras in code: `Artist` and `UserTuningStat` (the latter is currently
unused — stats are computed with raw SQL instead).

Field notes:
- `Song.artist_id` is a plain indexed string with **no FK to `artists`**.
- `Tuning.notes` is JSON (`list[{name, octave}]`), low → high string order.
- `User` only has `id` (no name/email/password yet).

## Known issues / tech debt

1. **Artist handling is broken.** `SongService.add_song` sets `artist_id=song.artist`
   (a name, not an ID — the code even has a `#something wrong here` comment), and
   `SongResponse.artist` maps back to `artist_id`. `Artist` is never resolved/created.
   Related: `SongFilters.artist` is accepted but not applied in `build_where_clause`
   (documented by an `xfail` unit test).
2. **No authentication.** Identity is a `user_id`/`creator_id` query/body param;
   the frontend hardcodes `DEFAULT_CREATOR_ID = "00000000-0000-4000-8000-000000000001"`.
   `User` has no email/password, and `authApi` has no backend counterpart.
3. **Users router not wired.** `api/users.py` is a stub and not included in `main.py`.
4. **No delete flows / edit UI.** PATCH endpoints exist for songs and tunings, but
   there are no delete endpoints and no page exposes the edit modals yet.
5. **Recommendations are fake.** `SetupsPage` hardcodes notes/strings/sets/guitars and
   ignores `selectedTuning` when rendering `RecommendedSetup`.
6. **Trailing-slash mismatch.** Frontend calls `/tunings` while backend routes are
   `/tunings/`; FastAPI may 307-redirect, which can break POST/CORS in some clients.
7. **Debug leftovers.** `console.log("!@# ...")` remains in `songsApi.js`.
8. **Config is hardcoded.** DB URL is inline in `repositories/db_config.py` (no `.env`
   loading); CORS has a placeholder production origin.
9. **Deployment is placeholder.** `Dockerfile` runs `top`; docker-compose has no
   persistent volume (commented out).
10. **No integration/API tests yet.** The unit suite covers schemas, services, and query
    builders; DB access and HTTP routes are still untested. No backend linter/formatter.
11. **README drift.** The file tree at the top of `README.md` mentions `auth.py`,
    `deps.py`, `core/config.py` that don't exist; actual layout differs.

## Next steps (suggested order)

1. **Documentation baseline** — this file + `AGENTS.md` in each repo (see below).
2. **Correctness fixes** — ✅ pagination offset and stray import; remaining: artist
   resolution + artist search filter, trailing slash (#6), debug log (#7).
3. **Update flows** — ✅ backend `PATCH /songs/{id}` + `PATCH /tunings/{id}` with
   ownership checks and API clients. Remaining: expose edit UI (component/page) and
   add delete flows.
4. **Recommendation engine** — add `services/recommendation_service.py` + endpoint,
   implement coverage / minimal re-tuning / frequency×priority; replace mock data on
   `SetupsPage`.
5. **Auth** — registration/login, JWT, `get_current_user` dependency; remove
   query-param identity and hardcoded creator IDs.
6. **Quality** — ✅ unit test suite + pytest/coverage config; next: integration/API
   tests (TestClient + real Postgres or testcontainers), lint/format, env config,
   real Dockerfile.

## Testing

Unit tests live in `tests/unit` and mock the session/repositories, so they need no
Postgres. Configuration lives in `pyproject.toml` (`pythonpath = ["src"]`,
`--strict-markers`, importlib mode).

```bash
cd /home/darkbrother/PycharmProjects/PythonProject
uv run pytest                                        # run the suite
uv run pytest --cov=src --cov-report=term-missing    # with coverage
```

Current status: **75 passed, 1 xfailed** (the xfail documents the unimplemented
`artist` filter). Schemas, services, and SQL query builders are covered; repository
DB methods and HTTP routes are left for integration tests.

## How to run (current state)

**Database**

```bash
cd /home/darkbrother/PycharmProjects/PythonProject
docker compose up -d          # postgres on localhost:5432 (user/password/test)
```

**Backend** — imports are top-level (`from api import songs`), so run from `src/`:

```bash
cd /home/darkbrother/PycharmProjects/PythonProject
uv sync
cd src
alembic upgrade head
uvicorn main:app --reload     # http://127.0.0.1:8000/docs

# optional dev seed
python -m seed
```

**Frontend**

```bash
cd /home/darkbrother/WebstormProjects/song-tuning-advisor
npm install
npm run dev                   # http://localhost:5173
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
