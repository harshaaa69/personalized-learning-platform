from fastapi import FastAPI
from backend.database import Base, engine
from backend import models
from backend.routes import users

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="AI-Powered Personalized Learning Platform",
    version="1.0.0"
)

app.include_router(users.router)

@app.get("/")
def root():
    return {
        "message": "Personalized Learning Platform API is running"
    }

@app.get("/health")
def health_check():
    return {
        "status": "ok"
    }