# Sri Tulja Bhavani Travels — Billing Management System

A travel billing and fleet-management application for managing bookings, duty slips, invoices, document imports, and business reporting. The repository combines a React frontend, a Python API, a MySQL data store, and a separate Node.js AI service.

## Architecture

```mermaid
flowchart LR
  U[User] --> FE[React / Vite]
  FE -->|REST + JWT| API[FastAPI backend]
  API --> DB[(MySQL)]
  API --> AI[Node.js AI service]
  AI --> LLM[Google Gemini API]
```

## Technology

- **Frontend:** React, Vite, Tailwind CSS, Axios, Recharts.
- **Backend:** Python, FastAPI, SQLAlchemy, PyJWT, bcrypt.
- **AI service:** Node.js, Express, Google Gen AI SDK.
- **Database:** MySQL.
- **Document processing:** Python document/PDF tooling and AI-assisted extraction.

## Capabilities

- Booking, duty-slip, and billing workflows.
- Print-ready invoices and business reporting.
- Import and parsing workflows for billing documents.
- AI-assisted document extraction and billing support.
- JWT-based authentication and role-oriented application access.

See the source tree and current implementation for the exact feature scope; this README intentionally avoids claiming that every planned capability is production-deployed.

## Local setup

### Prerequisites

- Python 3.11+
- Node.js and npm
- MySQL 8+

### 1. Database

Create a MySQL database named `travelbillingdb` and create a dedicated application user with only the privileges the application needs.

### 2. Backend

```bash
cd backend
python -m venv .venv
# Activate the virtual environment
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and configure database credentials, a unique JWT secret, and service keys. Start the API:

```bash
python -m uvicorn app.main:app --port 9000 --reload
```

### 3. AI service

```bash
cd ai
npm install
```

Configure `ai/.env` using the available example file, then start the service:

```bash
npm start
```

### 4. Frontend

```bash
cd frontend
npm install
npm run dev
```

The usual local ports are 5173 (frontend), 9000 (backend), 9001 (AI service), and 3306 (MySQL).

## Configuration and security

- Do not commit `.env` files, API keys, passwords, database dumps, or access tokens.
- The backend requires an explicitly configured JWT secret of at least 32 characters outside development.
- Outside development, database username and password must be supplied explicitly. Use a least-privilege database account; do not use the MySQL root account for deployments.
- Use unique random secrets per environment and rotate any credential that has previously been committed or exposed.
- Removing a credential from the latest source does not revoke it or remove it from Git history.

See [RUNBOOK.md](RUNBOOK.md) for operational setup and [backend/.env.example](backend/.env.example) for configuration placeholders.

## Testing

Run the backend tests from the backend environment:

```bash
python -m pytest
```

Build the frontend with its configured npm build script:

```bash
npm run build
```

## License

See the repository's license file.
