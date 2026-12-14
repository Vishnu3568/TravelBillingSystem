# Travel Billing System — Operations & Deployment Runbook

This guide covers local startup and deployment configuration for the Travel Billing System.

## 1. Services

| Service | Directory | Default port | Startup |
|---|---|---:|---|
| MySQL | External service | 3306 | Start your local or managed MySQL service |
| Node.js AI service | `ai/` | 9001 | `npm start` |
| FastAPI backend | `backend/` | 9000 | `python -m uvicorn app.main:app --port 9000` |
| React frontend | `frontend/` | 5173 | `npm run dev` |

## 2. Environment configuration

Create local environment files from the relevant `.env.example` files. Do not commit real credentials.

### Backend (`backend/.env`)

```env
ENV=dev
DB_URL=jdbc:mysql://localhost:3306/travelbillingdb?useSSL=false&serverTimezone=Asia/Kolkata
DB_USERNAME=your_local_database_username
DB_PASSWORD=your_local_database_password
JWT_SECRET=generate_a_unique_random_secret_of_at_least_32_characters
JWT_EXPIRATION_MS=86400000
GEMINI_API_KEY=your_gemini_api_key
INTERNAL_API_KEY=generate_a_unique_random_shared_secret
```

### AI service (`ai/.env`)

```env
PORT=9001
GEMINI_API_KEY=your_gemini_api_key
INTERNAL_API_KEY=the_same_shared_secret_configured_for_the_backend
```

### Frontend (`frontend/.env`)

```env
VITE_API_BASE_URL=http://localhost:9000/api
```

For deployed environments, set `ENV=prod`, configure a unique high-entropy `JWT_SECRET` of at least 32 characters, and supply dedicated database credentials. The backend intentionally refuses to start outside development when the JWT secret is missing or too short. Do not use root database credentials for a deployed service.

## 3. Local startup

1. Start MySQL and create the `travelbillingdb` database.
2. Install and start the AI service:
   ```bash
   cd ai
   npm install
   npm start
   ```
3. Install backend dependencies and start the API:
   ```bash
   cd backend
   python -m venv .venv
   # Activate the virtual environment, then:
   pip install -r requirements.txt
   python -m uvicorn app.main:app --port 9000 --reload
   ```
4. Install and start the frontend:
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

## 4. Verification

Run the backend test suite and frontend production build using the scripts and dependencies defined by the current repository. Verify the AI service syntax with `node --check ai/server.js`.

## 5. Operational security

- Never commit `.env` files, database dumps, API keys, or access tokens.
- Rotate any credential that has ever been committed or exposed; deleting it from the current tree does not invalidate it or erase Git history.
- Use unique secrets per environment and a least-privilege database account.
- Keep deployment configuration outside source control.
