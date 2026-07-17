# AI Mechanical Virtual Lab — Flask API

REST API for the AI Mechanical Virtual Lab platform. Students run virtual experiments with Claude-powered guidance; instructors manage modules, equipment, quizzes, and assignments.

## Requirements

- Python 3.12+
- MySQL 8.x
- Optional: Anthropic API key for live Claude responses (mock mode works offline)

## Setup

### 1. Create virtual environment

```bash
cd api
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. Configure environment

```bash
cp .env.example .env
```

Edit `.env` with your MySQL credentials:

```
DB_USER=root
DB_PASSWORD=your_password
DB_HOST=127.0.0.1
DB_NAME=mechlab
JWT_SECRET_KEY=your-secret-key
ANTHROPIC_API_KEY=          # leave empty for offline mock mode
```

### 3. Create MySQL database

```sql
CREATE DATABASE mechlab CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
```

### 4. Seed demo data

```bash
python seed.py
```

This creates admin, instructor, two students, equipment catalog, IC Engines module, Four-Stroke Engine Assembly experiment (with 3 equipment links), an in-progress session for Aasith, quiz, and assignment.

### 5. Run the API

```bash
python run.py
```

API listens on `http://127.0.0.1:5000`. Health check: `GET /api/health`.

## Postman

Import these files from `api/postman/` (use **Import** → **Upload Files**):

1. `AI-Mechanic-API.postman_collection.json`
2. `AI-Mechanic-Local.postman_environment.json`

Then:

1. Select the **AI Mechanic - Local** environment (top-right)
2. Run **Auth → Login (Student)** or **Login (Admin)** — the JWT is saved to `access_token` automatically
3. Call any protected endpoint

If import fails, make sure you import **both** files separately (collection + environment), not as a folder.

## Demo accounts

| Email | Password | Role |
|-------|----------|------|
| admin@mechlab.test | Admin123 | admin |
| instructor@mechlab.test | Instructor123 | instructor |
| aasith@mechlab.test | ChangeMe123 | student |
| siva@mechlab.test | ChangeMe123 | student |

## Key endpoints

- `POST /api/auth/register` — student registration
- `POST /api/auth/login` — JWT login
- `GET /api/lab-modules` — browse modules
- `POST /api/sessions` — start experiment session
- `POST /api/sessions/:id/steps` — submit step with AI feedback
- `POST /api/sessions/:id/complete` — finish session
- `POST /api/assistant/chat` — AI learning assistant
- `GET /api/sessions/:id/pdf` — session report PDF

## Production

```bash
gunicorn -w 4 -b 0.0.0.0:5000 "run:app"
```

## Project structure

```
api/
├── app/
│   ├── models/          # SQLAlchemy models
│   ├── controllers/     # Business logic
│   ├── routes/          # Blueprint route handlers
│   ├── services/        # Claude AI integration
│   └── utils/           # CSV/PDF helpers
├── run.py               # App entry point
├── seed.py              # Demo data seeder
├── postman/             # Postman collection + environment
└── requirements.txt
```
