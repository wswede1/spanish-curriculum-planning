"""Core lesson and activity models."""

from typing import Literal, Any

from pydantic import BaseModel, Field


class LearningObjective(BaseModel):
    """ACTFL-style can-do statement with proficiency level."""

    can_do: str = Field(..., description="ACTFL-style can-do statement")
    proficiency_level: str = Field(
        ..., description="ACTFL proficiency level (e.g., Novice Mid, Intermediate Low)"
    )
    mode: Literal["Interpersonal", "Interpretive", "Presentational"] = Field(
        ..., description="Communication mode"
    )


class Activity(BaseModel):
    """A single activity within a lesson."""

    title: str = Field(..., description="Activity title")
    duration_min: int = Field(..., ge=1, description="Duration in minutes")
    activity_type: Literal["warm-up", "input", "guided-practice", "output", "closure"] = Field(
        ..., description="Type of activity in lesson flow"
    )
    description: str = Field(..., description="Brief description of the activity")
    materials: list[str] = Field(default_factory=list, description="Required materials")
    instructions_teacher: str = Field(..., description="Detailed instructions for teacher")
    instructions_students: str = Field(..., description="Instructions to display/share with students")
    differentiation_heritage: str = Field(
        ..., description="Differentiation notes for heritage speakers"
    )
    auto_gradable: bool = Field(
        default=False, description="Whether this can be auto-graded in Schoology"
    )
    ai_feedback_enabled: bool = Field(
        default=False, description="Whether AI feedback should be provided"
    )
    station_number: int | None = Field(
        default=None, description="Station number if part of station rotation"
    )
    questions: Any | None = Field(
        default=None, description="QuestionSet for this activity (interactive questions)"
    )


class Lesson(BaseModel):
    """A complete daily lesson plan."""

    date: str | None = Field(default=None, description="Lesson date (YYYY-MM-DD)")
    unit: str = Field(..., description="Unit identifier (e.g., 'Unidad 2')")
    lesson_number: str = Field(..., description="Lesson number (e.g., '2.2.1')")
    title: str = Field(..., description="Lesson title")
    essential_question: str = Field(
        ..., description="Identity-centered essential question (not grammar-focused)"
    )
    cultural_connection: str = Field(..., description="Cultural connection or context")
    objectives: list[LearningObjective] = Field(
        ..., description="Learning objectives for this lesson"
    )
    target_grammar: list[str] = Field(
        default_factory=list, description="Grammar structures (emerge from communication)"
    )
    vocabulary_focus: list[str] = Field(
        default_factory=list, description="Key vocabulary for this lesson"
    )
    warm_up: Activity = Field(..., description="Opening warm-up activity")
    activities: list[Activity] = Field(
        ..., description="Main lesson activities (including stations)"
    )
    closure: Activity = Field(..., description="Closing/exit ticket activity")
    homework: Activity | None = Field(default=None, description="Optional homework assignment")
    total_duration_min: int = Field(default=0, description="Total lesson duration in minutes")

    def model_post_init(self, __context) -> None:
        """Calculate total duration after initialization."""
        if self.total_duration_min == 0:
            total = self.warm_up.duration_min + self.closure.duration_min
            total += sum(a.duration_min for a in self.activities)
            if self.homework:
                total += self.homework.duration_min
            object.__setattr__(self, "total_duration_min", total)

