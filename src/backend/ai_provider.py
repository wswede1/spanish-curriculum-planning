"""AI Provider abstraction for switching between different AI services."""

import os
from typing import Dict, Any, Protocol


class AIFeedbackProvider(Protocol):
    """Protocol defining the interface for AI feedback providers."""

    def generate_feedback(
        self,
        student_response: str,
        question_text: str,
        rubric: str,
        target_structures: list[str] | None = None,
        is_heritage_speaker: bool = False,
        sample_response: str = "",
    ) -> Dict[str, Any]:
        """Generate detailed feedback for a student's response.

        Returns:
            Dict with keys: feedback, strengths, improvements, assessment, encouraging_message
        """
        ...


def get_ai_provider(provider_name: str | None = None) -> AIFeedbackProvider:
    """Factory function to get the configured AI provider.

    Args:
        provider_name: Name of provider ("gemini" or "claude").
                      If None, reads from AI_PROVIDER env var.

    Returns:
        Configured AI provider instance

    Raises:
        ValueError: If provider is not supported or credentials missing
    """
    if provider_name is None:
        provider_name = os.getenv("AI_PROVIDER", "gemini").lower()

    if provider_name == "gemini":
        from backend.gemini_service import GeminiFeedbackService
        return GeminiFeedbackService()
    elif provider_name == "claude":
        from backend.claude_service import ClaudeFeedbackService
        return ClaudeFeedbackService()
    else:
        raise ValueError(
            f"Unsupported AI provider: {provider_name}. "
            "Supported providers: 'gemini', 'claude'"
        )


def list_available_providers() -> Dict[str, Dict[str, Any]]:
    """Get information about available AI providers.

    Returns:
        Dict mapping provider names to their info (cost, limits, etc.)
    """
    return {
        "gemini": {
            "name": "Google Gemini",
            "model": "gemini-1.5-flash",
            "cost": "FREE",
            "free_tier": True,
            "limits": "60 requests/minute, 1500 requests/day",
            "env_var": "GOOGLE_API_KEY",
            "get_key_url": "https://makersuite.google.com/app/apikey",
            "recommended": True,
        },
        "claude": {
            "name": "Anthropic Claude",
            "model": "claude-3-5-sonnet",
            "cost": "~$0.01-0.02 per feedback",
            "free_tier": False,
            "limits": "Rate limited by API key tier",
            "env_var": "ANTHROPIC_API_KEY",
            "get_key_url": "https://console.anthropic.com/",
            "recommended": False,
        },
    }
