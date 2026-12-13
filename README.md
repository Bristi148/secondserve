# SecondServe

A food donation and rescue platform connecting food donors with organizations and communities that need food.

## 1. About the Project

SecondServe is a food rescue platform designed to reduce food waste and help distribute surplus food to people in need. It provides a centralized system where organizations can manage food donations and food requests instead of depending entirely on manual communication.

## 2. The Problem

A significant amount of usable food goes to waste while many individuals and communities struggle with food insecurity.

In Bangladesh, food donation and distribution activities are often coordinated through phone calls, Facebook posts, spreadsheets, or other informal methods. These approaches make it difficult to track donations, monitor requests, coordinate volunteers, and ensure that food is distributed before its expiry date.

SecondServe aims to make this process more organized, transparent, and manageable through a centralized platform.

## 3. Target Customers

The primary target customers are:

- Food banks operating in Dhaka.
- NGOs involved in food collection and distribution.
- Community organizations coordinating food assistance.
- Volunteer-based organizations working to reduce food waste.

These organizations can use SecondServe to manage their donations and food requests in one place.

## 4. Business Model

SecondServe will follow a **monthly subscription model** for organizations.

Organizations will pay a fixed monthly fee to use the platform and manage their food donation and distribution activities.

This model is suitable because organizations need continuous access to donation records, request management, and coordination tools rather than a one-time service.

A free trial or basic plan could help smaller organizations start using the platform before upgrading to a paid subscription.

## 5. Why Organizations Would Pay for SecondServe

Compared with managing donations through paper records, Excel sheets, or Facebook posts, SecondServe aims to provide a more organized management system.

Its value includes:

- Centralized donation and food request records.
- Easier tracking of donation information and status.
- Role-based access for different team members.
- Filtering donations by category, location, status, or food name.
- A foundation for future expiry alerts, urgency-based prioritization, and activity reports.

These capabilities can reduce manual coordination and help organizations manage food distribution more efficiently.

## 6. User Roles

SecondServe has three user roles:

| Role | Responsibility |
|---|---|
| Admin | Manages the system and can create, update, and delete donations. |
| Request Manager | Intended to manage food requests and coordinate distribution activities. |
| Volunteer | Intended to support food collection and distribution activities. |

Access to protected operations is controlled through role-based authorization.

## 7. Features Implemented So Far

- User registration and login.
- Password hashing for secure password storage.
- JWT-based authentication.
- Failed-login tracking and account lockout.
- Role-based access control.
- Donation creation, viewing, updating, and deletion.
- Donation filtering by category, status, and location.
- Donation search by food name.
- Input validation and error handling.
- PostgreSQL database integration.
- AI assistant chat (`/api/v1/chat`) with live database tool calling (donations, expiry alerts, food requests, admin actions).
- Semantic knowledge base RAG powered by PostgreSQL `pgvector` (`/api/v1/knowledge`).
- Model Context Protocol (MCP) server exposing SecondServe tools and resources (`app/mcp/server.py`).
- Web frontend at `/app/` with login, registration, donation management, and AI assistant chat window.
- Docker and Docker Compose support.

**Note:** Expiry alerts in automated scheduled jobs and delivery tracking are planned improvements, not features currently claimed as implemented.

## 8. Technologies Used

- Python
- FastAPI
- SQLAlchemy
- PostgreSQL (Neon) + pgvector
- Alembic
- Pydantic
- JWT Authentication
- bcrypt
- OpenAI SDK (Google Gemini OpenAI-compatible API)
- Model Context Protocol (`mcp`)
- Docker & Docker Compose
- uv
- Render

## 9. Installation and Setup

### Prerequisites

- Python
- Git
- uv

### Clone the repository

```bash
git clone https://github.com/Bristi148/secondserve.git
cd secondserve
```

### Install dependencies

```bash
uv sync
```

### Configure environment variables

Copy `.env.example` to `.env` and fill in the required values:

```env
SECRET_KEY=your_secret_key
DATABASE_URL=your_database_url
LLM_API_KEY=your_gemini_api_key
LLM_BASE_URL=https://generativelanguage.googleapis.com/v1beta/openai/
LLM_MODEL=gemini-2.5-flash
LLM_EMBEDDING_MODEL=gemini-embedding-001
```

Use a strong secret key and your PostgreSQL connection URL in the required async format (`postgresql+asyncpg://...`).

### Run database migrations

```bash
uv run alembic upgrade head
```

### Seed the database

```bash
uv run python -m scripts.seed
```

### Ingest RAG knowledge base documents (optional, requires `LLM_API_KEY`)

```bash
uv run python -m scripts.ingest
```

### Start the application

```bash
uv run uvicorn app.main:app --reload
```

Or run with Docker Compose (starts PostgreSQL with `pgvector` and the FastAPI app):

```bash
docker compose up --build
```

Open the web application and API documentation:

- Web App: http://127.0.0.1:8000/app/
- API Docs: http://127.0.0.1:8000/docs

### Run the MCP server

```bash
uv run python -m app.mcp.server
```

## 10. Demo Accounts

The following accounts are provided for demonstration:

| Role | Email | Password |
|---|---|---|
| Admin | admin@secondserve.com | Admin@123 |
| Request Manager | manager@secondserve.com | Admin@123 |
| Volunteer | volunteer@secondserve.com | Admin@123 |

These are demonstration credentials only. Change them before using the system in production.

## 11. Example API Requests

The API uses the `/api/v1` prefix.

### Login

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/auth/login" \
-H "Content-Type: application/json" \
-d '{"email":"admin@secondserve.com","password":"Admin@123"}'
```

Use the returned access token to authorize protected endpoints.

### Create a Donation

```bash
curl -X POST "http://127.0.0.1:8000/api/v1/donations" \
-H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
-H "Content-Type: application/json" \
-d '{
  "food_name": "Fresh Rice",
  "category": "Grains",
  "quantity": 20,
  "unit": "kg",
  "location": "Dhaka",
  "expiry_date": "2027-01-20"
}'
```

### List Donations with Filters

```bash
curl -X GET "http://127.0.0.1:8000/api/v1/donations?category=Vegetables&location=Dhaka" \
-H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

More API endpoints and request examples are available in the interactive Swagger documentation.

## 12. Project Links

- **GitHub Repository:** https://github.com/Bristi148/secondserve
- **Live Web App (Frontend):** https://secondserve-ooby.onrender.com/app/
- **Live API Documentation:** https://secondserve-ooby.onrender.com/docs
- **Project Demonstration Video:** https://drive.google.com/drive/folders/16J48eQUxmCcUlq8Boiff6Qobv3JfcuOu?usp=sharing

---

**SecondServe — Reducing Food Waste, Supporting Communities.**
