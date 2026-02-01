# Rural AI Symptom Checker

A lightweight, AI-powered symptom checker designed specifically for healthcare workers in rural areas. This application provides AI-assisted symptom analysis, triage recommendations, and next-step guidance for medical professionals working in resource-limited settings.

## Features

### Core Functionality
- **AI Symptom Analysis**: Enter patient symptoms and receive AI-generated analysis
- **Risk Assessment**: Automatic risk level classification (Emergency/High/Medium/Low)
- **Triage Recommendations**: Clear guidance on next steps and urgency levels
- **Chat History**: Store and review previous symptom assessments
- **Multi-language Support**: English, Spanish, and French (expandable)

### Technical Features
- **Lightweight Design**: Optimized for low-bandwidth networks
- **Mobile-First**: Responsive design for tablets and mobile devices
- **Secure Authentication**: JWT-based authentication with password hashing
- **RESTful API**: Clean API architecture with FastAPI
- **PostgreSQL Database**: Reliable data storage with Neon DB

## Technology Stack

### Backend
- **FastAPI** (Python) - Modern, fast web framework
- **SQLAlchemy** - Async ORM for database operations
- **JWT** - JSON Web Token authentication
- **Passlib** - Secure password hashing
- **Pydantic** - Data validation and settings management

### Frontend
- **HTML5** - Semantic markup
- **Tailwind CSS** - Utility-first CSS framework
- **Vanilla JavaScript** - No heavy frameworks, optimized for performance
- **Font Awesome** - Icons for better UX

### Database
- **PostgreSQL** with Neon DB - Cloud-native PostgreSQL
- **Async SQLAlchemy** - Non-blocking database operations

## Installation & Setup

### Prerequisites
- Python 3.8+
- PostgreSQL database (Neon DB recommended)
- Node.js (for development tools)

### 1. Clone the Repository
```bash
git clone <repository-url>
cd rural-ai-symptom-checker
```

### 2. Backend Setup

#### Create Virtual Environment
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

#### Install Dependencies
```bash
pip install -r requirements.txt
```

#### Environment Variables
Create a `.env` file in the backend directory:
```env
SECRET_KEY=your-secret-key-here-change-in-production
DATABASE_URL=postgresql+asyncpg://username:password@hostname/database_name
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

#### Database Setup
The application will automatically create tables on startup. Ensure your PostgreSQL database is accessible.

#### Run the Backend
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

The API will be available at `http://localhost:8000`

### 3. Frontend Setup

The frontend is ready to use as-is. Simply serve the frontend directory with any web server:

#### Option 1: Python HTTP Server
```bash
cd frontend
python -m http.server 3000
```

#### Option 2: Node.js http-server
```bash
npm install -g http-server
cd frontend
http-server -p 3000
```

#### Option 3: Live Server (VS Code Extension)
Right-click on `index.html` and select "Open with Live Server"

The frontend will be available at `http://localhost:3000`

## API Documentation

### Authentication Endpoints

#### Register User
```http
POST /auth/register
Content-Type: application/json

{
    "email": "user@example.com",
    "password": "securepassword"
}
```

#### Login User
```http
POST /auth/login
Content-Type: application/json

{
    "email": "user@example.com",
    "password": "securepassword"
}
```

### Chat Endpoints (Require Authentication)

#### Submit Symptoms for Analysis
```http
POST /chat/symptom-check
Authorization: Bearer <token>
Content-Type: application/json

{
    "symptoms": "Patient has fever, cough, and difficulty breathing for 3 days"
}
```

#### Get Chat History
```http
GET /chat/history
Authorization: Bearer <token>
```

### Health Check
```http
GET /health
```

## Usage Guide

### For Healthcare Workers

1. **Registration**: Create an account with your email and password
2. **Login**: Access the dashboard with your credentials
3. **New Assessment**: Click "New Symptom Check" to start
4. **Enter Symptoms**: Describe patient symptoms in detail
5. **Review AI Analysis**: Examine the risk assessment and recommendations
6. **Follow Guidelines**: Use the triage advice for patient care decisions
7. **Review History**: Access previous assessments for reference

### Sample AI Responses

#### Emergency Risk Level
```json
{
    "conditions": ["Possible medical emergency - immediate evaluation needed"],
    "risk_level": "Emergency",
    "triage_advice": "IMMEDIATE referral to emergency department or call emergency services.",
    "next_steps": "Do not delay - patient needs immediate medical attention.",
    "disclaimer": "This is an AI-assisted analysis and not a definitive diagnosis..."
}
```

#### High Risk Level
```json
{
    "conditions": ["Possible infection", "Inflammatory condition"],
    "risk_level": "High",
    "triage_advice": "Schedule urgent clinic visit within 24-48 hours.",
    "next_steps": "Patient should be seen by healthcare provider for proper evaluation.",
    "disclaimer": "This is an AI-assisted analysis and not a definitive diagnosis..."
}
```

## Security Considerations

- **Password Security**: All passwords are hashed using bcrypt
- **JWT Tokens**: Secure token-based authentication
- **Input Validation**: All inputs are validated using Pydantic models
- **CORS**: Configured for cross-origin requests
- **HTTPS**: Recommended for production deployment

## Deployment

### Production Deployment

1. **Database**: Use Neon DB or similar cloud PostgreSQL service
2. **Backend**: Deploy to Heroku, AWS, Google Cloud, or similar
3. **Frontend**: Serve from CDN or static hosting service
4. **Environment Variables**: Set production values for SECRET_KEY and DATABASE_URL
5. **SSL/TLS**: Enable HTTPS for secure communication

### Environment Variables for Production
```env
SECRET_KEY=your-very-secure-secret-key-minimum-32-characters
DATABASE_URL=postgresql+asyncpg://username:password@hostname/database_name
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

## Development

### Running Tests
```bash
cd backend
python -m pytest tests/  # If tests are added
```

### Code Quality
```bash
# Install development dependencies
pip install black flake8 mypy

# Format code
black .

# Lint code
flake8 .

# Type checking
mypy main.py
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## Medical Disclaimer

**IMPORTANT**: This AI system provides suggestions only and should not replace professional medical advice. Always consult with qualified healthcare providers for proper diagnosis and treatment. The system is designed to assist healthcare workers, not replace their clinical judgment.

## License

This project is licensed under the MIT License. See LICENSE file for details.

## Support

For technical support or questions:
- Create an issue in the repository
- Contact the development team
- Check the documentation

## Acknowledgments

- Designed for rural healthcare workers worldwide
- Built with accessibility and low-bandwidth environments in mind
- Focus on simplicity and ease of use in clinical settings