from fastapi import FastAPI, APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field
from typing import List, Optional
import uuid
from datetime import datetime, timedelta
import jwt
import random
import hashlib
from bson import ObjectId

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# JWT Configuration
JWT_SECRET = os.environ.get('JWT_SECRET', 'your-secret-key-change-in-production')
JWT_ALGORITHM = 'HS256'
JWT_EXPIRATION_HOURS = 24

# Security
security = HTTPBearer()

# Create the main app
app = FastAPI(title="MedLink API")
api_router = APIRouter(prefix="/api")

# Models
class User(BaseModel):
    id: Optional[str] = None
    phone_number: str
    name: Optional[str] = None
    role: str = "user"  # user, hospital, shop
    is_verified: bool = False
    otp_code: Optional[str] = None
    otp_expiry: Optional[datetime] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

class UserRegister(BaseModel):
    phone_number: str
    name: str
    role: str = "user"

class OTPRequest(BaseModel):
    phone_number: str

class OTPVerify(BaseModel):
    phone_number: str
    otp_code: str

class HospitalLogin(BaseModel):
    hospital_id: str
    password: str

class ShopLogin(BaseModel):
    shop_id: str
    password: str

class Hospital(BaseModel):
    id: Optional[str] = None
    hospital_id: str
    name: str
    address: str
    phone: str
    password_hash: str
    is_approved: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

class HospitalRegister(BaseModel):
    hospital_id: str
    name: str
    address: str
    phone: str
    password: str

class Shop(BaseModel):
    id: Optional[str] = None
    shop_id: str
    name: str
    address: str
    phone: str
    password_hash: str
    is_approved: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)

class ShopRegister(BaseModel):
    shop_id: str
    name: str
    address: str
    phone: str
    password: str

class Organ(BaseModel):
    id: Optional[str] = None
    organ_type: str
    blood_type: str
    hospital_id: str
    availability_status: str = "available"  # available, reserved, transplanted
    donor_age: Optional[int] = None
    medical_notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class Medicine(BaseModel):
    id: Optional[str] = None
    name: str
    generic_name: Optional[str] = None
    shop_id: str
    stock_quantity: int = 0
    price: float
    expiry_date: Optional[datetime] = None
    description: Optional[str] = None
    requires_prescription: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class MedicineRequest(BaseModel):
    id: Optional[str] = None
    user_phone: str
    medicine_name: str
    prescription_image: Optional[str] = None  # base64 encoded
    quantity: int = 1
    status: str = "pending"  # pending, approved, fulfilled, rejected
    shop_id: Optional[str] = None
    notes: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)

class AuthResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_data: dict

# Utility functions
def generate_otp():
    return str(random.randint(100000, 999999))

def hash_password(password: str) -> str:
    return hashlib.sha256(password.encode()).hexdigest()

def create_jwt_token(data: dict):
    expire = datetime.utcnow() + timedelta(hours=JWT_EXPIRATION_HOURS)
    to_encode = data.copy()
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, JWT_SECRET, algorithm=JWT_ALGORITHM)

async def get_current_user(credentials: HTTPAuthorizationCredentials = Depends(security)):
    try:
        payload = jwt.decode(credentials.credentials, JWT_SECRET, algorithms=[JWT_ALGORITHM])
        user_id = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid token")
        return payload
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Invalid token")

# Authentication Routes
@api_router.post("/auth/register", response_model=dict)
async def register_user(user_data: UserRegister):
    """Register a new user and send OTP"""
    existing_user = await db.users.find_one({"phone_number": user_data.phone_number})
    if existing_user:
        raise HTTPException(status_code=400, detail="User already exists")
    
    otp_code = generate_otp()
    otp_expiry = datetime.utcnow() + timedelta(minutes=10)
    
    user = User(
        phone_number=user_data.phone_number,
        name=user_data.name,
        role=user_data.role,
        otp_code=otp_code,
        otp_expiry=otp_expiry
    )
    
    await db.users.insert_one(user.dict())
    
    # In production, send OTP via SMS service
    print(f"OTP for {user_data.phone_number}: {otp_code}")
    
    return {"message": "OTP sent successfully", "otp": otp_code}  # Remove OTP from response in production

@api_router.post("/auth/request-otp")
async def request_otp(request: OTPRequest):
    """Request OTP for existing user"""
    user = await db.users.find_one({"phone_number": request.phone_number})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    otp_code = generate_otp()
    otp_expiry = datetime.utcnow() + timedelta(minutes=10)
    
    await db.users.update_one(
        {"phone_number": request.phone_number},
        {"$set": {"otp_code": otp_code, "otp_expiry": otp_expiry}}
    )
    
    print(f"OTP for {request.phone_number}: {otp_code}")
    return {"message": "OTP sent successfully", "otp": otp_code}

