"""Unit configuration models for YAML parsing."""

from typing import Any
from pydantic import BaseModel, Field


class StationConfig(BaseModel):
    """Configuration for a single station in station rotation."""

    name: str = Field(..., description="Station name")
    duration_min: int = Field(default=7, description="Time at station in minutes")
    description: str = Field(..., description="What students do at this station")
    materials: list[str] = Field(default_factory=list, description="Materials needed")
    teacher_instructions: str = Field(default="", description="Instructions for teacher")
    student_instructions: str = Field(default="", description="Instructions for students")
    auto_gradable: bool = Field(default=False, description="Can be auto-graded")
    ai_feedback: bool = Field(default=False, description="Uses AI feedback")
    heritage_differentiation: str = Field(
        default="", description="Notes for heritage speaker differentiation"
    )
    questions: Any | None = Field(
        default=None, description="Question set for this station"
    )


class ActivityConfig(BaseModel):
    """Configuration for a lesson activity from YAML."""

    name: str = Field(..., description="Activity name")
    type: str = Field(..., description="Activity type (warm-up, input, etc.)")
    duration_min: int = Field(..., description="Duration in minutes")
    description: str = Field(..., description="Activity description")
    materials: list[str] = Field(default_factory=list, description="Required materials")
    teacher_instructions: str = Field(default="", description="Instructions for teacher")
    student_instructions: str = Field(default="", description="Instructions for students")
    auto_gradable: bool = Field(default=False, description="Can be auto-graded")
    ai_feedback: bool = Field(default=False, description="Uses AI feedback")
    heritage_differentiation: str = Field(
        default="", description="Notes for heritage speaker differentiation"
    )
    questions: Any | None = Field(
        default=None, description="Question set for this activity"
    )


class ObjectiveConfig(BaseModel):
    """Configuration for a learning objective."""

    can_do: str = Field(..., description="ACTFL can-do statement")
    proficiency_level: str = Field(default="Novice Mid", description="ACTFL level")
    mode: str = Field(default="Interpersonal", description="Communication mode")


class LessonConfig(BaseModel):
    """Configuration for a single lesson within a unit."""

    number: str = Field(..., description="Lesson number (e.g., '2.2.1')")
    title: str = Field(default="", description="Lesson title")
    essential_question: str = Field(..., description="Identity-centered essential question")
    target_grammar: list[str] = Field(
        default_factory=list, description="Grammar structures to emerge"
    )
    vocabulary: list[str] = Field(default_factory=list, description="Target vocabulary")
    cultural_connection: str = Field(default="", description="Cultural context")
    objectives: list[ObjectiveConfig] = Field(
        default_factory=list, description="Learning objectives"
    )
    warm_up: ActivityConfig | None = Field(default=None, description="Warm-up activity")
    activities: list[ActivityConfig] = Field(
        default_factory=list, description="Main activities"
    )
    stations: list[StationConfig] = Field(
        default_factory=list, description="Station rotation activities"
    )
    output_activity: ActivityConfig | None = Field(default=None, description="Output activity")
    closure: ActivityConfig | None = Field(default=None, description="Closure activity")
    homework: ActivityConfig | None = Field(default=None, description="Homework")


class UnitConfig(BaseModel):
    """Configuration for an entire unit."""

    title: str = Field(..., description="Unit title")
    level: int = Field(..., description="Course level (1 or 2)")
    unit_number: str = Field(default="", description="Unit number")
    duration_weeks: int = Field(default=3, description="Expected duration in weeks")
    thematic_question: str = Field(..., description="Overarching unit question")
    lessons: list[LessonConfig] = Field(..., description="Lessons in this unit")

