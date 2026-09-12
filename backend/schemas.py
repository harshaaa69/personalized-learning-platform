from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    name: str
    email: EmailStr
    role: str


class UserResponse(BaseModel):
    id: int
    name: str
    email: EmailStr
    role: str

    class Config:
        from_attributes = True


class CourseCreate(BaseModel):
    name: str
    description: str | None = None


class CourseResponse(BaseModel):
    id: int
    name: str
    description: str | None = None

    class Config:
        from_attributes = True


class TopicCreate(BaseModel):
    name: str
    course_id: int


class TopicResponse(BaseModel):
    id: int
    name: str
    course_id: int

    class Config:
        from_attributes = True


class AssessmentCreate(BaseModel):
    title: str
    course_id: int
    topic_id: int


class AssessmentResponse(BaseModel):
    id: int
    title: str
    course_id: int
    topic_id: int

    class Config:
        from_attributes = True


class AssessmentResultCreate(BaseModel):
    user_id: int
    assessment_id: int
    score: float


class AssessmentResultResponse(BaseModel):
    id: int
    user_id: int
    assessment_id: int
    score: float

    class Config:
        from_attributes = True