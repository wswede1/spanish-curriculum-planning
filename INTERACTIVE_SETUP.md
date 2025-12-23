# Interactive Lesson System - Setup Guide

This guide covers the setup and usage of the interactive Spanish curriculum system with embedded questions, auto-grading, AI feedback, and Schoology integration.

## Overview

The system enhances static HTML lesson plans with:
- **Embedded question forms** (multiple choice and short answer)
- **Auto-grading** for multiple choice questions
- **AI feedback** from Claude for short answers (encouraging, identity-centered)
- **Completion tracking** in SQLite database
- **Schoology sync** for 100/50 completion grades

## Architecture

```
Frontend (HTML + JavaScript)
    ↓
FastAPI Backend
    ↓
├── Claude AI (feedback generation)
├── SQLite Database (tracking)
└── Schoology API (grade sync)
```

## Setup Instructions

### 1. Install Dependencies

```bash
# Install all requirements
pip install -r requirements.txt

# Verify installation
python -c "import fastapi, anthropic, sqlalchemy; print('✅ All dependencies installed')"
```

### 2. Configure Environment Variables

Create a `.env` file in the project root:

```bash
# Required: Anthropic API for AI feedback
ANTHROPIC_API_KEY=your_anthropic_api_key_here

# Optional: Schoology integration
SCHOOLOGY_CONSUMER_KEY=your_consumer_key
SCHOOLOGY_CONSUMER_SECRET=your_consumer_secret
SCHOOLOGY_DOMAIN=school.schoology.com

# Optional: Database (defaults to SQLite)
DATABASE_URL=sqlite:///./curriculum_tracking.db
```

### 3. Initialize Database

```bash
# The database will be created automatically when you start the API
# Or manually initialize:
python -c "from src.backend.database import init_db; init_db(); print('✅ Database initialized')"
```

### 4. Start the Backend API

```bash
# Start the FastAPI server
cd src
python -m backend.api

# Or with uvicorn directly:
uvicorn backend.api:app --reload --port 8000

# API will be available at: http://localhost:8000
# API docs at: http://localhost:8000/docs
```

### 5. Generate Interactive Lesson Plans

```bash
# Generate interactive HTML (uses lesson_plan_interactive.html.j2 template)
python scripts/generate_lesson.py \
    --unit avancemos1/u2l2_interactive_example \
    --lesson 1 \
    --format html \
    --template interactive \
    --output ./output

# Open the generated HTML file in a browser
open output/2_2_1_interactive.html
```

## Usage Workflow

### For Teachers

1. **Create Enhanced YAML**
   - Add `questions` section to activities
   - Define multiple choice questions with answer keys
   - Define short answer questions with rubrics

2. **Generate Interactive HTML**
   ```bash
   python scripts/generate_lesson.py -u avancemos1/u2l2_interactive_example -l 1 -f html
   ```

3. **Deploy HTML**
   - Upload to web server or LMS
   - Share link with students
   - Ensure backend API is accessible

4. **Monitor Completions**
   ```bash
   # View student progress via API
   curl http://localhost:8000/api/student-progress/student123
   ```

5. **Sync to Schoology**
   ```bash
   curl -X POST http://localhost:8000/api/sync-schoology \
     -H "Content-Type: application/json" \
     -d '{
       "section_id": "12345",
       "assignment_id": "67890",
       "lesson_number": "2.2.1"
     }'
   ```

### For Students

1. **Open Lesson HTML**
   - Navigate to the interactive lesson page

2. **Enter Student Info**
   - Student ID
   - Full name
   - Heritage speaker status (optional)

3. **Complete Activities**
   - Answer multiple choice questions
   - Write short answer responses
   - Responses auto-save to browser localStorage

4. **Submit**
   - Click "Enviar Respuestas" for each activity
   - Receive instant feedback for MC questions
   - Receive AI feedback for short answers

