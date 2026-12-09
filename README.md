my_guitar_app/
├── alembic/                  # Database migrations (if you modify tables later)
├── src/
│   ├── api/                  # Routers / Endpoints
│   │   ├── v1/
│   │   │   ├── api.py        # Aggregates all routers
│   │   │   └── endpoints/
│   │   │       ├── auth.py   # Registration, login, token generation
│   │   │       ├── songs.py  # Add song, get user's song list
│   │   │       └── stats.py  # Tuning statistics and string recommendations
│   │   └── deps.py           # FastAPI dependencies (e.g., get_current_user)
│   │
│   ├── core/                 # Config and database setup
│   │   ├── config.py         # Environment variables (secret keys, DB URL)
│   │   └── database.py       # SQLAlchemy session setup
│   │
│   ├── models/               # SQLAlchemy models (database tables)
│   │   ├── user.py           # Users table (id, email, hashed_password)
│   │   └── song.py           # Songs table (id, title, tuning, user_id)
│   │
│   ├── schemas/              # Pydantic schemas (JSON validation)
│   │   ├── user.py           # UserCreate, UserResponse
│   │   └── song.py           # SongCreate, SongResponse, StatsResponse
│   │
│   ├── repositories/         # Database operations (SQL/ORM queries)
│   │   ├── user_repository.py
│   │   └── song_repository.py # Contains GROUP BY tuning queries for specific user stats
│   │
│   ├── services/             # Business logic layer
│   │   ├── auth_service.py   # Password hashing, JWT generation
│   │   └── string_recommendation_service.py # Logic for string gauge & scale length advice
│   │
│   └── main.py               # FastAPI application entry point
│
├── .env                      # Local environment secrets (keys, DB credentials)
├── .gitignore
├── Dockerfile                # Ready for future server or AWS Lambda deployment
└── requirements.txt          # Dependencies (fastapi, uvicorn, sqlalchemy, pydantic, etc.)# SongTuningAdvisor

# Instrument Tuning Recommendations App

A web/mobile application for musicians to manage their song catalog, create custom instrument tunings, and receive smart recommendations on which tuning to use based on their repertoire or practice session.

---

## Core Features

1. **Create a Song**
   - Users can add a new song (title, artist/notes, associated instrument tuning, and visibility status in the public catalog).
2. **Add Songs from the Public Catalog to Personal Library**
   - Users can browse the global song list and save/copy tracks into their personal `Library` for quick access and customization.
3. **Update a Song**
   - Users can edit their own songs or update personal settings/notes for songs in their library (e.g., changing the assigned tuning, title, chords, or notes).
4. **Create an Instrument Tuning**
   - Users can define custom tunings (e.g., `Standard E`, `Drop D`, `DADGAD`, `Open G`, `Drop C#`) by specifying the string notes from lowest to highest along with an optional description.
5. **Update User-Created Tunings**
   - Users can edit only the tunings they created themselves (name, note configuration, description), keeping system presets and other users' tunings intact.
6. **Tuning Statistics ("Tuning — Song Count")**
   - Aggregated analytics across the user's library (or a selected set of songs) displaying the number of songs per tuning, percentage distribution, and most-used tunings.
7. **Instrument Tuning Recommendations**
   - The system recommends the optimal tuning to set up right now or for an upcoming practice session/setlist to minimize frequent re-tuning and cover as many target songs as possible.

---

## Recommendation Logic

Tuning recommendations can be generated using several strategies:
- **Repertoire / Setlist Coverage:** Suggests the tuning that covers the highest number of songs in the user's library or active queue.
- **Minimal Re-tuning Cost:** Takes the instrument's current tuning into account and recommends the closest tuning by pitch/interval distance when switching songs.
- **Usage Frequency × Priority:** Combines `tuning → song count` statistics with songs marked for rehearsal or live performance.

---

## Draft Data Model

- **User**: `id`, `name`, `email`, `current_tuning_id`
- **Tuning**: `id`, `name`, `strings` (array of notes, e.g., `["E2", "A2", "D3", "G3", "B3", "E4"]`), `description`, `created_by_user_id`, `is_system`
- **Song (Catalog)**: `id`, `title`, `artist`, `default_tuning_id`, `created_by_user_id`, `is_public`
- **UserLibrarySong**: `id`, `user_id`, `song_id`, `custom_tuning_id` (optional override in the user's library), `notes`, `added_at`

---

## Example Project Structure

```text
.
├── src/
│   ├── modules/
│   │   ├── songs/          # Song creation, search, updates, and user library management
│   │   ├── tunings/        # Custom tuning creation and editing
│   │   ├── statistics/     # "Tuning -> song count" analytics
│   │   └── recommendations/# Instrument tuning recommendation engine
│   ├── api/ / routes/      # API endpoints or controllers
│   ├── models/ / types/    # Data schemas and type definitions
│   └── utils/              # Helpers (note parsing, pitch/interval comparison)
├── tests/                  # Unit and integration tests
└── README.md
