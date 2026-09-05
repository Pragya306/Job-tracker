# Smart Job Application Tracker & Resume Analyzer

A full-stack web app to track job applications and score how well your resume
matches a job description, using TF-IDF and cosine similarity.

Built with **Python, FastAPI, SQLAlchemy, SQLite, JWT auth, scikit-learn, and Chart.js**.

## Features

- 🔐 **Auth** — signup/login with JWT tokens; passwords hashed with bcrypt
- 📋 **Application CRUD** — track company, role, status, deadline, notes
- 🔍 **Filtering & sorting** — by status (applied/interview/offer/rejected), by deadline or date added
- 🎯 **Resume-JD Match Score** — paste resume text or upload a PDF resume directly, plus
  a job description, to get a match percentage and a list of missing keywords, powered
  by TF-IDF vectorization and cosine similarity (with generic filler words filtered out
  so results stay technical and actionable)
- 📊 **Dashboard** — live charts showing applications over time and status breakdown,
  plus key stats (response rate, average match score)
- 📖 **Auto-generated API docs** — interactive Swagger UI at `/docs`, free with FastAPI
- 🖥️ **Frontend** — a single-page HTML/JS UI with tabbed navigation (Dashboard /
  Applications / Resume Match), no build step needed
- ✅ **22 automated tests** (pytest) covering auth, CRUD, cross-user data isolation,
  the matcher logic, and dashboard stats

## Architecture

```
┌─────────────┐      HTTP/JSON      ┌──────────────────┐
│  Frontend   │ ──────────────────▶ │   FastAPI (API)  │
│ (HTML/JS)   │ ◀────────────────── │                  │
└─────────────┘                     │  ┌────────────┐  │
                                     │  │  Auth (JWT) │ │
                                     │  ├────────────┤  │
                                     │  │  CRUD       │ │
                                     │  ├────────────┤  │
                                     │  │  Matcher    │ │
                                     │  │  (TF-IDF)   │ │
                                     │  └────────────┘  │
                                     └────────┬─────────┘
                                              │ SQLAlchemy ORM
                                              ▼
                                     ┌──────────────────┐
                                     │  SQLite Database │
                                     └──────────────────┘
```

## Project structure

```
job-tracker/
├── app/
│   ├── main.py              # FastAPI app entrypoint, wires routers together
│   ├── database.py          # SQLAlchemy engine/session config
│   ├── models.py            # ORM models: User, Application
│   ├── schemas.py           # Pydantic request/response schemas
│   ├── auth.py              # Password hashing, JWT creation/validation
│   ├── matcher.py           # TF-IDF resume/JD matching + PDF text extraction
│   └── routers/
│       ├── auth_routes.py         # /auth/signup, /auth/login
│       ├── application_routes.py  # /applications CRUD
│       ├── match_routes.py        # /match (text) and /match/upload (PDF)
│       └── stats_routes.py        # /stats/summary, /stats/timeline
├── frontend/
│   └── index.html           # Single-page frontend: dashboard, applications, match tool
├── tests/
│   ├── conftest.py          # Shared pytest fixtures (isolated test DB, auth headers)
│   ├── test_auth.py
│   ├── test_applications.py
│   ├── test_matcher.py
│   └── test_stats.py
├── requirements.txt
└── README.md
```

## Running it locally

1. **Install dependencies** (Python 3.10+ recommended):
   ```bash
   pip install -r requirements.txt
   ```

2. **Start the API**:
   ```bash
   uvicorn app.main:app --reload
   ```
   The API runs at `http://127.0.0.1:8000`. Interactive docs at `http://127.0.0.1:8000/docs`.

3. **Open the frontend**:
   Just open `frontend/index.html` directly in your browser (or serve it with
   any static file server). The API base URL is configurable in the UI itself —
   it defaults to `http://127.0.0.1:8000`.

4. **Try it out**:
   - Sign up with any email/password
   - Add a job application
   - Paste resume text and a job description into the match tool

## API Reference

| Method | Endpoint              | Description                          | Auth required |
|--------|-----------------------|---------------------------------------|:---:|
| POST   | `/auth/signup`        | Create an account                     | No |
| POST   | `/auth/login`         | Log in, get a JWT                     | No |
| POST   | `/applications/`      | Create a job application              | Yes |
| GET    | `/applications/`      | List applications (filter/sort)       | Yes |
| GET    | `/applications/{id}`  | Get one application                   | Yes |
| PATCH  | `/applications/{id}`  | Update an application                 | Yes |
| DELETE | `/applications/{id}`  | Delete an application                 | Yes |
| POST   | `/match/`             | Score resume text against a job description | Yes |
| POST   | `/match/upload`       | Score an uploaded PDF resume against a job description | Yes |
| GET    | `/stats/summary`      | Total applications, status breakdown, response rate | Yes |
| GET    | `/stats/timeline`     | Applications per week (last N weeks)  | Yes |

Full interactive documentation (with request/response schemas) is auto-generated
by FastAPI at `/docs`.

## Running the tests

```bash
pytest tests/ -v
```

22 tests cover authentication, full CRUD, cross-user data isolation (a user can
never see another user's applications or stats), the TF-IDF matcher logic
(including that generic filler words are correctly filtered out), and the
dashboard stats endpoints. Tests run against a separate SQLite file so they
never touch your real data.

## How the resume matching works

1. Both the resume text and job description are cleaned (lowercased, punctuation stripped).
2. Both are vectorized using **TF-IDF** (term frequency–inverse document frequency),
   which weights words by how distinctive/important they are, not just how often they appear.
3. **Cosine similarity** between the two vectors gives an overall match score (0-100%).
4. Terms with high TF-IDF weight in the job description but absent from the
   resume are surfaced as "missing keywords" — the specific skills to add.

This approach is fast, requires no model training or downloads, and is fully explainable —
a good balance for a project meant to demonstrate both backend and applied ML skills.

## Security notes

- Passwords are hashed with bcrypt before storage — never stored in plaintext.
- API endpoints (except signup/login) require a valid JWT via the `Authorization: Bearer <token>` header.
- Users can only see and modify their own applications — enforced at the database
  query level, not just in the UI.
- `SECRET_KEY` for JWT signing should be set via the `JWT_SECRET_KEY` environment
  variable in production (a default is used for local development only).

## Deploying

This app deploys well on free tiers of **Render** or **Railway**:

1. Push this repo to GitHub.
2. Create a new Web Service pointing at the repo.
3. Build command: `pip install -r requirements.txt`
4. Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
5. Set the `JWT_SECRET_KEY` environment variable to a random secret string.
6. Update the frontend's API base URL to point at your deployed URL.

For production use beyond a demo, swap SQLite for PostgreSQL by changing
`DATABASE_URL` in `app/database.py` — SQLAlchemy handles the rest.

## Possible extensions

- Email reminders for upcoming application deadlines
- Multi-resume support (compare several resumes against one job description)
- PostgreSQL for persistent storage on free-tier deploys
- Scanned/image-based PDF support via OCR
