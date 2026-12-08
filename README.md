# ATMON SCIENCE LAB

**Discover Science. Explore Experiments. Understand the Universe.**

A full-stack educational science discovery app with React/Three.js, FastAPI, MongoDB-compatible persistence, five bundled activities, and a live electric-circuit simulation.

## Quick start

### 1. Backend

```bash
cd backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Set MONGODB_URI to a MongoDB instance for persistent storage.
python -m app.seed.seed_activities
uvicorn app.main:app --reload --port 8000
```

The API exposes `/api/health`, `/api/activities`, `/api/search`, `/api/sources`, `/api/categories`, and `/api/simulations`. If MongoDB is not configured, the API uses the bundled read-only seed catalogue and explicitly reports `storage_mode: bundled_catalog`; it never claims writes were persisted. If MongoDB is configured but unreachable, health reports the database error and write operations fail clearly.

### 2. Frontend

```bash
cd frontend
npm install
cp .env.example .env
npm run dev
```

Open http://localhost:5173. Set `VITE_API_BASE_URL=http://localhost:8000/api` if the API is hosted elsewhere.

## Optional integrations

- `WIKIPEDIA_ENABLED=true` uses the official MediaWiki API.
- `YOUTUBE_API_KEY` enables the official YouTube Data API.
- `GOOGLE_SEARCH_API_KEY` + `GOOGLE_SEARCH_ENGINE_ID` enable Programmable Search.
- `SKETCHFAB_API_KEY` enables authenticated Sketchfab API discovery (adapter reports configuration state until configured).
- Other publisher sites are listed as link-first / configuration-required adapters; no unauthorized scraping is performed.

Never put backend credentials in Vite variables. See `backend/.env.example`.

## Notes

- Seed is idempotent (`slug` upsert + unique index).
- External discovery is optional and partial failures do not take down local search.
- External content is represented by metadata and links, not copied articles.
- The circuit simulation is an educational qualitative model, not a calibrated electrical instrument. Use only low-voltage classroom components for physical demonstrations and follow teacher supervision.

## Implemented routes

- `GET /api/health`
- `GET /api/activities`, `GET /api/activities/{slug}`, `GET /api/activities/{slug}/related`
- `GET /api/activities/search?q=...`
- `GET /api/search?q=...`, `GET /api/search/sources?q=...`, `POST /api/search/refresh?q=...`
- `GET /api/categories`, `GET /api/sources`
- `GET /api/simulations`, `GET /api/simulations/electric-circuit`

## Source adapter status

Wikipedia and NASA use public documented APIs by default. Google Programmable Search, YouTube Data API and Sketchfab API become active when their credentials are supplied. NCERT, Science Buddies, Khan Academy, Vedantu, BYJU'S, Britannica and National Geographic are intentionally link-first/configuration-required in this build: the app does not scrape those sites or imply that they are connected. The live `/api/sources` endpoint reports each adapter's state.

## Verification performed

The FastAPI API smoke tests and bundled-catalogue search/detail tests pass. Frontend TypeScript/TSX syntax transpilation passes. A full Vite production build was not run in this environment because package installation could not reach the npm registry; install the listed frontend dependencies locally, then run `npm run build`.


## Search history privacy

Search terms are stored in browser localStorage as `{ query, timestamp }` and expired entries are removed on app load, on every search, and during periodic cleanup while the home page is open. The Recent Searches panel includes a Clear All action. When MongoDB is configured, backend search metadata is stored only in `search_history` with `expires_at = created_at + 30 minutes`; a TTL index removes expired documents, and the history API filters expired records immediately because MongoDB's TTL monitor runs asynchronously. Search history is never written to the `activities` collection.
