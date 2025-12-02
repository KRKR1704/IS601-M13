<!--
# Author: Roopesh Kumar Reddy Kaipa
# Date: 12/01/2025
-->

# Module 13 — JWT Authentication, Front-End, E2E, and CI/CD
# Author: Roopesh Kumar Reddy Kaipa
# Date: 12/01/2025

**Assignment description**

This project implements JWT-based authentication for user registration and login, plus matching front-end pages and Playwright end-to-end tests. A Docker-based CI/CD pipeline runs tests, scans the image, and (on success) pushes a Docker image to Docker Hub.

Key features implemented in this repository:

- REST endpoints for authentication: `/auth/register`, `/auth/login`, `/auth/token`, `/auth/logout` (plus UI aliases `/register` and `/login`).
- Password hashing (bcrypt via `passlib`) and user storage in a SQL database (SQLAlchemy).
- JWT issuance and verification for access/refresh tokens.
- Server-rendered front-end pages: `templates/register.html` and `templates/login.html` with client-side validation.
- Playwright E2E tests exercising positive and negative register/login flows (`tests/playwright/test_auth_e2e.py`).
- GitHub Actions workflow to run tests, install Playwright browsers, run vulnerability scan, build image and push to Docker Hub: `.github/workflows/test.yml`.


---

## How to run (development)

1. Create and activate a virtual environment (Python 3.10+ recommended):

```bash
python3 -m venv venv
source venv/bin/activate
```

2. Install dependencies:

```bash
pip install --upgrade pip
pip install -r requirements.txt
```

3. (Optional) install Playwright browsers if you will run UI E2E tests locally:

```bash
playwright install
```

4. Run the app locally (development server):

```bash
# from repo root
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

or

```bash
docker compose up --build
```

Open `http://127.0.0.1:8000` you will be in home page click on register and will be redirected to registration page, click on login and will be redirected to login page

5. Running tests

- Unit + integration tests (pytest):

```bash
pytest tests/unit/
pytest tests/integration/
```

- E2E Playwright tests (headless by default in CI):

```bash
pytest tests/playwright/    # or pytest tests/playwright/test_auth_e2e.py
```
- Run overall pytest:
```bash
pytest #gives overall coverage
```
If you run Playwright E2E locally, ensure `playwright install` has been executed once.

---

## How to set up (prerequisites & environment)

The following is a compact setup guide. Use the full example in the project if you need step-by-step instructions.

Prerequisites:

- Python 3.10+ (3.11 recommended)
- Git
- (Optional) Docker & Docker Compose — used by the provided pipeline and `docker-compose.yml`

1. Git & clone

```bash
git clone <your-repo-url>
cd <your-repo-directory>
```

2. Configure the environment

- Create a `.env` or set environment variables expected by `app/core/config.py` (or export them before running). Typical variables:

```text
DATABASE_URL=postgresql://user:password@localhost:5432/mydb
REDIS_URL=redis://localhost:6379
JWT_SECRET_KEY=your-access-secret
JWT_REFRESH_SECRET_KEY=your-refresh-secret
ACCESS_TOKEN_EXPIRE_MINUTES=15
REFRESH_TOKEN_EXPIRE_DAYS=30
BCRYPT_ROUNDS=12
```

Adjust values for local development (you can also use SQLite with `sqlite:///./dev_db.sqlite`).

3. Docker (optional)

Build the image locally:

```bash
docker build -t my-calc-app:local .
```

Run with docker-compose (if you want Postgres + app + redis locally):

```bash
docker compose up --build
```

4. GitHub Actions & Docker Hub

The included workflow file `.github/workflows/test.yml` expects two repository secrets for the `deploy` job:

- `DOCKERHUB_USERNAME`
- `DOCKERHUB_TOKEN` (personal access token or Docker Hub token)

Add them at: `Settings -> Secrets -> Actions` in your GitHub repository before letting the deploy job run. The workflow runs tests, scans the built image using Trivy, and pushes the image to Docker Hub when all checks pass.

---

## Useful commands (cheat sheet)

```bash
# Activate venv
source venv/bin/activate

# Install deps
pip install -r requirements.txt

# Run dev server
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Run all tests
pytest -q

# Run Playwright tests
playwright install
pytest tests/playwright/

# Build Docker image
docker build -t <dockerhub-username>/module-13:latest .

# Push (local)
docker push <dockerhub-username>/module-13:latest
```

---
