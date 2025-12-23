"""Google Gemini AI integration for generating student feedback."""

import os
from typing import Dict, Any
from google import genai
from google.genai import types


class GeminiFeedbackService:
    """Service for generating AI feedback using Google Gemini (FREE tier available)."""

    def __init__(self, api_key: str | None = None):
        """Initialize Gemini client.

        Args:
            api_key: Google API key. If not provided, reads from GOOGLE_API_KEY env var.
        """
        self.api_key = api_key or os.getenv("GOOGLE_API_KEY")
        if not self.api_key:
            raise ValueError("GOOGLE_API_KEY must be set")

        # Initialize the client
        self.client = genai.Client(api_key=self.api_key)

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

        try:
            # Call Gemini API with the new client
            response = self.client.models.generate_content(
                model='models/gemini-2.5-flash',  # Latest FREE tier Gemini model
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0.7,
                    top_p=0.95,
                    max_output_tokens=2048,  # Increased for complete feedback
                    safety_settings=[
                        types.SafetySetting(
                            category='HARM_CATEGORY_HATE_SPEECH',
                            threshold='BLOCK_NONE'
                        ),
                        types.SafetySetting(
                            category='HARM_CATEGORY_HARASSMENT',
                            threshold='BLOCK_NONE'
                        ),
                        types.SafetySetting(
                            category='HARM_CATEGORY_SEXUALLY_EXPLICIT',
                            threshold='BLOCK_NONE'
                        ),
                        types.SafetySetting(
                            category='HARM_CATEGORY_DANGEROUS_CONTENT',
                            threshold='BLOCK_NONE'
                        ),
                    ],
                ),
            )

            # Parse response
            feedback_text = response.text
            return self._parse_feedback(feedback_text)

        except Exception as e:
            print(f"Error generating feedback with Gemini: {e}")
            # Return fallback feedback
            return {
                "feedback": "Error generando retroalimentación. Por favor intenta de nuevo.",
                "strengths": "",
                "improvements": "",
                "assessment": "",
                "encouraging_message": "",
            }

    def _build_feedback_prompt(
        self,
        student_response: str,
        question_text: str,
        rubric: str,
        target_structures: list[str],
        is_heritage_speaker: bool,
        sample_response: str,
    ) -> str:
        """Build the prompt for Gemini to generate feedback."""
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
        """Parse the structured feedback from Gemini's response."""
        sections = {
            "feedback": feedback_text,  # Always include full text
            "strengths": "",
            "improvements": "",
            "assessment": "",
            "encouraging_message": "",
        }

        # Try to extract sections - be more lenient with parsing
        lines = feedback_text.split("\n")
        current_section = None

        for i, line in enumerate(lines):
            line_lower = line.lower().strip()

            # Check for section headers (only match ## headers or lines with emojis)
            # Be more specific to avoid matching content that contains keywords
            is_header = line.startswith("#") or any(emoji in line for emoji in ["✓", "📝", "💭", "🌟"])

            if is_header and ("lo que hiciste bien" in line_lower or "fortalezas" in line_lower or "✓" in line):
                current_section = "strengths"
                continue
            elif is_header and ("sugerencia" in line_lower or "mejorar" in line_lower or "📝" in line):
                current_section = "improvements"
                continue
            elif is_header and ("reflexión" in line_lower or "evaluación" in line_lower or "general" in line_lower or "💭" in line):
                current_section = "assessment"
                continue
            elif is_header and ("ánimo" in line_lower or "mensaje" in line_lower or "🌟" in line):
                current_section = "encouraging_message"
                continue
            elif line.startswith("#"):
                # Skip headers but don't reset section
                continue

            # Add content to current section
            if current_section and line.strip():
                # Don't skip lines with bullets or formatting
                sections[current_section] += line + "\n"

        # Clean up sections
        for key in sections:
            if key != "feedback":
                sections[key] = sections[key].strip()

        # If parsing failed, use the full feedback for all sections
        if not any([sections["strengths"], sections["improvements"],
                    sections["assessment"], sections["encouraging_message"]]):
            # Fallback: just show the full feedback in all fields
            sections["strengths"] = feedback_text
            sections["improvements"] = "Ver retroalimentación completa arriba"
            sections["assessment"] = "Ver retroalimentación completa arriba"
            sections["encouraging_message"] = "¡Sigue practicando!"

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