5. **Review Feedback**
   - Feedback displayed in Spanish
   - Encouraging, identity-centered messages
   - Specific suggestions for improvement

## YAML Question Format

### Multiple Choice Example

```yaml
questions:
  multiple_choice:
    - question_id: "unique_id_here"
      question_text: "¿Donde estas ahora?"
      options:
        - label: "A"
          text: "Estoy en la clase"
        - label: "B"
          text: "Estoy en la cafeteria"
        - label: "C"
          text: "Estoy en el gimnasio"
      correct_answer: "A"  # Or "ANY" for self-expression questions
      explanation: "¡Correcto! Estas en la clase."
      points: 1
```

### Short Answer Example

```yaml
questions:
  short_answer:
    - question_id: "journal_entry"
      question_text: "Escribe sobre tu dia escolar."
      rubric: |
        Evalúa:
        1. Uso de estructuras objetivo (estar + lugar/emoción)
        2. Expresión personal auténtica
        3. Claridad en la comunicación
        No te enfoques solo en gramática - valora la comunicación.
      sample_response: "Hoy estoy en la clase de español..."
      min_words: 20
      max_words: 100
      target_structures:
        - "estar + location"
        - "estar + feeling"
      heritage_speaker_rubric: |
        Para hablantes de herencia:
        - Valora fluidez natural
        - Enfócate en registro académico
        - No corrijas variaciones dialectales válidas
```

## API Endpoints

### POST `/api/submit-activity`
Submit student responses for an activity.

**Request:**
```json
{
  "student_info": {
    "student_id": "student123",
    "student_name": "Juan Pérez",
    "is_heritage_speaker": false
  },
  "lesson_number": "2.2.1",
  "activity_name": "Entrada: Donde estoy",
  "multiple_choice_answers": [
    {
      "question_id": "warmup_location",
      "selected_answer": "A"
    }
  ],
  "short_answer_responses": [
    {
      "question_id": "journal_entry",
      "response_text": "Hoy estoy en la clase..."
    }
  ]
}
```

**Response:**
```json
{
  "success": true,
  "completed": true,
  "mc_results": {
    "warmup_location": {
      "selected": "A",
      "correct": true,
      "explanation": "¡Correcto!"
    }
  },
  "ai_feedback": {
    "journal_entry": {
      "feedback": "Full feedback text",
      "strengths": "What you did well...",
      "improvements": "One suggestion...",
      "assessment": "Overall assessment...",
      "encouraging_message": "Keep up the great work!"
    }
  },
  "overall_message": "¡Excelente trabajo!"
}
```

### GET `/api/student-progress/{student_id}`
Get student's progress across all lessons.

### POST `/api/sync-schoology`
Sync completion grades to Schoology.

### GET `/api/activity-feedback/{submission_id}`
Retrieve detailed feedback for a specific submission.

## Grading System

### Completion-Based Grading
- **100 points**: Activity completed with all questions answered
- **50 points**: Activity incomplete or not submitted
- NO actual scoring of content - just completion tracking

### Feedback Philosophy
- Encouraging and identity-centered
- Focus on communication over grammar perfection
- Specific suggestions with examples
- Celebrate student expression

### Heritage Speaker Differentiation
- Enhanced rubrics for heritage speakers
- Value cultural/linguistic knowledge
- Focus on academic register
- Don't correct valid dialectal variations

## Troubleshooting

### Database Issues
```bash
# Reset database
rm curriculum_tracking.db
python -c "from src.backend.database import init_db; init_db()"
```

### API Connection Errors
- Verify backend is running: `curl http://localhost:8000/`
- Check CORS settings in `src/backend/api.py`
- Update `API_URL` in HTML template if using different port

### Claude API Errors
- Verify `ANTHROPIC_API_KEY` is set correctly
- Check API key has sufficient credits
- Review error logs in backend console

### Schoology Sync Failures
- Verify OAuth credentials are correct
- Check section_id and assignment_id are valid
- Review Schoology API rate limits
- Check error_message in SchoologySync table

