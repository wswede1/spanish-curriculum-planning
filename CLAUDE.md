# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a curriculum-as-code system for generating Spanish language lesson plans for middle school (Spanish 1 & 2, Avancemos textbook). It uses YAML definitions to generate complete daily lesson plans with Jinja2 templates.

**NEW: Interactive Features** - The system now supports interactive HTML lessons with embedded questions, auto-grading, AI feedback from Claude, and Schoology integration for completion tracking.

## Development Commands

### Setup
```bash
# Install dependencies
pip install -r requirements.txt

# Development dependencies (optional)
pip install -e ".[dev]"
```

### Starting the Interactive Backend (NEW)
```bash
# Quick start script
./scripts/start_backend.sh

# Or manually with uvicorn
cd src && python -m backend.api

# API available at: http://localhost:8000
# API docs at: http://localhost:8000/docs
```

### Generating Lessons
```bash
# Generate a lesson plan (markdown format)
python scripts/generate_lesson.py --unit avancemos1/u2l2 --lesson 1

# Generate interactive HTML with embedded questions (NEW)
python scripts/generate_lesson.py \
    --unit avancemos1/u2l2_interactive_example \
    --lesson 1 \
    --format html \
    --template interactive

# Generate JSON output
python scripts/generate_lesson.py --unit avancemos1/u2l2 --lesson 1 --format json

# Generate HTML (student-facing version)
python scripts/generate_lesson.py --unit avancemos1/u2l2 --lesson 1 --format html --open

# Student template (simplified version)
python scripts/generate_lesson.py --unit avancemos1/u2l2 --lesson 1 --template student

# Output to stdout (useful for testing)
python scripts/generate_lesson.py --unit avancemos1/u2l2 --lesson 1 --stdout

# Specify output directory
python scripts/generate_lesson.py --unit avancemos1/u2l2 --lesson 1 --output ./my-lessons
```

### Code Quality (when dev dependencies installed)
```bash
# Format code
black src/ scripts/

# Lint code
ruff check src/ scripts/
```

## Architecture

### Interactive System Architecture (NEW)

The system now includes a full-stack interactive component:

```
Interactive HTML (Browser)
    ↓ JavaScript/AJAX
FastAPI Backend (src/backend/)
    ├── api.py - REST endpoints
    ├── claude_service.py - AI feedback
    ├── schoology_service.py - Grade sync
    └── database.py - SQLAlchemy models
        ↓
    SQLite/PostgreSQL Database
```

**Key Components:**
- **Frontend**: Interactive HTML with embedded forms, real-time validation, auto-save
- **Backend API**: FastAPI with async support, handles submissions and feedback
- **Claude Integration**: Generates encouraging, identity-centered feedback in Spanish
- **Database**: Tracks student submissions, AI feedback, and Schoology sync status
- **Schoology Sync**: OAuth 1.0 integration for 100/50 completion grading

**Question Types:**
- **Multiple Choice**: Auto-graded against answer key defined in YAML
- **Short Answer**: AI-evaluated using Claude with custom rubrics

### Core Data Flow
1. **YAML Unit Definitions** (`data/units/`) → Parsed into **UnitConfig** objects (`src/curriculum/models/unit.py`)
2. **UnitConfig** → Transformed into **Lesson** objects (`src/curriculum/models/lesson.py`) by **LessonBuilder** (`src/curriculum/generators/lesson_builder.py`)
3. **Lesson** objects → Rendered via **Jinja2 templates** (`src/curriculum/templates/`) → Final output (Markdown/HTML/JSON)

### Key Architectural Patterns

**Two-Model System**: The project uses parallel model hierarchies that serve different purposes:
- **Config models** (`src/curriculum/models/unit.py`): Mirror YAML structure for parsing. Classes: `UnitConfig`, `LessonConfig`, `ActivityConfig`, `StationConfig`
- **Domain models** (`src/curriculum/models/lesson.py`): Represent the final lesson plan structure for rendering. Classes: `Lesson`, `Activity`, `LearningObjective`

The `LessonBuilder` class bridges these two model systems, transforming config models into domain models while handling business logic like:
- Converting station configs into numbered activities
- Setting default values for missing fields
- Calculating total lesson duration

**Template Selection**: The system supports two template modes:
- `teacher`: Detailed lesson plans with full instructions
- `student`: Simplified, classroom-ready versions

Templates are selected in `lesson_builder.py:296-336` (the `generate_lesson` method).

### Pedagogical Constraints

The system enforces identity-centered pedagogy:
- Essential questions focus on student experience (not grammar rules)
- Heritage speaker differentiation is required in all activities
- Activities use auto-grading and AI feedback where specified
- Station rotation activities are converted to numbered guided-practice activities

## Unit YAML Structure

Units are defined in `data/units/{textbook}/{unit}.yaml`:

```yaml
unit:
  title: "Unidad 2: En la escuela"
  level: 1  # Spanish 1 or 2
  thematic_question: "Como es la experiencia escolar en diferentes culturas?"

lessons:
  - number: "2.2.1"
    essential_question: "Como es MI experiencia en la escuela?"
    target_grammar: ["estar + location", "ir + a + place"]
    vocabulary: ["la escuela", "la biblioteca", ...]
    cultural_connection: "Compare school schedules across Spanish-speaking countries"

    objectives:
      - can_do: "I can describe where I am at school"
        proficiency_level: "Novice Mid"
        mode: "Interpersonal"

    warm_up:
      name: "Activity name"
      type: "warm-up"
      duration_min: 5
      description: "Brief description"
      teacher_instructions: "Detailed steps"
      student_instructions: "What students see"
      auto_gradable: false
      ai_feedback: false
      heritage_differentiation: "Notes for heritage speakers"

    activities: []  # Same structure as warm_up

    stations:  # Station rotation activities
      - name: "Station 1"
        duration_min: 7
        # ... same fields as activities

    closure:  # Same structure as warm_up
```

## Environment Configuration

The project references API keys for future integrations:
- Anthropic API (for Claude AI student feedback)
- Schoology API (for assignment deployment)

No `.env.example` file exists yet. If adding integrations, create one with necessary API key templates.

## Testing

No test suite currently exists. When adding tests, use pytest (listed in dev dependencies).

## Output

Generated lesson plans are written to `output/` directory with naming convention:
- `{lesson_number}.{ext}` for teacher templates (e.g., `2_2_1.md`)
- `{lesson_number}_student.{ext}` for student templates (e.g., `2_2_1_student.md`)

The output directory is in `.gitignore` to avoid committing generated files.
