from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend import models, schemas
from backend.dependencies import get_db


router = APIRouter(
    prefix="/topics",
    tags=["Topics"]
)


@router.post("/", response_model=schemas.TopicResponse)
def create_topic(
    topic: schemas.TopicCreate,
    db: Session = Depends(get_db)
):
    db_topic = models.Topic(
        name=topic.name,
        course_id=topic.course_id
    )

    db.add(db_topic)
    db.commit()
    db.refresh(db_topic)

    return db_topic


@router.get("/")
def get_topics(db: Session = Depends(get_db)):
    return db.query(models.Topic).all()