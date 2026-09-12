from fastapi import FastAPI

from backend.database import Base, engine
from backend import models
from backend.routes import users, courses, topics, assessments, analytics


Base.metadata.create_all(bind=engine)


app = FastAPI(
    title="AI-Powered Personalized Learning Platform",
    version="1.0.0",
    description="Backend API for the personalized learning platform using Adaptive RAG and Local LLMs"
)


app.include_router(users.router)
app.include_router(courses.router)
app.include_router(topics.router)
app.include_router(assessments.router)
app.include_router(analytics.router)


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