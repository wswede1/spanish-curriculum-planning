#!/usr/bin/env python3
"""Quick test of AI feedback generation."""

import requests
import json

# Test data
data = {
    "student_info": {
        "student_id": "test123",
        "student_name": "Test Student",
        "is_heritage_speaker": False
    },
    "lesson_number": "2.2.1",
    "activity_name": "Test Activity",
    "multiple_choice_answers": [],
    "short_answer_responses": [{
        "question_id": "test_question",
        "response_text": "Hoy estoy en la clase de español. Me siento muy emocionado porque estamos aprendiendo cosas nuevas. Voy a la biblioteca después de clase para estudiar más."
    }]
}

print("🧪 Testing AI feedback generation...")
print()

response = requests.post(
    "http://localhost:8000/api/submit-activity",
    json=data,
    timeout=30
)

if response.status_code == 200:
    result = response.json()
    print("✅ SUCCESS! Response received:")
    print()
    print(json.dumps(result, indent=2, ensure_ascii=False))
    print()

    # Check if AI feedback was generated
    if result.get("ai_feedback"):
        print("🤖 AI Feedback generated:")
        for question_id, feedback in result["ai_feedback"].items():
            print(f"\n📝 Question: {question_id}")
            print(f"Feedback preview: {feedback.get('feedback', 'N/A')[:200]}...")
    else:
        print("⚠️  No AI feedback in response")
else:
    print(f"❌ ERROR: Status {response.status_code}")
    print(response.text)
