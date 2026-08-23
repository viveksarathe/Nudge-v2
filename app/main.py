from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session

from app.db.database import get_db
from app.routers import users, auth

app = FastAPI(title="Nudge API")
app.include_router(auth.router)
app.include_router(users.router)


@app.get("/")
def root():
    return {"message": "Nudge API is running"}


@app.get("/health")
def health():
    return {"status": "healthy"}


@app.get("/db-test")
def db_test(db: Session = Depends(get_db)):
    return {"message": "Database dependency is working"}
