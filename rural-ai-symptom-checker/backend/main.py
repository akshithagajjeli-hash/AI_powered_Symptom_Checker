from fastapi import FastAPI, HTTPException, Depends, status, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from fastapi.staticfiles import StaticFiles
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, EmailStr
from datetime import datetime, timedelta
from jose import jwt
from passlib.context import CryptContext
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from sqlalchemy import Column, Integer, String, DateTime, Text, ForeignKey, select
from sqlalchemy.sql import func
import os
from typing import Optional, List
import json
from dotenv import load_dotenv
from groq import Groq
from health_ai_model import get_health_suggestions
from alternative_llm import generate_llm_response

# Load environment variables
load_dotenv()

# Configuration
SECRET_KEY = os.getenv("SECRET_KEY", "your-secret-key-here-change-in-production")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30

# Use SQLite for local development, PostgreSQL for production
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./test.db")
if "postgresql" not in DATABASE_URL:
    # Fallback to SQLite if no PostgreSQL URL provided
    DATABASE_URL = "sqlite+aiosqlite:///./test.db"

# Groq API configuration
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
groq_client = None
if GROQ_API_KEY:
    groq_client = Groq(api_key=GROQ_API_KEY)

# Database setup
engine = create_async_engine(DATABASE_URL, echo=True)
AsyncSessionLocal = sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
Base = declarative_base()

# Password hashing - Use a simple approach to avoid bcrypt initialization issues
import hashlib
import secrets

def hash_password(password: str) -> str:
    """Simple password hashing using SHA-256 with salt"""
    salt = secrets.token_hex(16)
    pwdhash = hashlib.pbkdf2_hmac('sha256', password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return salt + ':' + pwdhash.hex()

def verify_password(plain_password: str, hashed_password: str) -> bool:
    """Verify a password against a hash"""
    salt, pwdhash = hashed_password.split(':')
    pwdhash_new = hashlib.pbkdf2_hmac('sha256', plain_password.encode('utf-8'), salt.encode('utf-8'), 100000)
    return pwdhash == pwdhash_new.hex()
security = HTTPBearer()

# Database Models
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Doctor(Base):
    __tablename__ = "doctors"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=False)
    name = Column(String, nullable=False)
    specialization = Column(String, nullable=False)
    phone = Column(String, nullable=False)
    license_number = Column(String, unique=True, nullable=False)
    is_available = Column(Integer, default=1)  # 1 for available, 0 for not available
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class Chat(Base):
    __tablename__ = "chats"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    symptoms = Column(Text, nullable=False)
    ai_response = Column(Text, nullable=False)
    timestamp = Column(DateTime(timezone=True), server_default=func.now())

# Pydantic Models
class UserCreate(BaseModel):
    email: EmailStr
    password: str

class UserLogin(BaseModel):
    email: EmailStr
    password: str

class DoctorCreate(BaseModel):
    email: EmailStr
    password: str
    name: str
    specialization: str
    phone: str
    license_number: str

class DoctorLogin(BaseModel):
    email: EmailStr
    password: str

class DoctorResponse(BaseModel):
    id: int
    email: EmailStr
    name: str
    specialization: str
    phone: str
    license_number: str
    is_available: int
    created_at: datetime

class Token(BaseModel):
    access_token: str
    token_type: str
    user_type: str  # 'patient' or 'doctor'

class SymptomRequest(BaseModel):
    symptoms: str

class AIResponse(BaseModel):
    conditions: List[str]
    risk_level: str
    triage_advice: str
    next_steps: str

class ChatResponse(BaseModel):
    id: int
    symptoms: str
    ai_response: dict
    timestamp: datetime

class ChatHistoryResponse(BaseModel):
    chats: List[ChatResponse]

# FastAPI app
app = FastAPI(title="Rural AI Symptom Checker", version="1.0.0")

# Serve static files (HTML, CSS, JS)
app.mount("/static", StaticFiles(directory="../frontend"), name="static")

# HTML templates
templates = Jinja2Templates(directory="../frontend")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Database dependency
async def get_db():
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

