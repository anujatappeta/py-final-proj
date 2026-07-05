# JobSphere - Premium Job Board & ATS

JobSphere is a premium, Django-based Job Board and Applicant Tracking System (ATS) styled with a modern glassmorphic interface that seamlessly adapts to **Dark Mode** and **Light Mode**. 

## Key Features

- **Dynamic Job Board**: Browse and search jobs instantly. Supports real-time filtering by keyword, location, and job type.
- **Fail-Safe Company Logos**: Integrated with a premium gradient fallback letter system if API-sourced company logos fail to load, working 100% offline.
- **Recruiter Dashboard**: Complete recruitment pipeline metrics (Applied, Under Review, Shortlisted, Rejected).
- **ATS Kanban Board**: Interactive recruiter dashboard with status transitions.
- **Seeded via The Muse API**: Seeding script retrieves 500+ diverse listings across multiple countries (including India, US, UK, Canada, Germany) and roles (Tech, Finance, Sales, Operations, Healthcare).

---

## Technology Stack

- **Backend**: Django 5.0.x, Python 3.11
- **Database**: SQLite (local) / PostgreSQL (production-ready)
- **Frontend**: Bootstrap 5, HTML5, Vanilla CSS Design System, JavaScript (fetch/AJAX status updates)
- **Deployment**: Gunicorn, WhiteNoise (static assets), Render configuration (`render.yaml`)

---

## Local Setup

1. **Clone the repository**:
   ```bash
   git clone https://github.com/anujatappeta/py-final-proj.git
   cd py-final-proj
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run database migrations**:
   ```bash
   python manage.py migrate
   ```

4. **Seed jobs from The Muse API**:
   ```bash
   python seed_jobs.py
   ```

5. **Create a superuser (Recruiter)**:
   ```bash
   python manage.py createsuperuser
   ```

6. **Start the server**:
   ```bash
   python manage.py runserver
   ```
   Access the app at `http://127.0.0.1:8000/`.

---

## Deployment to Render

This repository includes a `render.yaml` configuration for quick deployment to Render.
- Connect your GitHub repository to a new **Web Service** on Render.
- Render will read `render.yaml` and configure everything automatically.