## Customization

### Change AI Feedback Tone
Edit the prompt in `src/backend/claude_service.py` in the `_build_feedback_prompt` method.

### Modify Grading Logic
Edit `grade_multiple_choice` function in `src/backend/api.py` to load answer keys from database.

### Custom HTML Styling
Edit CSS in `src/curriculum/templates/lesson_plan_interactive.html.j2`.

### Add New Question Types
1. Add model to `src/curriculum/models/questions.py`
2. Update YAML parsing in lesson builder
3. Update HTML template to render new question type
4. Update JavaScript to handle submission

## Production Deployment

### Backend Deployment
```bash
# Use production-ready server
gunicorn -w 4 -k uvicorn.workers.UvicornWorker backend.api:app

# Or with Docker
docker build -t spanish-curriculum-api .
docker run -p 8000:8000 --env-file .env spanish-curriculum-api
```

### Security Considerations
1. **Configure CORS** properly in `api.py`
2. **Use HTTPS** for API endpoints
3. **Secure API keys** - never commit .env
4. **Validate input** on backend
5. **Rate limiting** for API endpoints
6. **Student authentication** - add proper auth system

### Database Scaling
For production with many students, consider:
- PostgreSQL instead of SQLite
- Update `DATABASE_URL` in .env
- Add database migrations (Alembic)
- Implement connection pooling

## Next Steps

1. **Add Authentication**: Integrate with school SSO or Google Sign-In
2. **Analytics Dashboard**: Build teacher dashboard for viewing all student progress
3. **Batch Operations**: Add bulk grading and feedback export
4. **Offline Mode**: Enable offline work with sync when online
5. **Mobile Optimization**: Enhance CSS for mobile devices
6. **Question Bank**: Build reusable question library
7. **Peer Review**: Add peer feedback features
8. **Voice Responses**: Allow audio recording for speaking practice

## Support

For issues or questions:
1. Check API documentation at `http://localhost:8000/docs`
2. Review error logs in backend console
3. Check browser console for JavaScript errors
4. Verify YAML syntax with a YAML validator

## Example Complete Workflow

```bash
# 1. Setup
pip install -r requirements.txt
cp .env.example .env  # Edit with your API keys

# 2. Start backend
cd src
python -m backend.api

# 3. Generate interactive lesson (in another terminal)
python scripts/generate_lesson.py \
    -u avancemos1/u2l2_interactive_example \
    -l 1 \
    -f html \
    -o ./output

# 4. Open in browser
open output/2_2_1_interactive.html

# 5. Student completes and submits
# (Use the HTML interface)

# 6. Check student progress
curl http://localhost:8000/api/student-progress/student123

# 7. Sync to Schoology
curl -X POST http://localhost:8000/api/sync-schoology \
  -H "Content-Type: application/json" \
  -d '{"section_id": "12345", "assignment_id": "67890", "lesson_number": "2.2.1"}'
```

## Files Created/Modified

### New Files
- `src/curriculum/models/questions.py` - Question data models
- `src/backend/__init__.py` - Backend package
- `src/backend/database.py` - Database models and setup
- `src/backend/api.py` - FastAPI application
- `src/backend/claude_service.py` - Claude AI integration
- `src/backend/schoology_service.py` - Schoology API integration
- `src/curriculum/templates/lesson_plan_interactive.html.j2` - Interactive HTML template
- `data/units/avancemos1/u2l2_interactive_example.yaml` - Example with questions

### Modified Files
- `src/curriculum/models/lesson.py` - Added questions field
- `src/curriculum/models/unit.py` - Added questions field
- `requirements.txt` - Added FastAPI, SQLAlchemy, Uvicorn

### Lesson Builder Update Needed
- Update `src/curriculum/generators/lesson_builder.py` to parse questions from YAML
- Add template option for interactive vs static HTML
