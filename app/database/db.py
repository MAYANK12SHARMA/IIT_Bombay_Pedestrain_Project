from app.database.session import SessionLocal

# Dependency for database session
def get_db():

    db = SessionLocal()

    try:
        yield db

    finally:
        db.close()