@api_router.post("/auth/verify-otp", response_model=AuthResponse)
async def verify_otp(request: OTPVerify):
    """Verify OTP and login user"""
    user = await db.users.find_one({"phone_number": request.phone_number})
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    
    if user["otp_code"] != request.otp_code:
        raise HTTPException(status_code=400, detail="Invalid OTP")
    
    if datetime.utcnow() > user["otp_expiry"]:
        raise HTTPException(status_code=400, detail="OTP expired")
    
    # Mark user as verified and clear OTP
    await db.users.update_one(
        {"phone_number": request.phone_number},
        {"$set": {"is_verified": True, "otp_code": None, "otp_expiry": None}}
    )
    
    token_data = {
        "user_id": str(user["_id"]),
        "phone_number": user["phone_number"],
        "role": user["role"]
    }
    
    access_token = create_jwt_token(token_data)
    
    return AuthResponse(
        access_token=access_token,
        user_data={
            "id": str(user["_id"]),
            "phone_number": user["phone_number"],
            "name": user["name"],
            "role": user["role"]
        }
    )

@api_router.post("/auth/hospital/register")
async def register_hospital(hospital_data: HospitalRegister):
    """Register a new hospital"""
    existing = await db.hospitals.find_one({"hospital_id": hospital_data.hospital_id})
    if existing:
        raise HTTPException(status_code=400, detail="Hospital ID already exists")
    
    hospital = Hospital(
        hospital_id=hospital_data.hospital_id,
        name=hospital_data.name,
        address=hospital_data.address,
        phone=hospital_data.phone,
        password_hash=hash_password(hospital_data.password)
    )
    
    await db.hospitals.insert_one(hospital.dict())
    return {"message": "Hospital registered successfully. Awaiting admin approval."}

@api_router.post("/auth/hospital/login", response_model=AuthResponse)
async def hospital_login(login_data: HospitalLogin):
    """Hospital login"""
    hospital = await db.hospitals.find_one({"hospital_id": login_data.hospital_id})
    if not hospital:
        raise HTTPException(status_code=404, detail="Hospital not found")
    
    if not hospital["is_approved"]:
        raise HTTPException(status_code=403, detail="Hospital not approved yet")
    
    if hospital["password_hash"] != hash_password(login_data.password):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    
    token_data = {
        "user_id": str(hospital["_id"]),
        "hospital_id": hospital["hospital_id"],
        "role": "hospital"
    }
    
    access_token = create_jwt_token(token_data)
    
    return AuthResponse(
        access_token=access_token,
        user_data={
            "id": str(hospital["_id"]),
            "hospital_id": hospital["hospital_id"],
            "name": hospital["name"],
            "role": "hospital"
        }
    )

@api_router.post("/auth/shop/register")
async def register_shop(shop_data: ShopRegister):
    """Register a new medical shop"""
    existing = await db.shops.find_one({"shop_id": shop_data.shop_id})
    if existing:
        raise HTTPException(status_code=400, detail="Shop ID already exists")
    
    shop = Shop(
        shop_id=shop_data.shop_id,
        name=shop_data.name,
        address=shop_data.address,
        phone=shop_data.phone,
        password_hash=hash_password(shop_data.password)
    )
    
    await db.shops.insert_one(shop.dict())
    return {"message": "Shop registered successfully. Awaiting admin approval."}

@api_router.post("/auth/shop/login", response_model=AuthResponse)
async def shop_login(login_data: ShopLogin):
    """Shop login"""
    shop = await db.shops.find_one({"shop_id": login_data.shop_id})
    if not shop:
        raise HTTPException(status_code=404, detail="Shop not found")
    
    if not shop["is_approved"]:
        raise HTTPException(status_code=403, detail="Shop not approved yet")
    
    if shop["password_hash"] != hash_password(login_data.password):
        raise HTTPException(status_code=400, detail="Invalid credentials")
    
    token_data = {
        "user_id": str(shop["_id"]),
        "shop_id": shop["shop_id"],
        "role": "shop"
    }
    
    access_token = create_jwt_token(token_data)
    
    return AuthResponse(
        access_token=access_token,
        user_data={
            "id": str(shop["_id"]),
            "shop_id": shop["shop_id"],
            "name": shop["name"],
            "role": "shop"
        }
    )

# Test routes
@api_router.get("/")
async def root():
    return {"message": "MedLink API is running"}

@api_router.get("/protected")
async def protected_route(current_user = Depends(get_current_user)):
    return {"message": "This is a protected route", "user": current_user}

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()
