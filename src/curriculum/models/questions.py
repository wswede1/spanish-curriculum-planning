"""Question models for interactive activities."""

from typing import Literal
from pydantic import BaseModel, Field


class MultipleChoiceOption(BaseModel):
    """A single option for a multiple choice question."""

    label: str = Field(..., description="Option label (e.g., 'A', 'B', 'C')")
    text: str = Field(..., description="Option text displayed to student")


class MultipleChoiceQuestion(BaseModel):
    """A multiple choice question with auto-grading."""

    question_id: str = Field(..., description="Unique identifier for this question")
    question_text: str = Field(..., description="Question text in Spanish")
    options: list[MultipleChoiceOption] = Field(..., description="Answer options")
    correct_answer: str = Field(..., description="Label of correct answer (e.g., 'A')")
    explanation: str = Field(default="", description="Explanation shown after submission")
    points: int = Field(default=1, description="Point value (for display only)")


class ShortAnswerQuestion(BaseModel):
    """A short answer question with AI feedback."""

    question_id: str = Field(..., description="Unique identifier for this question")
    question_text: str = Field(..., description="Question text in Spanish")
    rubric: str = Field(..., description="Rubric for AI evaluation")
    sample_response: str = Field(
        default="", description="Sample response to guide AI feedback"
    )
    min_words: int = Field(default=10, description="Minimum word count")
    max_words: int = Field(default=100, description="Maximum word count")
    target_structures: list[str] = Field(
        default_factory=list, description="Target grammar structures to use"
    )
    heritage_speaker_rubric: str = Field(
        default="", description="Enhanced rubric for heritage speakers"
    )


class QuestionSet(BaseModel):
    """A set of questions for an activity."""

    activity_name: str = Field(..., description="Name of the activity")
    multiple_choice: list[MultipleChoiceQuestion] = Field(
        default_factory=list, description="Multiple choice questions"
    )
    short_answer: list[ShortAnswerQuestion] = Field(
        default_factory=list, description="Short answer questions"
    )
