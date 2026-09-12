from typing import cast

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from backend import models
from backend.dependencies import get_db


router = APIRouter(
    prefix="/analytics",
    tags=["Learning Analytics"]
)


@router.get("/student/{user_id}")
def get_student_analytics(
    user_id: int,
    db: Session = Depends(get_db)
):
    user = db.query(models.User).filter(
        models.User.id == user_id
    ).first()

    if not user:
        raise HTTPException(
            status_code=404,
            detail="Student not found"
        )

    results = (
        db.query(models.AssessmentResult)
        .filter(models.AssessmentResult.user_id == user_id)
        .all()
    )

    if not results:
        return {
            "student_id": user.id,
            "student_name": user.name,
            "message": "No assessment results available",
            "topic_performance": [],
            "weak_topics": [],
            "strong_topics": [],
            "recommendations": []
        }

    topic_scores = {}

    for result in results:
        assessment = db.query(models.Assessment).filter(
            models.Assessment.id == result.assessment_id
        ).first()

        if not assessment:
            continue

        topic = db.query(models.Topic).filter(
            models.Topic.id == assessment.topic_id
        ).first()

        if not topic:
            continue

        if topic.id not in topic_scores:
            topic_scores[topic.id] = {
                "topic_id": topic.id,
                "topic_name": topic.name,
                "scores": []
            }

        score = cast(float, result.score)
        topic_scores[topic.id]["scores"].append(score)

    topic_performance = []
    weak_topics = []
    strong_topics = []
    recommendations = []

    for topic_data in topic_scores.values():
        scores = topic_data["scores"]

        average_score = round(
            sum(scores) / len(scores),
            2
        )

        performance = {
            "topic_id": topic_data["topic_id"],
            "topic_name": topic_data["topic_name"],
            "average_score": average_score,
            "attempts": len(scores)
        }

        topic_performance.append(performance)

        if average_score < 50:
            weak_topics.append(performance)

            recommendations.append({
                "topic_id": topic_data["topic_id"],
                "topic_name": topic_data["topic_name"],
                "priority": "High",
                "recommendation": (
                    f"Review the fundamentals of "
                    f"{topic_data['topic_name']} and attempt "
                    "beginner-level practice questions."
                )
            })

        elif average_score < 70:
            recommendations.append({
                "topic_id": topic_data["topic_id"],
                "topic_name": topic_data["topic_name"],
                "priority": "Medium",
                "recommendation": (
                    f"Practice additional questions on "
                    f"{topic_data['topic_name']} to improve "
                    "understanding."
                )
            })

        else:
            strong_topics.append(performance)

    all_scores = [
        cast(float, result.score)
        for result in results
    ]

    overall_score = round(
        sum(all_scores) / len(all_scores),
        2
    )

    return {
        "student_id": user.id,
        "student_name": user.name,
        "overall_score": overall_score,
        "total_assessments": len(results),
        "topic_performance": topic_performance,
        "weak_topics": weak_topics,
        "strong_topics": strong_topics,
        "recommendations": recommendations
    }