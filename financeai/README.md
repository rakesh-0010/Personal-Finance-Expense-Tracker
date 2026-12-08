# FinanceAI — Personal Finance & Expense Tracker

A Django REST + MySQL application with a static HTML/CSS/JavaScript dashboard, PDF ingestion, per-user vector retrieval (Chroma), and Gemini/Groq-powered financial Q&A.

## Features
- Django session authentication, registration, logout, and profile endpoint.
- User-owned income/expense transactions, categories, monthly budgets, and savings goals.
- Dashboard aggregates, Chart.js visualizations, monthly CSV report.
- PDF upload, text extraction with PyMuPDF, chunking, embeddings, and Chroma retrieval.
- AI assistant grounded in the signed-in user's transaction aggregates and retrieved documents.
- API key configuration via environment variables; no keys in frontend code.

## Project structure
```
financeai/
  backend/                 Django project
    config/                Settings and URL routing
    core/                  User profile
    finance/               Transactions, budgets, goals, documents, reports
    ai_assistant/          LLM, PDF ingestion, vector retrieval, chat history
  frontend/                Static frontend served by Django
    pages/                 Login and dashboard
    css/                   Styles
    js/                    API client and dashboard behavior
  .env.example
  requirements.txt
```

## 1. Prerequisites
- Python 3.11+
- MySQL 8+
- A Gemini API key OR Groq API key

## 2. Database
Create a database and a dedicated local user (adjust credentials as appropriate):
```sql
CREATE DATABASE financeai CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'financeuser'@'localhost' IDENTIFIED BY 'change-this-password';
GRANT ALL PRIVILEGES ON financeai.* TO 'financeuser'@'localhost';
FLUSH PRIVILEGES;
```

## 3. Backend setup
```bash
cd financeai
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```
Copy `.env.example` to `.env` and update database credentials and at least one LLM key. Set `DJANGO_SECRET_KEY` to a long random secret. Keep `.env` private.

```bash
cd backend
python manage.py makemigrations core finance ai_assistant
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```
Open http://127.0.0.1:8000. Django serves the frontend and API from the same origin, so session authentication and CSRF protection work without extra CORS configuration.

## 4. AI provider configuration
Set `LLM_PROVIDER=gemini` and `GEMINI_API_KEY`, or `LLM_PROVIDER=groq` and `GROQ_API_KEY`. Gemini uses the Google Gen AI SDK; Groq uses its OpenAI-compatible API. `EMBEDDING_MODEL` defaults to `sentence-transformers/all-MiniLM-L6-v2`; its first use downloads model weights. Chroma persists under `CHROMA_DIR`.

The assistant uses deterministic transaction aggregates plus retrieved snippets from the user's uploaded PDFs. It is not a regulated financial adviser. Treat its suggestions as educational, verify extracted document values, and do not use it for investment, tax, or credit decisions.

## 5. API overview
All endpoints require a logged-in session except register/login and CSRF bootstrap.
- `GET /api/csrf/` — obtain CSRF cookie/token
- `POST /api/auth/register/`, `POST /api/auth/login/`, `POST /api/auth/logout/`
- `GET/PATCH /api/profile/`
- `GET/POST /api/transactions/`, `GET/PATCH/DELETE /api/transactions/<id>/`
- `GET/POST /api/budgets/`, `PATCH/DELETE /api/budgets/<id>/`
- `GET/POST /api/goals/`, `PATCH/DELETE /api/goals/<id>/`
- `GET /api/dashboard/`, `GET /api/reports/monthly/?month=YYYY-MM`
- `GET/POST /api/documents/`, `DELETE /api/documents/<id>/`
- `GET/POST /api/assistant/chat/`, `GET /api/assistant/history/`

## 6. Security and production checklist
- Set `DEBUG=False`, a unique `DJANGO_SECRET_KEY`, `ALLOWED_HOSTS`, and secure HTTPS cookie settings.
- Use a managed MySQL instance, private network access, backups, and least-privilege DB credentials.
- Put media and Chroma on persistent private storage; never expose the Chroma directory publicly.
- Configure HTTPS, reverse proxy limits, rate limiting, monitoring, and malware scanning for uploads.
- Restrict uploaded PDFs to a reasonable size. This starter validates MIME/extension and extracts text, but production should add antivirus scanning and encrypted object storage.
- For multiple application instances, replace local Chroma persistence with a managed vector database and shared storage. Local Chroma is suitable for a single-instance prototype.
- Add automated tests, audit logging, password reset/email verification, and retention controls before handling real financial records.

## 7. Deployment
Deploy Django as a Python web service (Render, Railway, or a VPS), provision managed MySQL, attach persistent private storage for `MEDIA_ROOT` and `CHROMA_DIR`, and configure every `.env.example` variable in the host's secret manager. Build command: `pip install -r requirements.txt && cd backend && python manage.py collectstatic --noinput && python manage.py migrate`. Start command: `cd backend && gunicorn config.wsgi:application`. Set `DJANGO_SETTINGS_MODULE=config.settings`. For production, use a separate migration release step if the host supports it, and set `DEBUG=False`, `SECURE_SSL_REDIRECT=True`, and secure cookies.

## Notes
This is a functional starter intended for local development and extension. The first sentence-transformers call can take time because model files are downloaded. If a PDF is scanned/image-only, OCR is not included; use OCR (for example Tesseract) before extraction. Never upload real banking credentials or card PINs.
