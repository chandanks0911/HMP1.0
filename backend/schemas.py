# backend/schemas.py

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date

# --------- Registration Schema ---------
class RegisterSchema(BaseModel):
    hostel_name: str = Field(..., example="Sunrise Hostel")
    phone: str = Field(..., example="9876543210")
    password: str = Field(..., example="securePassword")

# --------- Login Schema ---------
class LoginSchema(BaseModel):
    phone: str = Field(..., example="9876543210")
    password: str = Field(..., example="securePassword")

# --------- Token Schema ---------
class TokenSchema(BaseModel):
    access_token: str
    token_type: str

# --------- Resident Schemas ---------
class ResidentBase(BaseModel):
    name: str
    phone: str
    room_no: str
    age: Optional[int] = None
    aadhar: Optional[str] = None
    doj: Optional[date] = None  # Stored as YYYY-MM-DD format

class ResidentCreate(ResidentBase):
    pass

class ResidentResponse(ResidentBase):
    rui: str

    class Config:
        from_attributes = True

class ResidentAuditResponse(BaseModel):
    rui: str
    name: Optional[str]
    phone: Optional[str]
    room_no: Optional[str]
    age: Optional[int]
    aadhar: Optional[str]
    doj: Optional[date]
    action: str  # "update" or "delete"
    timestamp: str

    class Config:
        from_attributes = True

# --------- Room Schemas ---------
class HostelRoomBase(BaseModel):
    room_no: str
    bed_capacity: int
    beds_occupied: int = 0 
    description: Optional[str] | None = None

class HostelRoomCreate(HostelRoomBase):
    beds_occupied: int | None = None

class HostelRoomUpdate(BaseModel):
    bed_capacity: int | None = None
    beds_occupied: int | None = None
    description: str | None = None

class HostelRoomResponse(HostelRoomBase):
    id: int
    beds_occupied: int

    class Config:
        orm_mode = True


# --------- Payment Schemas ---------
class PaymentCreate(BaseModel):
    rui: str
    amount_paid: float
    payment_date: date

# class PaymentResponse(PaymentCreate):
#     payment_date: date

class ResidentDuesResponse(BaseModel):
    rui: str
    due_amount: float
    last_paid_date: date | None
    next_due_date: date

    class Config:
        from_attributes  = True

class PaymentResponse(BaseModel):
    id: int
    rui: str
    amount_paid: float
    payment_date: date

    class Config:
        orm_mode = True

class PaginatedPaymentResponse(BaseModel):
    total: int
    payments: List[PaymentResponse]