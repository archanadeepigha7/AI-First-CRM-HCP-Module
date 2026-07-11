import logging
from app.core.db import SessionLocal, engine, Base
from app.models.database import HCP

# Set up logger
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def seed_db():
    logger.info("Initializing database tables...")
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        logger.info("Seeding HCP profiles...")
        demo_hcps = [
            {
                "name": "Dr. Smith",
                "specialty": "Oncology",
                "hospital": "Metro General Hospital",
                "email": "smith@metrogeneral.com",
                "phone": "555-0192"
            },
            {
                "name": "Dr. John",
                "specialty": "Cardiology",
                "hospital": "Saint Jude Hospital",
                "email": "john@stjude.org",
                "phone": "555-0143"
            },
            {
                "name": "Dr. Jane",
                "specialty": "Neurology",
                "hospital": "City Neuroscience Center",
                "email": "jane@cityneuro.com",
                "phone": "555-0177"
            }
        ]
        
        for hcp_data in demo_hcps:
            existing = db.query(HCP).filter(HCP.name == hcp_data["name"]).first()
            if not existing:
                hcp = HCP(**hcp_data)
                db.add(hcp)
                logger.info(f"Added {hcp_data['name']} ({hcp_data['specialty']}) to seed script list.")
            else:
                logger.info(f"{hcp_data['name']} already exists. Skipping.")
                
        db.commit()
        logger.info("Database seeding completed successfully.")
    except Exception as e:
        db.rollback()
        logger.error(f"Error during seeding: {e}")
        raise e
    finally:
        db.close()

if __name__ == "__main__":
    seed_db()
