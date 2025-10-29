# backend/database.py

import logging
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker, declarative_base
from urllib.parse import quote

logger = logging.getLogger(__name__)

# --- CENTRAL DB SETUP ---
CENTRAL_DB_URL = f"mysql+pymysql://hmmaster:{quote('hm@123')}@localhost/central_db"
central_engine = create_engine(CENTRAL_DB_URL, echo=True)
CentralSessionLocal = sessionmaker(bind=central_engine)
CentralBase = declarative_base()
DynamicBase = declarative_base()

def get_central_session():
    db = CentralSessionLocal()
    try:
        yield db
    finally:
        db.close()

# --- DYNAMIC DB SETUP ---
def get_dynamic_engine(db_name: str):
    db_url = f"mysql+pymysql://hmmaster:{quote('hm@123')}@localhost/{db_name}"
    return create_engine(db_url, echo=True)

def get_dynamic_session(db_name: str):
    engine = get_dynamic_engine(db_name)
    return sessionmaker(bind=engine)()

# --- Utility: Create dynamic DB and table ---
def create_hostel_database(phone: str):
    db_name = f"db_{phone}"

    logger.info(f"Creating database for phone: {phone}")
    admin_engine = create_engine(CENTRAL_DB_URL, echo=True)

    with admin_engine.connect() as conn:
        conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {db_name}"))
        conn.commit()
        logger.info(f"Database {db_name} created or already exists.")

    try:
        logger.info("Preparing to create table: residents, hostel_rooms, residents_audit")
        dynamic_engine = get_dynamic_engine(db_name)
        DynamicBase.metadata.create_all(bind=dynamic_engine)
        logger.info("✅ Resident table creation successful.")

    except Exception as e:
        logger.error(f"❌ Error creating residents table: {str(e)}")
        raise
