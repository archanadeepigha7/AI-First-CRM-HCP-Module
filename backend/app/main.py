from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from app.core.db import engine, Base
from app.api.deps import get_db
from app.models.database import HCP
from app.seed import seed_db
from app.api.endpoints import router as api_router

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup actions
    Base.metadata.create_all(bind=engine)
    try:
        seed_db()
    except Exception as e:
        print(f"Error seeding database on startup: {e}")
    yield
    # Shutdown actions (none)

app = FastAPI(title="AI-First CRM HCP Module API", lifespan=lifespan)
app.include_router(api_router)

@app.get("/")
def read_root():
    return {"status": "ok", "message": "Backend initialized successfully"}

@app.get("/api/hcps")
def get_hcps(db: Session = Depends(get_db)):
    """Retrieve all seeded HCPs to verify database layer."""
    hcps = db.query(HCP).all()
    return [{"id": h.id, "name": h.name, "specialty": h.specialty, "hospital": h.hospital, "email": h.email, "phone": h.phone} for h in hcps]

if __name__ == "__main__":
    import uvicorn
    import sys
    import os
    # Add parent directory to sys.path to allow running main.py directly
    sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
    uvicorn.run("app.main:app", host="0.0.0.0", port=8000, reload=True)
