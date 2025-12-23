# Interactive Spanish Curriculum - Quick Start Guide

Get your interactive lesson system up and running in 5 minutes!

## What You Get

- 📝 **Interactive HTML lesson plans** with embedded forms
- 🤖 **AI feedback** from Claude for short answers (encouraging, identity-centered)
- ✅ **Auto-grading** for multiple choice questions
- 💾 **Completion tracking** in database
- 📊 **Schoology sync** for 100/50 completion grades

## Prerequisites

- Python 3.10 or higher
- Anthropic API key ([Get one here](https://console.anthropic.com/))
- (Optional) Schoology API credentials

## Step 1: Setup Environment

```bash
# Clone or navigate to project directory
cd /path/to/curriculum_planning

# Install dependencies
pip install -r requirements.txt

# Create environment file
cp .env.example .env

# Edit .env and add your Anthropic API key
# REQUIRED: ANTHROPIC_API_KEY=your_key_here
```

## Step 2: Start the Backend

### Option A: Use the quick start script (Recommended)

```bash
./scripts/start_backend.sh
```

### Option B: Manual start

```bash
# Activate virtual environment (if using one)
source venv/bin/activate

# Navigate to src directory
cd src

# Start the server
python -m backend.api

# Or with uvicorn:
uvicorn backend.api:app --reload --port 8000
```

The API will be running at **http://localhost:8000**

View API documentation at **http://localhost:8000/docs**

## Step 3: Generate an Interactive Lesson

```bash
# In a new terminal, navigate to project root
cd /path/to/curriculum_planning

# Generate interactive HTML
python scripts/generate_lesson.py \
    --unit avancemos1/u2l2_interactive_example \
    --lesson 1 \
    --format html \
    --template interactive \
    --output ./output

# Output will be: output/2_2_1_interactive.html
```

## Step 4: Test It Out!

```bash
# Open the generated HTML in your browser
open output/2_2_1_interactive.html

# Or on Windows:
# start output/2_2_1_interactive.html

# Or on Linux:
# xdg-open output/2_2_1_interactive.html
```

**Try it:**
1. Enter student ID and name
2. Answer some questions
3. Click "Enviar Respuestas"
4. See instant feedback!

## Verify Everything Works

### Test 1: Backend Health Check
```bash
curl http://localhost:8000/
# Should return: {"status":"online",...}
```

### Test 2: Submit a Test Activity
```bash
curl -X POST http://localhost:8000/api/submit-activity \
  -H "Content-Type: application/json" \
  -d '{
    "student_info": {
      "student_id": "test123",
      "student_name": "Test Student",
      "is_heritage_speaker": false
    },
    "lesson_number": "2.2.1",
    "activity_name": "Test Activity",
    "multiple_choice_answers": [],
    "short_answer_responses": [{
      "question_id": "test",
      "response_text": "Esta es mi respuesta de prueba"
    }]
  }'
```

### Test 3: Check Student Progress
```bash
curl http://localhost:8000/api/student-progress/test123
```

## Next Steps

### Create Your Own Interactive Lesson

1. **Copy the example YAML:**
   ```bash
   cp data/units/avancemos1/u2l2_interactive_example.yaml \
      data/units/avancemos1/my_lesson.yaml
   ```

2. **Edit your YAML file:**
   - Add your questions to activities
   - Define rubrics for AI feedback
   - Set target structures

3. **Generate:**
   ```bash
   python scripts/generate_lesson.py \
       -u avancemos1/my_lesson \
       -l 1 \
       -f html \
       -t interactive
   ```

### Configure Schoology Sync

1. **Get Schoology API credentials** from your Schoology admin
2. **Add to .env:**
   ```
   SCHOOLOGY_CONSUMER_KEY=your_key
   SCHOOLOGY_CONSUMER_SECRET=your_secret
   SCHOOLOGY_DOMAIN=yourschool.schoology.com
   ```

3. **Create assignment in Schoology** and note the IDs

4. **Sync grades:**
   ```bash
   curl -X POST http://localhost:8000/api/sync-schoology \
     -H "Content-Type: application/json" \
     -d '{
       "section_id": "YOUR_SECTION_ID",
       "assignment_id": "YOUR_ASSIGNMENT_ID",
       "lesson_number": "2.2.1"
     }'
   ```

## Common Issues

### Backend won't start
- Check that no other process is using port 8000
- Verify ANTHROPIC_API_KEY is set in .env
- Check Python version: `python --version` (needs 3.10+)

### Questions not showing in HTML
- Verify your YAML has a `questions:` section under the activity
- Check template is set to `interactive` when generating
- Inspect browser console for JavaScript errors

### AI feedback not working
- Verify ANTHROPIC_API_KEY is valid
- Check API credits at console.anthropic.com
- Look at backend logs for error messages

### Database errors
```bash
# Reset database
rm curriculum_tracking.db
python -c "from src.backend.database import init_db; init_db()"
```

## Production Deployment

For production use, see **INTERACTIVE_SETUP.md** for:
- Deploying with Docker
- Using PostgreSQL instead of SQLite
- Configuring CORS properly
- Adding authentication
- Setting up HTTPS
- Rate limiting

## File Structure

```
curriculum_planning/
├── src/
│   ├── curriculum/
│   │   ├── models/
│   │   │   ├── lesson.py       # Activity and Lesson models
│   │   │   ├── unit.py          # YAML config models
│   │   │   └── questions.py     # Question models (NEW)
│   │   ├── generators/
│   │   │   └── lesson_builder.py  # Builds lessons from YAML
│   │   └── templates/
│   │       ├── lesson_plan.md.j2
│   │       ├── lesson_plan_student.html.j2
│   │       └── lesson_plan_interactive.html.j2 (NEW)
│   └── backend/                 (NEW)
│       ├── api.py              # FastAPI application
│       ├── database.py          # SQLAlchemy models
│       ├── claude_service.py    # AI feedback
│       └── schoology_service.py # Grade sync
├── data/units/
│   └── avancemos1/
│       ├── u2l2.yaml
│       └── u2l2_interactive_example.yaml (NEW)
├── scripts/
│   ├── generate_lesson.py
│   └── start_backend.sh         (NEW)
├── output/                      # Generated lessons
├── .env                         # Your config (create from .env.example)
├── requirements.txt             # Dependencies
├── README.md                    # Project overview
├── QUICKSTART.md                # This file
└── INTERACTIVE_SETUP.md         # Detailed setup guide
```

## Example Complete Workflow

```bash
# 1. Start backend (Terminal 1)
./scripts/start_backend.sh

# 2. Generate lesson (Terminal 2)
python scripts/generate_lesson.py \
    -u avancemos1/u2l2_interactive_example \
    -l 1 \
    -f html \
    -t interactive

# 3. Open in browser
open output/2_2_1_interactive.html

# 4. Complete as student (in browser)
# - Enter student info
# - Answer questions
# - Submit
# - Review feedback

# 5. Check completion in database
curl http://localhost:8000/api/student-progress/your_student_id

# 6. (Optional) Sync to Schoology
curl -X POST http://localhost:8000/api/sync-schoology \
  -H "Content-Type: application/json" \
  -d '{"section_id": "12345", "assignment_id": "67890", "lesson_number": "2.2.1"}'
```

## Getting Help

1. **API Documentation:** http://localhost:8000/docs (when backend is running)
2. **Detailed Setup:** See INTERACTIVE_SETUP.md
3. **Architecture:** See CLAUDE.md
4. **Backend logs:** Check terminal where backend is running
5. **Browser console:** Press F12 in browser for JavaScript errors

## Example YAML Question Format

```yaml
warm_up:
  name: "Entrada: Donde estoy"
  type: "warm-up"
  duration_min: 5
  auto_gradable: true
  ai_feedback: false
  questions:
    multiple_choice:
      - question_id: "warmup_location"
        question_text: "Donde estas ahora?"
        options:
          - label: "A"
            text: "Estoy en la clase"
          - label: "B"
            text: "Estoy en la cafeteria"
        correct_answer: "A"
        explanation: "¡Correcto!"
```

For short answer questions:
```yaml
closure:
  name: "Salida: Reflexion"
  type: "closure"
  duration_min: 5
  auto_gradable: false
  ai_feedback: true
  questions:
    short_answer:
      - question_id: "reflection"
        question_text: "¿Que aprendiste hoy?"
        rubric: |
          Evalúa claridad, uso de vocabulario objetivo,
          y expresión personal auténtica
        min_words: 15
        max_words: 80
        target_structures:
          - "estar + location"
          - "estar + feeling"
```

## Success! 🎉

You're now ready to create interactive, AI-powered Spanish lesson plans!

For more advanced features and production deployment, see **INTERACTIVE_SETUP.md**.

## Quick Reference Commands

```bash
# Generate interactive lesson
python scripts/generate_lesson.py -u UNIT -l LESSON -f html -t interactive

# Start backend
./scripts/start_backend.sh

# Check API health
curl http://localhost:8000/

# View student progress
curl http://localhost:8000/api/student-progress/STUDENT_ID

# Sync to Schoology
curl -X POST http://localhost:8000/api/sync-schoology \
  -H "Content-Type: application/json" \
  -d '{"section_id":"ID","assignment_id":"ID","lesson_number":"X.X.X"}'
```
