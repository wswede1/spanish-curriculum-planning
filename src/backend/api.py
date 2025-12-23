"""FastAPI application for interactive curriculum backend."""

import os
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session
from dotenv import load_dotenv

# Load .env file from project root (parent of src directory)
env_path = Path(__file__).parent.parent.parent / ".env"
load_dotenv(dotenv_path=env_path)

from backend.database import (
    get_session,
    init_db,
    StudentSubmission,
    AIFeedback,
    SchoologySync,
)
from backend.ai_provider import get_ai_provider, list_available_providers
from backend.schoology_service import SchoologyService


# Initialize FastAPI app
app = FastAPI(
    title="Spanish Curriculum API",
    description="Backend for interactive Spanish lesson plans",
    version="1.0.0",
)

# Configure CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
ai_service = None  # Will be initialized on first use
schoology_service = None  # Initialize when credentials are available


def get_ai_service():
    """Get or initialize the AI feedback service."""
    global ai_service
    if ai_service is None:
        try:
            ai_service = get_ai_provider()
            provider_name = os.getenv("AI_PROVIDER", "gemini")
            print(f"✅ AI feedback service initialized: {provider_name}")
        except ValueError as e:
            print(f"⚠️  Warning: {e}")
            print("AI feedback will not be available until credentials are configured.")
    return ai_service


# Request/Response Models
class StudentInfo(BaseModel):
    """Student identification."""

    student_id: str
    student_name: str
    is_heritage_speaker: bool = False


class MultipleChoiceAnswer(BaseModel):
    """Answer to a multiple choice question."""

    question_id: str
    selected_answer: str


class ShortAnswerResponse(BaseModel):
    """Answer to a short answer question."""

    question_id: str
    response_text: str


class ActivitySubmission(BaseModel):
    """Complete activity submission from student."""

    student_info: StudentInfo
    lesson_number: str
    activity_name: str
    multiple_choice_answers: List[MultipleChoiceAnswer] = []
    short_answer_responses: List[ShortAnswerResponse] = []


class FeedbackResponse(BaseModel):
    """Feedback response from server."""

    success: bool
    completed: bool
    mc_results: Dict[str, Any]  # Results for multiple choice
    ai_feedback: Dict[str, Any]  # AI feedback for short answers
    overall_message: str


class SchoologyGradeSync(BaseModel):
    """Request to sync grades to Schoology."""

    section_id: str
    assignment_id: str
    lesson_number: str


# API Endpoints

@app.on_event("startup")
async def startup_event():
    """Initialize database on startup."""
    init_db()
    print("✅ Database initialized")


@app.get("/")
async def root():
    """Health check endpoint."""
    provider_name = os.getenv("AI_PROVIDER", "gemini")
    return {
        "status": "online",
        "service": "Spanish Curriculum API",
        "version": "1.0.0",
        "ai_provider": provider_name,
    }


@app.get("/api/ai-providers")
async def get_providers():
    """Get information about available AI providers."""
    providers = list_available_providers()
    current_provider = os.getenv("AI_PROVIDER", "gemini")

    return {
        "current_provider": current_provider,
        "available_providers": providers,
    }


