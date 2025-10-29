# backend/routes/residents.py

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from fastapi.security import OAuth2PasswordBearer
from schemas import ResidentCreate, ResidentResponse
from routes.hostel_rooms import update_beds_occupied
from models import Resident, ResidentAudit, HostelRoom
from database import get_dynamic_session
from security import decode_access_token, get_current_user
from utils.rui_generator import generate_rui
from datetime import datetime

router = APIRouter(tags=["Resident Management"])
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="login")

# Dependency to get the DB session from token
def get_db_from_token(token: str = Depends(oauth2_scheme)) -> Session:
    payload = decode_access_token(token)
    db_name = payload.get("db_name")
    if not db_name:
        raise HTTPException(status_code=400, detail="Invalid token. db_name missing.")
    return get_dynamic_session(db_name)

# -------------------- ROUTES --------------------

@router.post("/residents/add", response_model=ResidentResponse)
def add_resident(resident: ResidentCreate,current_user: dict = Depends(get_current_user)):
    db_name = current_user["db_name"]
    db = get_dynamic_session(db_name)

    try:
        rui = generate_rui(db, resident.room_no)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    
    new_resident = Resident(**resident.dict(),rui=rui)
    db.add(new_resident)
    update_beds_occupied(db, resident.room_no)
    db.commit()
    db.refresh(new_resident)
    # resident = db.execute(select(Resident).where(Resident.phone == "1234567890")).scalars().first()   # debug of ORM object detachment
    return new_resident

@router.get("/residents", response_model=list[ResidentResponse])
def get_all_residents(db: Session = Depends(get_db_from_token)):
    return db.query(Resident).order_by(Resident.room_no).all()

@router.get("/residents/search", response_model=list[ResidentResponse])
def search_resident(query: str, db: Session = Depends(get_db_from_token)):
    return db.query(Resident).filter((Resident.name.ilike(f"%{query}%")) |(Resident.room_no == query)).all()

@router.put("/residents/edit/{rui}", response_model=ResidentResponse)
def edit_resident(rui: str,resident_update: ResidentCreate,current_user: dict = Depends(get_current_user)):
    db_name = current_user["db_name"]
    db = get_dynamic_session(db_name)
    resident = db.query(Resident).filter_by(rui=rui).first()
    if not resident:
        raise HTTPException(status_code=404, detail="Resident not found")

    if "room_no" in resident_update.dict() and resident_update.room_no != resident.room_no:
        new_room_no = resident_update.room_no
        new_room = db.query(HostelRoom).filter_by(room_no=new_room_no).first()
        if not new_room:
            raise HTTPException(status_code=400, detail="Target room not found")
        occupied_beds = db.query(Resident).filter_by(room_no=new_room_no).count()
        if occupied_beds >= new_room.bed_capacity:
            raise HTTPException(status_code=400, detail="Target room is already full")
        
        try:
            new_rui = generate_rui(db, new_room_no)
        except ValueError as e:
            raise HTTPException(status_code=400, detail=str(e))
        resident.rui = new_rui        

    audit = ResidentAudit(
        rui=resident.rui,
        name=resident.name,
        phone=resident.phone,
        room_no=resident.room_no,
        age=resident.age,
        aadhar=resident.aadhar,
        doj=resident.doj,
        action="update",
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        )
    db.add(audit)

    for key, value in resident_update.dict().items():
        setattr(resident, key, value)
    
    try:
        update_beds_occupied(db, resident.room_no)
        update_beds_occupied(db, resident_update.room_no)
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    db.commit()
    db.refresh(resident)
    return resident

@router.delete("/residents/delete/{rui}")
def delete_resident(rui: str,current_user: dict = Depends(get_current_user)):
    db_name = current_user["db_name"]
    db = get_dynamic_session(db_name)
    id = rui
    resident = db.query(Resident).filter_by(rui=id).first()
    if not resident:
        raise HTTPException(status_code=404, detail="Resident not found")
    
    audit = ResidentAudit(
        rui=resident.rui,
        name=resident.name,
        phone=resident.phone,
        room_no=resident.room_no,
        age=resident.age,
        aadhar=resident.aadhar,
        doj=resident.doj,
        action="delete",
        timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    )
    db.add(audit)
    db.delete(resident)
    db.commit()
    update_beds_occupied(db, resident.room_no)
    return {"message": f"Resident ID {rui} deleted successfully"}