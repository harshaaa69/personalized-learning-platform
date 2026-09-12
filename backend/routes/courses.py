from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from backend import models, schemas
from backend.dependencies import get_db


router = APIRouter(
    prefix="/courses",
    tags=["Courses"]
)


@router.post("/", response_model=schemas.CourseResponse)
def create_course(
    course: schemas.CourseCreate,
    db: Session = Depends(get_db)
):
    db_course = models.Course(
        name=course.name,
        description=course.description
    )

    db.add(db_course)
    db.commit()
    db.refresh(db_course)

    return db_course


@router.get("/")
def get_courses(db: Session = Depends(get_db)):
    return db.query(models.Course).all()