@app.post("/api/submit-activity", response_model=FeedbackResponse)
async def submit_activity(
    submission: ActivitySubmission, background_tasks: BackgroundTasks
):
    """Process student activity submission and return feedback.

    Args:
        submission: Complete activity submission with answers
        background_tasks: FastAPI background tasks for async processing

    Returns:
        FeedbackResponse with grading results and AI feedback
    """
    db = get_session()

    try:
        # Create submission record
        db_submission = StudentSubmission(
            student_id=submission.student_info.student_id,
            student_name=submission.student_info.student_name,
            lesson_number=submission.lesson_number,
            activity_name=submission.activity_name,
            submission_data={
                "mc_answers": [a.dict() for a in submission.multiple_choice_answers],
                "short_answers": [
                    s.dict() for s in submission.short_answer_responses
                ],
            },
            is_heritage_speaker=submission.student_info.is_heritage_speaker,
            completed=True,
        )
        db.add(db_submission)
        db.commit()
        db.refresh(db_submission)

        # Grade multiple choice questions
        mc_results = await grade_multiple_choice(
            submission.multiple_choice_answers, submission.lesson_number, submission.activity_name
        )

        # Generate AI feedback for short answers
        ai_feedback = {}
        for short_answer in submission.short_answer_responses:
            feedback = await generate_ai_feedback(
                submission_id=db_submission.id,
                question_id=short_answer.question_id,
                response_text=short_answer.response_text,
                lesson_number=submission.lesson_number,
                activity_name=submission.activity_name,
                is_heritage_speaker=submission.student_info.is_heritage_speaker,
                db=db,
            )
            ai_feedback[short_answer.question_id] = feedback

        # Determine completion
        completed = len(mc_results) > 0 or len(ai_feedback) > 0

        # Schedule Schoology sync in background
        background_tasks.add_task(
            schedule_schoology_sync,
            student_id=submission.student_info.student_id,
            lesson_number=submission.lesson_number,
            completed=completed,
            db=db,
        )

        return FeedbackResponse(
            success=True,
            completed=completed,
            mc_results=mc_results,
            ai_feedback=ai_feedback,
            overall_message="¡Excelente trabajo! Tu respuesta ha sido enviada.",
        )

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        db.close()


async def grade_multiple_choice(
    answers: List[MultipleChoiceAnswer], lesson_number: str, activity_name: str
) -> Dict[str, Any]:
    """Grade multiple choice questions against answer key.

    Args:
        answers: List of student answers
        lesson_number: Lesson identifier
        activity_name: Activity identifier

    Returns:
        Dict with grading results for each question
    """
    # TODO: Load answer key from database or config file
    # For now, return placeholder results
    results = {}
    for answer in answers:
        results[answer.question_id] = {
            "selected": answer.selected_answer,
            "correct": True,  # Placeholder - compare with answer key
            "explanation": "Correcto!",
        }
    return results


async def generate_ai_feedback(
    submission_id: int,
    question_id: str,
    response_text: str,
    lesson_number: str,
    activity_name: str,
    is_heritage_speaker: bool,
    db: Session,
) -> Dict[str, Any]:
    """Generate AI feedback for a short answer response.

    Args:
        submission_id: Database ID of submission
        question_id: Question identifier
        response_text: Student's response
        lesson_number: Lesson identifier
        activity_name: Activity identifier
        is_heritage_speaker: Whether student is heritage speaker
        db: Database session

    Returns:
        Dict with AI-generated feedback
    """
    try:
        # Get AI service
        service = get_ai_service()
        if service is None:
            return {
                "feedback": "AI feedback no disponible. Por favor configura las credenciales del API.",
                "strengths": "",
                "improvements": "",
                "assessment": "",
                "encouraging_message": "",
            }

        # TODO: Load question details and rubric from database
        # For now, use a generic rubric
        feedback = service.generate_feedback(
            student_response=response_text,
            question_text="Describe tu experiencia",
            rubric="Evalúa la claridad, uso de vocabulario, y expresión personal",
            target_structures=["estar", "ir a"],
            is_heritage_speaker=is_heritage_speaker,
        )

        # Store feedback in database
        db_feedback = AIFeedback(
            submission_id=submission_id,
            question_id=question_id,
            student_response=response_text,
            feedback_text=feedback["feedback"],
            feedback_data=feedback,
        )
        db.add(db_feedback)
        db.commit()

        return feedback

    except Exception as e:
        print(f"Error generating AI feedback: {e}")
        return {
            "feedback": "Error generando retroalimentación. Por favor intenta de nuevo.",
            "strengths": "",
            "improvements": "",
            "assessment": "",
            "encouraging_message": "",
        }


