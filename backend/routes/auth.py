# backend/routes/auth.py

import logging
from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.orm import Session
from database import CentralSessionLocal, create_hostel_database, get_central_session
from models import HostelOwner
from schemas import RegisterSchema, LoginSchema, TokenSchema
from security import verify_password, create_access_token, get_password_hash

# Setup logger
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# Optional: Add a handler if not already set
if not logger.handlers:
    handler = logging.StreamHandler()
    formatter = logging.Formatter('%(asctime)s - %(levelname)s - %(message)s')
    handler.setFormatter(formatter)
    logger.addHandler(handler)

router = APIRouter(tags=["Auth"])

# --- Register Endpoint ---
@router.post("/register")
def register_user(data: RegisterSchema, db: Session = Depends(get_central_session)):

    try:
        # Check if phone already exists
        if db.query(HostelOwner).filter_by(phone=data.phone).first():
            logger.warning("Phone number already registered: %s", data.phone)
            raise HTTPException(status_code=400, detail="Phone number already registered")

        else:
            # Save user to central_db
            db_name = f"db_{data.phone}"
            hashed_pw = get_password_hash(data.password)
            owner = HostelOwner(
                hostel_name=data.hostel_name,
                phone=data.phone,
                password=hashed_pw,
                db_name=db_name
            )
            db.add(owner)
            db.flush()
            db.commit()
            db.refresh(owner)

            saved = db.query(HostelOwner).filter_by(phone=data.phone).first()
            if saved:
                logger.info(f"Inserted successfully: {saved.phone}")
            else:
                logger.warning("Insert failed.")
                raise HTTPException(status_code=500, detail="Failed to insert user")
            
            # Create dynamic DB and resident table
            logger.info("Creating dynamic DB for phone: %s", data.phone)
            create_hostel_database(data.phone)

            logger.info("Registration successful for phone: %s", data.phone)
            return {"message": "Registration successful"}

    except Exception as e:
        import traceback
        traceback.print_exc()
        logger.error("Registration failed for phone: %s | Error: %s", data.phone, str(e))
        raise HTTPException(status_code=500, detail="Internal Server Error")

# --- Login Endpoint ---
@router.post("/login", response_model=TokenSchema)
def login_user(data: LoginSchema, db: Session = Depends(get_central_session)):
    logger.info("Login attempt for phone: %s", data.phone)

    user = db.query(HostelOwner).filter_by(phone=data.phone).first()

    if not user or not verify_password(data.password, user.password):
        logger.warning("Invalid login attempt for phone: %s", data.phone)
        raise HTTPException(status_code=401, detail="Invalid phone number or password")

    access_token = create_access_token({"sub": data.phone, "db_name": user.db_name})
    logger.info("Login successful for phone: %s", data.phone)
    
    return {"access_token": access_token, "token_type": "bearer"}
