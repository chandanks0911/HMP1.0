from celery import Celery
from database import get_dynamic_session
from models import ResidentDues, Resident, FeeStructure
from datetime import date, timedelta

# Configure Celery
celery = Celery("tasks", broker="redis://localhost:6379/0")

@celery.task
def update_dues():
    """ Runs on the 1st of every month to update resident dues """
    today = date.today()
    if today.day != 1:
        return "Not the first day of the month"

    # Fetch all hostel databases (for simplicity, assume a list of db_names)
    db_names = ["db_1234567890", "db_0987654321"]  # Fetch dynamically in real implementation

    for db_name in db_names:
        db = get_dynamic_session(db_name)
        residents = db.query(ResidentDues).all()

        for resident_due in residents:
            # Fetch room_type to get monthly rent
            resident = db.query(Resident).filter_by(rui=resident_due.rui).first()
            if not resident:
                continue  # Skip if resident not found

            fee_structure = db.query(FeeStructure).filter_by(room_type=resident.room_type).first()
            if not fee_structure:
                continue  # Skip if no fee structure

            monthly_rent = fee_structure.monthly_rent

            # Calculate how many months have passed
            months_due = (today.year - resident_due.next_due_date.year) * 12 + (today.month - resident_due.next_due_date.month)

            if months_due > 0:
                resident_due.due_amount += months_due * monthly_rent
                resident_due.next_due_date += timedelta(days=30 * months_due)  # Move to next cycle

        db.commit()

    return "Resident dues updated for all databases"

