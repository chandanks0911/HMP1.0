from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from datetime import date, datetime
from database import get_dynamic_session
from models import Payments, ResidentDues
from schemas import PaymentCreate, PaymentResponse, PaginatedPaymentResponse
from security import get_current_user
from utils.pagination import paginate_query

router = APIRouter(prefix="/payments", tags=["Payment Management"])

@router.post("/add", response_model=PaymentResponse)
def add_payment(payment: PaymentCreate, current_user: dict = Depends(get_current_user)):
    db_name = current_user["db_name"]
    db = get_dynamic_session(db_name)
    
    resident_due = db.query(ResidentDues).filter(ResidentDues.rui == payment.rui).first()
    if not resident_due:
        raise HTTPException(status_code=404, detail="Resident dues record not found")
    
    new_payment = Payments(
        rui=payment.rui,
        amount_paid=payment.amount_paid,
        payment_date=date.today()
    )
    db.add(new_payment)
    
    resident_due.due_amount -= payment.amount_paid
    resident_due.last_paid_date = date.today()

    # if resident_due.due_amount < 0:
    #     resident_due.due_amount = 0

    db.commit()
    db.refresh(new_payment)

    return new_payment

@router.get("/resident/{rui}", response_model=list[PaymentResponse])
def get_resident_payment(
    rui: int,
    page: int = Query(1, ge=1),
    page_size = Query(10, ge=1, le=100),
    current_user : dict = Depends(get_current_user)
):

    db_name = current_user["db_name"]
    db = get_dynamic_session(db_name)
    
    query = db.query(Payments).filter(Payments.rui == rui).order_by(Payments.payment_date.desc())
    paginated = paginate_query(query, page, page_size)
    
    if not paginated["payments"]:
        raise HTTPException(status_code=404, detail="No payments found for this resident")
    
    return paginated

@router.get("/all", response_model=PaginatedPaymentResponse)
def get_resident_payment(
    page: int = Query(1, ge=1),
    page_size = Query(10, ge=1, le=100),
    current_user : dict = Depends(get_current_user)
):
    db_name = current_user["db_name"]
    db = get_dynamic_session(db_name)

    total = db.query(Payments).count()

    query = (db.query(Payments).order_by(Payments.payment_date.desc()).offset((page - 1) * page_size).limit(page_size))
    paginated = paginate_query(query, page, page_size)
    
    return {"total": total, "payments": paginated}

@router.get("/date-range", response_model=list[PaymentResponse])
def get_payments_by_date_range(
    start_date: str = Query(..., description="Start date in YYYY-MM-DD format"),
    end_date: str = Query(..., description="End date in YYYY-MM-DD format"),
    rui: str = Query(None, description="Resident Unique ID (optional)"),
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Number of records per page"),
    current_user: dict = Depends(get_current_user)
):
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d").date()
        end = datetime.strptime(end_date, "%Y-%m-%d").date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format. Use YYYY-MM-DD")

    if start > end:
        raise HTTPException(status_code=400, detail="Start date must be before end date")

    db_name = current_user["db_name"]
    db = get_dynamic_session(db_name)

    query = db.query(Payments).filter(Payments.payment_date.between(start, end))

    if rui:
        query = query.filter(Payments.rui == rui)

    # payments = (query.order_by(Payments.payment_date.desc()).offset((page - 1) * page_size).limit(page_size).all())
    query = query.order_by(Payments.payment_date.desc())

    return paginate_query(query,page,page_size)