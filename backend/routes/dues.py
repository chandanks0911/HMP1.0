from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session, joinedload
from dateutil.relativedelta import relativedelta
from datetime import date
from database import get_dynamic_session
from models import ResidentDues, Resident, FeeStructure, HostelRoom
from schemas import ResidentDuesResponse
from security import get_current_user

router = APIRouter(prefix="/dues",tags=["Dues Management"])

def process_dues_update(db: Session):
    today = date.today()

    if today.day != 1:
        return {"message":"Dues Update process will update only on 1st of every month"}
    
    resident = db.query(Resident).all()
    updated_dues = []

    resident_fees = db.query(Resident, FeeStructure).join(HostelRoom, Resident.room_no == HostelRoom.room_no).join(FeeStructure, HostelRoom.bed_capacity == FeeStructure.room_type).all()
    for resident,fee in resident_fees:
        dues = db.query(ResidentDues).filter(ResidentDues.rui == resident.rui).first()
        if not dues:
            continue
        
        dues.due_amount += fee.monthly_rent
        dues.next_due_date += relativedelta(months=1)
        updated_dues.append(dues)
    db.bulk_save_objects(updated_dues)
    db.commit()

@router.put("/update")
def update_dues(background_tasks: BackgroundTasks, current_user: dict = Depends(get_current_user)):
    db_name = current_user["db_name"]
    db = get_dynamic_session(db_name)
    background_tasks.add_task(process_dues_update, db)
    return {"message": "Dues update process started in the background"}

@router.get("/resident/{rui}", response_model=ResidentDuesResponse)
def get_resident_dues(rui: str, current_user: dict = Depends(get_current_user)):
    db_name = current_user["db_name"]
    db = get_dynamic_session(db_name)
    dues = db.query(ResidentDues).filter(ResidentDues.rui == rui).first()
    if not dues:
        raise HTTPException(status_code=404, detail="Resident dues not found")
    return dues

@router.get("/all", response_model=list[ResidentDuesResponse])
def get_all_dues(current_user: dict = Depends(get_current_user)):
    db_name = current_user["db_name"]
    db = get_dynamic_session(db_name)
    dues = db.query(ResidentDues).all()
    return dues

@router.get("/pending", response_model=list[ResidentDuesResponse])
def get_pending_dues(current_user: dict = Depends(get_current_user)):
    db_name = current_user["db_name"]
    db = get_dynamic_session(db_name)
    today = date.today()
    pending_dues = db.query(ResidentDues).filter(ResidentDues.next_due_date < today).all()
    return pending_dues

