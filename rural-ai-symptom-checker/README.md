# Rural AI Symptom Checker

An AI-powered healthcare application for rural areas that provides symptom assessment and connects patients with available doctors.

## Features

- AI-powered symptom assessment using Groq API
- User authentication (patients and doctors)
- Doctor availability tracking
- Assessment history
- Responsive web interface

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, SQLite
- **Frontend**: HTML, Tailwind CSS, JavaScript
- **AI**: Groq API for symptom analysis
- **Authentication**: JWT tokens
- **Deployment**: Render

## Environment Variables

Create a `.env` file in the backend directory with:

```
SECRET_KEY=your-secret-key-here
GROQ_API_KEY=your-groq-api-key-here
DATABASE_URL=sqlite+aiosqlite:///./rural_ai_healthcare.db
```

## Local Development

1. Install dependencies:
   ```bash
   pip install -r backend/requirements.txt
   ```

2. Run the server:
   ```bash
   cd backend
   uvicorn main:app --reload
   ```

3. Open http://localhost:8000 in your browser

## Deployment

This application is configured for deployment on Render:

1. Connect your GitHub repository to Render
2. Create a new Web Service
3. Set the build command to: `pip install -r backend/requirements.txt`
4. Set the start command to: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`
5. Add environment variables in Render dashboard
6. Deploy!

The Procfile is already included for Render deployment.