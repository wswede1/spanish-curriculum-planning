# Spanish Curriculum-as-Code System

A programmatic curriculum development system for middle school Spanish instruction (Spanish 1 & 2, Avancemos textbook). Generate complete, interactive lesson plans with auto-grading and AI feedback.

## Features

- 📚 **Generate complete daily lesson plans** from YAML definitions
- 🎯 **Identity-centered pedagogy** with grammar emerging from communication
- 🌟 **Built-in heritage speaker differentiation** for every activity
- 🔄 **Station rotation activity support** with Kagan structures
- ✅ **Auto-graded activities** (multiple choice via Google Forms)
- 🤖 **AI feedback** (short answer via Claude API)
- 📊 **Schoology integration** for assignment deployment and gradebook sync
- 🎨 **Beautiful HTML/CSS** lesson plans (student and teacher formats)
- 📝 **90-minute lesson structure** with Make it Stick learning principles
- 🔧 **Modular design** - easily extend to new units and lessons

## Quick Start

```bash
# Clone the repository
git clone <repository-url>
cd curriculum_planning

# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Copy environment template
cp .env.example .env
# Edit .env with your API keys (Schoology, Anthropic, Google)

# Generate a lesson plan
python scripts/generate_lesson.py --unit avancemos1/u2l1 --lesson 1

# Generate HTML and open in browser
python scripts/generate_lesson.py --unit avancemos1/u2l1 --lesson 1 --format html --template student --open
```

## Project Structure

```
spanish-curriculum/
├── src/curriculum/          # Main package
│   ├── models/              # Pydantic data models
│   ├── generators/          # Lesson builders
│   ├── integrations/        # API clients
│   └── templates/           # Jinja2 templates
├── data/units/              # Unit YAML definitions
├── output/                  # Generated lesson plans
└── scripts/                 # CLI scripts
```

## Generating Lessons

```bash
# Generate markdown lesson plan (teacher format - detailed)
python scripts/generate_lesson.py --unit avancemos1/u2l1 --lesson 1

# Generate student-facing format (simplified, classroom-ready)
python scripts/generate_lesson.py --unit avancemos1/u2l1 --lesson 1 --template student

# Generate HTML and open in browser
python scripts/generate_lesson.py --unit avancemos1/u2l1 --lesson 1 --format html --template student --open

# Generate JSON output
python scripts/generate_lesson.py --unit avancemos1/u2l1 --lesson 1 --format json

# Print to stdout instead of saving
python scripts/generate_lesson.py --unit avancemos1/u2l1 --lesson 1 --stdout
```

## Pedagogical Approach

This system is built around identity-centered pedagogy and evidence-based learning science:

1. **Essential questions focus on student identity** - "Como es MI experiencia?" not "How do you conjugate estar?"
2. **Grammar emerges from communication** - Target structures are practiced through meaningful activities
3. **Heritage speaker responsive** - Every activity includes differentiation notes
4. **Mixed assessment** - Auto-graded for completion, AI feedback for expression
5. **Make it Stick principles** - Retrieval practice, interleaving, elaboration, generation, reflection
6. **90-minute block structure** - Optimized for extended class periods
7. **Activity variety** - Kahoot, Quizlet Live, Kagan structures, station rotations

## Unit Data Format

Units are defined in YAML:

```yaml
unit:
  title: "Unidad 2: En la escuela"
  level: 1
  thematic_question: "Como es la experiencia escolar en diferentes culturas?"

lessons:
  - number: "2.2.1"
    essential_question: "Como es MI experiencia en la escuela?"
    target_grammar:
      - "estar - location/feelings"
      - "ir + a + place"
    vocabulary:
      - school locations
      - feelings
```

## Project Structure

```
curriculum_planning/
├── src/curriculum/          # Main package
│   ├── models/              # Pydantic data models
│   │   ├── lesson.py        # Lesson, Activity, LearningObjective
│   │   └── unit.py          # UnitConfig, LessonConfig, StationConfig
│   ├── generators/          # Lesson builders
│   │   └── lesson_builder.py
│   ├── integrations/        # API clients (Schoology, Google Forms, AI)
│   └── templates/           # Jinja2 templates
│       ├── lesson_plan.md.j2
│       ├── lesson_plan_student.md.j2
│       └── lesson_plan_student.html.j2
├── data/units/              # Unit YAML definitions
│   └── avancemos1/
│       ├── u2l1.yaml       # Unit 2 Lesson 1
│       └── u2l2.yaml        # Unit 2 Lesson 2
├── output/                  # Generated lesson plans
├── scripts/                 # CLI scripts
│   └── generate_lesson.py
├── examples/                # Example PDFs and materials
├── .env.example            # Environment variables template
├── requirements.txt        # Python dependencies
└── pyproject.toml          # Project configuration
```

## Development

### Adding a New Unit/Lesson

1. Create YAML file in `data/units/avancemos1/` (e.g., `u2l3.yaml`)
2. Follow the structure of existing lessons
3. Generate: `python scripts/generate_lesson.py --unit avancemos1/u2l3 --lesson 1`

### Extending the System

- **New activity types**: Add to `ActivityConfig` in `models/unit.py`
- **New templates**: Add Jinja2 templates in `templates/`
- **New integrations**: Add clients in `integrations/`

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

MIT License - see [LICENSE](LICENSE) file for details

