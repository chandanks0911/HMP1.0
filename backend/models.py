# backend/models.py

from sqlalchemy import Column, Integer, String, Date, ForeignKey, Float
from database import CentralBase, DynamicBase
from sqlalchemy.orm import relationship

# -------- Central DB Model --------
class HostelOwner(CentralBase):
    __tablename__ = "hostel_owners"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    hostel_name = Column(String(100), nullable=False)
    phone = Column(String(15), unique=True, index=True, nullable=False)
    password = Column(String(255), nullable=False)
    db_name = Column(String(100), nullable=False)

# -------- Dynamic DB Model --------

class HostelRoom(DynamicBase):
    __tablename__ = "hostel_rooms"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    room_no = Column(String(10), unique=True, nullable=False)
    bed_capacity = Column(Integer, nullable=False)
    beds_occupied = Column(Integer, default=0, nullable=False)
    description = Column(String(255), nullable=True)

class Resident(DynamicBase):
    __tablename__ = "residents"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(15), nullable=False)
    room_no = Column(String(10), nullable=False)
    age = Column(Integer, nullable=True)
    doj = Column(Date, nullable=False)
    rui = Column(String(20), unique=True, nullable=False)
    aadhar = Column(String(12), nullable=True)

class ResidentAudit(DynamicBase):
    __tablename__ = "residents_audit"

    id = Column(Integer, primary_key=True, autoincrement=True, index=True)
    name = Column(String(100), nullable=False)
    phone = Column(String(15), nullable=False)
    room_no = Column(String(10), nullable=False)
    age = Column(Integer, nullable=True)
    doj = Column(Date, nullable=False)
    rui = Column(String(20), nullable=False)
    aadhar = Column(String(12), nullable=True)
    action = Column(String(10), nullable=False)  # "UPDATE" or "DELETE"
    timestamp = Column(String(25), nullable=False)  # Time of action
    
# Return the Resident model dynamically (for dynamic databases)
def create_resident_model():
    return Resident

class FeeStructure(DynamicBase):
    __tablename__ = "fee_structure"
    id = Column(Integer, primary_key=True, index=True)
    room_type = Column(Integer, unique=True)
    monthly_rent = Column(Float, nullable=False)

class FeeStructure(DynamicBase):
    __tablename__ = "fee_structure"

    id = Column(Integer, primary_key=True, index=True)
    room_type = Column(Integer, unique=True, nullable=False)
    monthly_rent = Column(Float, nullable=False)
    security_deposit = Column(Float, nullable=False, default=0.0)
    other_charges = Column(Float, nullable=True, default=0.0)

class ResidentDues(DynamicBase):
    __tablename__ = "resident_dues"
    rui = Column(String(20), primary_key=True, index=True)
    due_amount = Column(Float, default=0.0)
    last_paid_date = Column(Date, nullable=True)
    next_due_date = Column(Date, nullable=False)
    payments = relationship("Payments", back_populates="resident")

class Payments(DynamicBase):
    __tablename__ = "payments"
    id = Column(Integer, primary_key=True, index=True)
    rui = Column(String(20), ForeignKey("resident_dues.rui"), nullable=False)
    amount_paid = Column(Float, nullable=False)
    payment_date = Column(Date, nullable=False)
    resident = relationship("ResidentDues", back_populates="payments")

# ResidentDues.payments = relationship("Payments", back_populates="resident")
