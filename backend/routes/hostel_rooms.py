from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from models import HostelRoom, Resident
from schemas import HostelRoomCreate, HostelRoomUpdate, HostelRoomResponse
from database import get_dynamic_session
from security import get_current_user

router = APIRouter(tags=["Room Management"])

# --- Update Beds Occupied (Helper Function) ---
def update_beds_occupied(db: Session, room_no: str):
    room = db.query(HostelRoom).filter_by(room_no=room_no).first()
    if room:
        occupied = db.query(Resident).filter_by(room_no=room_no).count()
        room.beds_occupied = occupied
        db.commit()

# --- Create Room ---
@router.post("/hostel_rooms/add", response_model=HostelRoomResponse)
def add_room(room: HostelRoomCreate, current_user: dict = Depends(get_current_user)):
    db = get_dynamic_session(current_user["db_name"])
    if db.query(HostelRoom).filter_by(room_no=room.room_no).first():
        raise HTTPException(status_code=400, detail="Room already exists.")
    # new_room = HostelRoom(**room.dict(), beds_occupied=room.beds_occupied or 0)  # Initialize with 0 beds occupied
    new_room = HostelRoom(room_no = room.room_no,bed_capacity = room.bed_capacity, description = room.description, beds_occupied=room.beds_occupied or 0)
    db.add(new_room)
    db.commit()
    db.refresh(new_room)
    return new_room
    
# --- List All Rooms ---
@router.get("/hostel_rooms", response_model=list[HostelRoomResponse])
def list_rooms(current_user: dict = Depends(get_current_user)):
    db = get_dynamic_session(current_user["db_name"])
    return db.query(HostelRoom).all()

# --- Get Room by room_no ---
@router.get("/hostel_rooms/{room_no}", response_model=HostelRoomResponse)
def get_room_by_no(room_no: str, current_user: dict = Depends(get_current_user)):
    db = get_dynamic_session(current_user["db_name"])
    room = db.query(HostelRoom).filter_by(room_no=room_no).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    return room

# --- Update Room ---
@router.put("/hostel_rooms/{room_no}", response_model=HostelRoomResponse)
def update_room(room_no: str, updates: HostelRoomUpdate, current_user: dict = Depends(get_current_user)):
    db = get_dynamic_session(current_user["db_name"])
    room = db.query(HostelRoom).filter_by(room_no=room_no).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    if updates.bed_capacity is not None:
        room.bed_capacity = updates.bed_capacity
    if updates.description is not None:
        room.description = updates.description
    db.commit()
    db.refresh(room)
    return room

# --- Delete Room ---
@router.delete("/hostel_rooms/{room_no}")
def delete_room(room_no: str, current_user: dict = Depends(get_current_user)):
    db = get_dynamic_session(current_user["db_name"])
    room = db.query(HostelRoom).filter_by(room_no=room_no).first()
    if not room:
        raise HTTPException(status_code=404, detail="Room not found")
    db.delete(room)
    db.commit()
    return {"message": "Room deleted successfully"}

# --- Available Rooms (based on occupancy) ---
@router.get("/hostel_rooms_availability", response_model=list[HostelRoomResponse])
def get_available_rooms(current_user: dict = Depends(get_current_user)):
    db = get_dynamic_session(current_user["db_name"])
    available_rooms = db.query(HostelRoom).filter(HostelRoom.beds_occupied < HostelRoom.bed_capacity).all()
    return available_rooms