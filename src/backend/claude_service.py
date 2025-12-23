"""Claude AI integration for generating student feedback."""

import os
from typing import Dict, Any
from anthropic import Anthropic


class ClaudeFeedbackService:
    """Service for generating AI feedback using Claude."""

    def __init__(self, api_key: str | None = None):
        """Initialize Claude client.

        Args:
            api_key: Anthropic API key. If not provided, reads from ANTHROPIC_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not self.api_key:
            raise ValueError("ANTHROPIC_API_KEY must be set")
        self.client = Anthropic(api_key=self.api_key)

    def generate_feedback(
        self,
        student_response: str,
        question_text: str,
        rubric: str,
        target_structures: list[str] | None = None,
        is_heritage_speaker: bool = False,
        sample_response: str = "",
    ) -> Dict[str, Any]:
        """Generate detailed feedback for a student's short answer response.

        Args:
            student_response: The student's answer in Spanish
            question_text: The question that was asked
            rubric: Evaluation rubric for the response
            target_structures: Grammar structures to evaluate
            is_heritage_speaker: Whether student is a heritage speaker
            sample_response: Sample answer for guidance

        Returns:
            Dict containing structured feedback with keys:
            - feedback: Full feedback text in Spanish
            - strengths: What the student did well
            - improvements: Specific suggestions
            - assessment: Overall assessment
            - encouraging_message: Supportive closing
        """
        # Build the prompt
        prompt = self._build_feedback_prompt(
            student_response=student_response,
            question_text=question_text,
            rubric=rubric,
            target_structures=target_structures or [],
            is_heritage_speaker=is_heritage_speaker,
            sample_response=sample_response,
        )

        # Call Claude API
        message = self.client.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1000,
            temperature=0.7,
            messages=[{"role": "user", "content": prompt}],
        )

        # Parse response
        feedback_text = message.content[0].text
        return self._parse_feedback(feedback_text)

    def _build_feedback_prompt(
        self,
        student_response: str,
        question_text: str,
        rubric: str,
        target_structures: list[str],
        is_heritage_speaker: bool,
        sample_response: str,
    ) -> str:
        """Build the prompt for Claude to generate feedback."""
        heritage_note = ""
        if is_heritage_speaker:
            heritage_note = """
IMPORTANTE: Este estudiante es hablante de herencia. Tus comentarios deben:
- Valorar su conocimiento cultural y lingüístico
- Enfocarse en registro académico y estructuras formales
- Celebrar su fluidez mientras ofreces refinamiento
- No corregir variaciones dialectales válidas
"""

        structures_text = ""
        if target_structures:
            structures_text = f"\nEstructuras objetivo a evaluar: {', '.join(target_structures)}"

        sample_text = ""
        if sample_response:
            sample_text = f"\n\nRespuesta de ejemplo:\n{sample_response}"

        prompt = f"""Eres un profesor de español de escuela secundaria que proporciona retroalimentación alentadora y específica.

PREGUNTA:
{question_text}

RESPUESTA DEL ESTUDIANTE:
{student_response}

RÚBRICA DE EVALUACIÓN:
{rubric}
{structures_text}
{sample_text}
{heritage_note}

FORMATO DE RETROALIMENTACIÓN REQUERIDO:

Proporciona retroalimentación en español siguiendo EXACTAMENTE este formato:

## Lo que hiciste bien ✓
[2-3 puntos específicos que el estudiante hizo bien, enfocados en comunicación e identidad, no solo gramática]

## Una sugerencia para mejorar 📝
[UNA sugerencia específica y accionable, con ejemplo]

## Reflexión general 💭
[Evaluación breve del trabajo en relación a la pregunta esencial sobre identidad]

## Mensaje de ánimo 🌟
[Mensaje breve y auténtico que celebre el esfuerzo del estudiante]

IMPORTANTE:
- Usa un tono positivo y alentador
- Enfócate en la comunicación significativa, no solo corrección gramatical
- Sé específico con ejemplos de SU texto
- Mantén las sugerencias accionables y limitadas a UNA cosa principal
- Celebra la expresión de identidad y experiencia personal
- Usa emojis moderadamente para un tono amigable
"""
        return prompt

    def _parse_feedback(self, feedback_text: str) -> Dict[str, Any]:
        """Parse the structured feedback from Claude's response."""
        sections = {
            "feedback": feedback_text,
            "strengths": "",
            "improvements": "",
            "assessment": "",
            "encouraging_message": "",
        }

        # Try to extract sections
        lines = feedback_text.split("\n")
        current_section = None

        for line in lines:
            line_lower = line.lower().strip()

            if "lo que hiciste bien" in line_lower or "fortalezas" in line_lower:
                current_section = "strengths"
                continue
            elif "sugerencia" in line_lower or "mejorar" in line_lower:
                current_section = "improvements"
                continue
            elif "reflexión" in line_lower or "evaluación" in line_lower:
                current_section = "assessment"
                continue
            elif "ánimo" in line_lower or "mensaje" in line_lower:
                current_section = "encouraging_message"
                continue
            elif line.startswith("#"):
                continue

            if current_section and line.strip():
                sections[current_section] += line + "\n"

        # Clean up sections
        for key in sections:
            if key != "feedback":
                sections[key] = sections[key].strip()

        return sections

    def batch_generate_feedback(
        self, submissions: list[Dict[str, Any]]
    ) -> list[Dict[str, Any]]:
        """Generate feedback for multiple submissions.

        Args:
            submissions: List of submission dicts with keys:
                - student_response
                - question_text
                - rubric
                - target_structures (optional)
                - is_heritage_speaker (optional)

        Returns:
            List of feedback dicts
        """
        results = []
        for submission in submissions:
            try:
                feedback = self.generate_feedback(**submission)
                results.append({"success": True, "feedback": feedback})
            except Exception as e:
                results.append({"success": False, "error": str(e)})
        return results