async def schedule_schoology_sync(
    student_id: str, lesson_number: str, completed: bool, db: Session
):
    """Schedule grade sync to Schoology (background task).

    Args:
        student_id: Student identifier
        lesson_number: Lesson identifier
        completed: Whether activity was completed
        db: Database session
    """
    # Record sync intent
    grade = 100 if completed else 50

    sync_record = SchoologySync(
        student_id=student_id,
        lesson_number=lesson_number,
        schoology_assignment_id="TBD",  # Will be configured
        grade_synced=False,
        completion_grade=grade,
    )
    db.add(sync_record)
    db.commit()


@app.get("/api/activity-feedback/{submission_id}")
async def get_activity_feedback(submission_id: int):
    """Retrieve feedback for a specific submission.

    Args:
        submission_id: Database ID of submission

    Returns:
        Dict with submission details and feedback
    """
    db = get_session()

    try:
        submission = (
            db.query(StudentSubmission)
            .filter(StudentSubmission.id == submission_id)
            .first()
        )

        if not submission:
            raise HTTPException(status_code=404, detail="Submission not found")

        feedback = (
            db.query(AIFeedback)
            .filter(AIFeedback.submission_id == submission_id)
            .all()
        )

        return {
            "submission": {
                "id": submission.id,
                "student_id": submission.student_id,
                "student_name": submission.student_name,
                "lesson_number": submission.lesson_number,
                "activity_name": submission.activity_name,
                "completed": submission.completed,
                "submitted_at": submission.submitted_at.isoformat(),
            },
            "feedback": [
                {
                    "question_id": f.question_id,
                    "feedback_data": f.feedback_data,
                }
                for f in feedback
            ],
        }
    finally:
        db.close()


@app.post("/api/sync-schoology")
async def sync_to_schoology(sync_request: SchoologyGradeSync):
    """Sync completion grades to Schoology for a lesson.

    Args:
        sync_request: Sync configuration with section and assignment IDs

    Returns:
        Dict with sync results
    """
    if not schoology_service:
        raise HTTPException(
            status_code=503,
            detail="Schoology integration not configured",
        )

    db = get_session()

    try:
        # Get all pending syncs for this lesson
        pending_syncs = (
            db.query(SchoologySync)
            .filter(
                SchoologySync.lesson_number == sync_request.lesson_number,
                SchoologySync.grade_synced == False,
            )
            .all()
        )

        # Prepare grades for batch submission
        grades = [
            {
                "student_id": sync.student_id,
                "grade": sync.completion_grade,
            }
            for sync in pending_syncs
        ]

        # Submit to Schoology
        results = schoology_service.batch_submit_grades(
            section_id=sync_request.section_id,
            assignment_id=sync_request.assignment_id,
            grades=grades,
        )

        # Update sync records
        for sync, result in zip(pending_syncs, results):
            if result["success"]:
                sync.grade_synced = True
                sync.synced_at = datetime.utcnow()
            else:
                sync.error_message = result.get("error", "Unknown error")

        db.commit()

        return {
            "success": True,
            "synced": sum(1 for r in results if r["success"]),
            "failed": sum(1 for r in results if not r["success"]),
            "results": results,
        }

    finally:
        db.close()


@app.get("/api/student-progress/{student_id}")
async def get_student_progress(student_id: str, lesson_number: str | None = None):
    """Get progress for a student across lessons.

    Args:
        student_id: Student identifier
        lesson_number: Optional filter by lesson

    Returns:
        Dict with student progress data
    """
    db = get_session()

    try:
        query = db.query(StudentSubmission).filter(
            StudentSubmission.student_id == student_id
        )

        if lesson_number:
            query = query.filter(StudentSubmission.lesson_number == lesson_number)

        submissions = query.all()

        return {
            "student_id": student_id,
            "total_submissions": len(submissions),
            "completed": sum(1 for s in submissions if s.completed),
            "submissions": [
                {
                    "id": s.id,
                    "lesson_number": s.lesson_number,
                    "activity_name": s.activity_name,
                    "completed": s.completed,
                    "submitted_at": s.submitted_at.isoformat(),
                }
                for s in submissions
            ],
        }
    finally:
        db.close()


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
