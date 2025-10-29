from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pathlib import Path
from routes import auth, residents, hostel_rooms, payments, dues
from models import CentralBase
from database import central_engine
import logging

# Setup logger
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

# app = FastAPI(title="Hostel Management API")
app = FastAPI(
    title="Hostel Management API",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json"
)

# This creates all missing tables 
CentralBase.metadata.create_all(bind=central_engine)

# Allow frontend access (adjust origin for production)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Register route files
app.include_router(auth.router)
app.include_router(hostel_rooms.router)
app.include_router(residents.router)
app.include_router(payments.router)
app.include_router(dues.router)

@app.get("/")
def read_root():
    logger.info("✅ Root endpoint was called!")
    return {"message": "Hostel Management API is running"}

# Serve dashboard.html from the "templates" folder
# @app.get("/dashboard", response_class=HTMLResponse)
# async def dashboard():
#     dashboard_path = Path("./../frontend/templates/dashboard.html")  # New location
#     if dashboard_path.exists():
#         return HTMLResponse(content=dashboard_path.read_text(), status_code=200)
#     return HTMLResponse(content="Dashboard not found", status_code=404)



