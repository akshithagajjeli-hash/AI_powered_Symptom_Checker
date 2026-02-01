# Rural AI Symptom Checker - Render Deployment Guide

## Quick Deploy to Render

### 1. Prerequisites
- GitHub account with your repository
- Render account (free tier works)

### 2. Environment Variables Required

In your Render dashboard, add these environment variables:

```
SECRET_KEY=your-secure-secret-key-here
GROQ_API_KEY=your-groq-api-key-here
DATABASE_URL=sqlite+aiosqlite:///./rural_ai_healthcare.db
```

**Note**: For production, consider using PostgreSQL instead of SQLite:
```
DATABASE_URL=postgresql://username:password@host:port/database_name
```

### 3. Deploy Steps

1. **Connect GitHub Repository**
   - Go to https://render.com
   - Click "New Web Service"
   - Connect your GitHub repository

2. **Configure Service**
   - Name: `rural-ai-symptom-checker`
   - Environment: Python 3
   - Build Command: `pip install -r backend/requirements.txt`
   - Start Command: `uvicorn backend.main:app --host 0.0.0.0 --port $PORT`

3. **Add Environment Variables**
   - Add the variables from step 2
   - Make sure `SECRET_KEY` is a secure random string

4. **Deploy**
   - Click "Create Web Service"
   - Wait for deployment to complete

### 4. Post-Deployment

- Your app will be available at `https://your-app-name.onrender.com`
- The database will be automatically created on first run
- All static files (HTML, CSS, JS) are served from the frontend directory

### 5. Important Notes

- The Procfile is already included for Render deployment
- SQLite is used by default, but PostgreSQL is recommended for production
- Make sure your Groq API key is valid and has sufficient credits
- The app uses JWT tokens stored in localStorage for authentication

### 6. Troubleshooting

If deployment fails:
1. Check the Render logs for specific errors
2. Verify all environment variables are set correctly
3. Ensure your requirements.txt is up to date
4. Check that the Procfile is in the root directory