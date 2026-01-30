from pydantic import BaseModel, EmailStr
from typing import Optional, List
from datetime import datetime

# --- SCHEMAS DE USUARIO ---
class UserBase(BaseModel):
    email: EmailStr

class UserCreate(UserBase):
    password: str

class UserResponse(UserBase):
    id: int
    is_active: bool
    is_verified_seller: bool
    status: str
    penalty_balance: float

    class Config:
        from_attributes = True

# --- SCHEMAS DE VEHÍCULOS ---
class VehicleCreate(BaseModel):
    type: str
    brand: str
    model: str
    year: int
    price: float
    vin_number: str
    mileage: int

class VehicleResponse(VehicleCreate):
    id: int
    owner_id: int
    photo_url: str
    is_available: bool

    class Config:
        from_attributes = True

# --- SCHEMAS DE REPORTES (Seguridad) ---
class ReportCreate(BaseModel):
    target_user_id: int
    reason: str
    description: str

class ReportResponse(ReportCreate):
    id: int
    reporter_id: int
    is_validated: bool
    created_at: datetime

    class Config:
        from_attributes = True