from fastapi import FastAPI

app = FastAPI(
    title="AI-Powered Personalized Learning Platform",
    version="1.0.0"
)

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