# Authentication functions
def create_access_token(data: dict, expires_delta: Optional[timedelta] = None):
    to_encode = data.copy()
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)
    return encoded_jwt

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security), db: AsyncSession = Depends(get_db)):
    try:
        payload = jwt.decode(credentials.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        email: str = payload.get("sub")
        user_type: str = payload.get("type", "patient")  # Default to patient for backward compatibility
        
        if email is None:
            raise HTTPException(status_code=401, detail="Invalid authentication credentials")
        
        # Check if it's a doctor or patient
        if user_type == "doctor":
            result = await db.execute(select(Doctor).where(Doctor.email == email))
            user = result.scalar_one_or_none()
        else:
            result = await db.execute(select(User).where(User.email == email))
            user = result.scalar_one_or_none()
            
        if user is None:
            raise HTTPException(status_code=401, detail="User not found")
        return user
    except jwt.JWTError:
        raise HTTPException(status_code=401, detail="Invalid authentication credentials")

# AI Symptom Checker Logic
def analyze_symptoms(symptoms: str) -> AIResponse:
    """
    AI logic for symptom analysis using real LLM models
    """
    # Try Groq API first
    if groq_client:
        try:
            # Create a comprehensive medical prompt for Groq
            prompt = f"""You are a medical AI assistant helping healthcare workers in rural areas with symptom analysis. 
            Analyze the following symptoms and provide a structured response with:
            
            1. Risk Level: One of: Emergency, High, Medium, Low
            2. Possible Conditions: 2-3 most likely conditions based on symptoms
            3. Triage Advice: Specific recommendation for next steps
            4. Next Steps: Clear action items for the healthcare worker
            
            Be accurate, concise, and prioritize patient safety. Consider rural healthcare limitations.
            
            Symptoms: {symptoms}
            
            Response format (JSON):
            {{
                "risk_level": "Emergency|High|Medium|Low",
                "conditions": ["condition1", "condition2"],
                "triage_advice": "specific recommendation",
                "next_steps": "clear action items"
            }}
            """
            
            # Call Groq API
            response = groq_client.chat.completions.create(
                model="mixtral-8x7b-32768",  # Using Mixtral for medical accuracy
                messages=[
                    {"role": "system", "content": "You are a medical AI assistant specializing in symptom analysis for rural healthcare workers."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,  # Lower temperature for more consistent medical responses
                max_tokens=500,
                response_format={"type": "json_object"}
            )
            
            # Parse the JSON response
            groq_response = json.loads(response.choices[0].message.content)
            
            return AIResponse(
                conditions=groq_response.get("conditions", ["Symptom analysis needed"]),
                risk_level=groq_response.get("risk_level", "Low"),
                triage_advice=groq_response.get("triage_advice", "Monitor symptoms and consider clinic visit if they worsen."),
                next_steps=groq_response.get("next_steps", "Rest and observe. Return if symptoms persist or worsen.")
            )
            
        except Exception as e:
            print(f"Groq API error: {e}")
            # Try alternative LLM models instead of falling back to predefined analysis
            print("Trying alternative LLM models...")
    
    # Use alternative LLM models (Hugging Face, OpenAI, Anthropic, or local simulation)
    try:
        llm_response = generate_llm_response(symptoms)
        
        return AIResponse(
            conditions=llm_response.get("conditions", ["Symptom analysis needed"]),
            risk_level=llm_response.get("risk_level", "Low"),
            triage_advice=llm_response.get("triage_advice", "Monitor symptoms and consider clinic visit if they worsen."),
            next_steps=llm_response.get("next_steps", "Rest and observe. Return if symptoms persist or worsen.")
        )
        
    except Exception as e:
        print(f"Alternative LLM error: {e}")
        # Only use predefined fallback as absolute last resort
        print("All LLM models failed, using predefined fallback...")
        return analyze_symptoms_fallback(symptoms)

def analyze_symptoms_fallback(symptoms: str) -> AIResponse:
    """
    Fallback AI logic for symptom analysis when Groq is not available
    """
    symptoms_lower = symptoms.lower()
    
    # Simple keyword-based analysis (for demo purposes)
    emergency_keywords = ["chest pain", "difficulty breathing", "severe bleeding", "unconscious", "heart attack", "stroke"]
    high_risk_keywords = ["fever", "infection", "severe pain", "persistent", "chronic"]
    medium_risk_keywords = ["mild pain", "discomfort", "occasional"]
    
    risk_level = "Low"
    conditions = []
    triage_advice = "Monitor symptoms and consider clinic visit if they worsen."
    next_steps = "Rest and observe. Return if symptoms persist or worsen."
    
    # Emergency detection
    if any(keyword in symptoms_lower for keyword in emergency_keywords):
        risk_level = "Emergency"
        conditions = ["Possible medical emergency - immediate evaluation needed"]
        triage_advice = "IMMEDIATE referral to emergency department or call emergency services."
        next_steps = "Do not delay - patient needs immediate medical attention."
    
    # High risk detection
    elif any(keyword in symptoms_lower for keyword in high_risk_keywords):
        risk_level = "High"
        conditions = ["Possible infection", "Inflammatory condition", "Requires medical evaluation"]
        triage_advice = "Schedule urgent clinic visit within 24-48 hours."
        next_steps = "Patient should be seen by healthcare provider for proper evaluation."
    
    # Medium risk detection
    elif any(keyword in symptoms_lower for keyword in medium_risk_keywords):
        risk_level = "Medium"
        conditions = ["Minor condition", "Self-limiting illness", "Benign condition"]
        triage_advice = "Clinic visit recommended within 1-2 weeks."
        next_steps = "Monitor symptoms and seek care if they persist or worsen."
    
    # Default low risk
    else:
        conditions = ["Minor ailment", "Self-care appropriate", "Likely benign"]
    
    return AIResponse(
        conditions=conditions,
        risk_level=risk_level,
        triage_advice=triage_advice,
        next_steps=next_steps
    )

# HTML serving routes
@app.get("/", response_class=HTMLResponse)
async def serve_login(request: Request):
    """Serve the login page"""
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/login", response_class=HTMLResponse)
async def serve_login_page(request: Request):
    return templates.TemplateResponse("login.html", {"request": request})

@app.get("/register", response_class=HTMLResponse)
async def serve_register(request: Request):
    """Serve the registration page"""
    return templates.TemplateResponse("register.html", {"request": request})

@app.get("/dashboard", response_class=HTMLResponse)
async def serve_dashboard(request: Request):
    """Serve the dashboard page"""
    return templates.TemplateResponse("dashboard.html", {"request": request})

@app.get("/doctor-login", response_class=HTMLResponse)
async def serve_doctor_login(request: Request):
    """Serve the doctor login page"""
    return templates.TemplateResponse("doctor-login.html", {"request": request})

@app.get("/doctor-register", response_class=HTMLResponse)
async def serve_doctor_register(request: Request):
    """Serve the doctor registration page"""
    return templates.TemplateResponse("doctor-register.html", {"request": request})

@app.get("/doctor-dashboard", response_class=HTMLResponse)
async def serve_doctor_dashboard(request: Request):
    """Serve the doctor dashboard page"""
    return templates.TemplateResponse("doctor-dashboard.html", {"request": request})

@app.get("/chat", response_class=HTMLResponse)
async def serve_chat(request: Request):
    """Serve the chat page"""
    return templates.TemplateResponse("chatbot.html", {"request": request})

@app.get("/history", response_class=HTMLResponse)
async def serve_history(request: Request):
    """Serve the history page"""
    return templates.TemplateResponse("history.html", {"request": request})

# API Endpoints
@app.post("/auth/register", response_model=Token)
async def register(user: UserCreate, db: AsyncSession = Depends(get_db)):
    """Register a new user"""
    # Check if user exists
    result = await db.execute(select(User).where(User.email == user.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Create new user
    hashed_password = hash_password(user.password)
    db_user = User(email=user.email, password_hash=hashed_password)
    db.add(db_user)
    await db.commit()
    await db.refresh(db_user)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer", user_type="patient")

@app.post("/auth/login", response_model=Token)
async def login(user: UserLogin, db: AsyncSession = Depends(get_db)):
    """Login user and return JWT token"""
    # Get user from database
    result = await db.execute(select(User).where(User.email == user.email))
    db_user = result.scalar_one_or_none()
    
    if not db_user or not verify_password(user.password, db_user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": user.email}, expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer", user_type="patient")

# Doctor Authentication Endpoints
@app.post("/auth/doctor/register", response_model=Token)
async def doctor_register(doctor: DoctorCreate, db: AsyncSession = Depends(get_db)):
    """Register a new doctor"""
    # Check if doctor exists
    result = await db.execute(select(Doctor).where(Doctor.email == doctor.email))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Email already registered")
    
    # Check if license number exists
    result = await db.execute(select(Doctor).where(Doctor.license_number == doctor.license_number))
    if result.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="License number already registered")
    
    # Create new doctor
    hashed_password = hash_password(doctor.password)
    db_doctor = Doctor(
        email=doctor.email,
        password_hash=hashed_password,
        name=doctor.name,
        specialization=doctor.specialization,
        phone=doctor.phone,
        license_number=doctor.license_number
    )
    db.add(db_doctor)
    await db.commit()
    await db.refresh(db_doctor)
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": doctor.email, "type": "doctor"}, expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer", user_type="doctor")

# Doctor Management Endpoints
@app.get("/doctors/available", response_model=List[DoctorResponse])
async def get_available_doctors(db: AsyncSession = Depends(get_db)):
    """Get list of available doctors"""
    result = await db.execute(select(Doctor).where(Doctor.is_available == 1))
    doctors = result.scalars().all()
    return doctors

@app.put("/doctors/toggle-availability")
async def toggle_doctor_availability(current_user = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Toggle doctor availability status"""
    # Verify this is a doctor making the request
    if not hasattr(current_user, 'license_number'):
        raise HTTPException(status_code=403, detail="Only doctors can toggle availability")
    
    # Get current doctor
    result = await db.execute(select(Doctor).where(Doctor.email == current_user.email))
    doctor = result.scalar_one_or_none()
    
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    # Toggle availability
    doctor.is_available = 1 if doctor.is_available == 0 else 0
    await db.commit()
    
    return {"message": "Availability toggled successfully", "is_available": doctor.is_available}

@app.get("/doctors/profile")
async def get_doctor_profile(current_user = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get doctor profile information"""
    if not hasattr(current_user, 'license_number'):
        raise HTTPException(status_code=403, detail="Only doctors can access profile")
    
    result = await db.execute(select(Doctor).where(Doctor.email == current_user.email))
    doctor = result.scalar_one_or_none()
    
    if not doctor:
        raise HTTPException(status_code=404, detail="Doctor not found")
    
    return {
        "id": doctor.id,
        "email": doctor.email,
        "name": doctor.name,
        "specialization": doctor.specialization,
        "phone": doctor.phone,
        "license_number": doctor.license_number,
        "is_available": doctor.is_available,
        "created_at": doctor.created_at
    }

@app.post("/auth/doctor/login", response_model=Token)
async def doctor_login(doctor: DoctorLogin, db: AsyncSession = Depends(get_db)):
    """Login doctor and return JWT token"""
    # Get doctor from database
    result = await db.execute(select(Doctor).where(Doctor.email == doctor.email))
    db_doctor = result.scalar_one_or_none()
    
    if not db_doctor or not verify_password(doctor.password, db_doctor.password_hash):
        raise HTTPException(status_code=401, detail="Invalid email or password")
    
    # Create access token
    access_token_expires = timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": doctor.email, "type": "doctor"}, expires_delta=access_token_expires
    )
    
    return Token(access_token=access_token, token_type="bearer", user_type="doctor")

@app.post("/chat/symptom-check", response_model=AIResponse)
async def symptom_check(request: SymptomRequest, current_user = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Process symptoms and return AI analysis"""
    # Analyze symptoms
    ai_response = analyze_symptoms(request.symptoms)
    
    # Store chat history
    chat = Chat(
        user_id=current_user.id,
        symptoms=request.symptoms,
        ai_response=json.dumps(ai_response.dict())
    )
    db.add(chat)
    await db.commit()
    
    return ai_response

@app.get("/chat/history", response_model=ChatHistoryResponse)
async def get_chat_history(current_user = Depends(get_current_user), db: AsyncSession = Depends(get_db)):
    """Get user's chat history"""
    result = await db.execute(
        select(Chat).where(Chat.user_id == current_user.id).order_by(Chat.timestamp.desc())
    )
    chats = result.scalars().all()
    
    chat_responses = []
    for chat in chats:
        ai_response = json.loads(chat.ai_response)
        chat_responses.append(ChatResponse(
            id=chat.id,
            symptoms=chat.symptoms,
            ai_response=ai_response,
            timestamp=chat.timestamp
        ))
    
    return ChatHistoryResponse(chats=chat_responses)

@app.on_event("startup")
async def startup():
    """Create tables on startup"""
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
