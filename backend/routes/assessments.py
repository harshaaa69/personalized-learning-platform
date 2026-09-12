from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend import models, schemas
from backend.dependencies import get_db


router = APIRouter(
    prefix="/assessments",
    tags=["Assessments"]
)


@router.post("/", response_model=schemas.AssessmentResponse)
def create_assessment(
    assessment: schemas.AssessmentCreate,
    db: Session = Depends(get_db)
):
    course = db.query(models.Course).filter(
        models.Course.id == assessment.course_id
    ).first()

    if not course:
        raise HTTPException(
            status_code=404,
            detail="Course not found"
        )

    topic = db.query(models.Topic).filter(
        models.Topic.id == assessment.topic_id
    ).first()

    if not topic:
        raise HTTPException(
            status_code=404,
            detail="Topic not found"
        )

    if topic.course_id != assessment.course_id:
        raise HTTPException(
            status_code=400,
            detail="Topic does not belong to the selected course"
        )

    db_assessment = models.Assessment(
        title=assessment.title,
        course_id=assessment.course_id,
        topic_id=assessment.topic_id
    )

    db.add(db_assessment)
    db.commit()
    db.refresh(db_assessment)

    return db_assessment


@router.get("/")
def get_assessments(
    db: Session = Depends(get_db)
):
    return db.query(models.Assessment).all()


@router.post(
    "/results",
    response_model=schemas.AssessmentResultResponse
)
def create_result(
    result: schemas.AssessmentResultCreate,
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(
        models.User.id == result.user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    assessment = db.query(models.Assessment).filter(
        models.Assessment.id == result.assessment_id
    ).first()

    if not assessment:
        raise HTTPException(
            status_code=404,
            detail="Assessment not found"
        )

    if result.score < 0 or result.score > 100:
        raise HTTPException(
            status_code=400,
            detail="Score must be between 0 and 100"
        )

    db_result = models.AssessmentResult(
        user_id=result.user_id,
        assessment_id=result.assessment_id,
        score=result.score
    )

    db.add(db_result)
    db.commit()
    db.refresh(db_result)

    return db_result


@router.get("/results")
def get_results(
    db: Session = Depends(get_db)
):
    return db.query(models.AssessmentResult).all()