"""Lesson builder that generates complete lesson plans from YAML configurations."""

from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader

from curriculum.models.lesson import Activity, Lesson, LearningObjective
from curriculum.models.unit import ActivityConfig, LessonConfig, StationConfig, UnitConfig
from curriculum.models.questions import QuestionSet, MultipleChoiceQuestion, ShortAnswerQuestion, MultipleChoiceOption


class LessonBuilder:
    """Builds complete Lesson objects from YAML unit configurations."""

    def __init__(self, data_dir: Path | None = None, template_dir: Path | None = None):
        """Initialize the lesson builder.

        Args:
            data_dir: Directory containing unit YAML files. Defaults to data/units.
            template_dir: Directory containing Jinja2 templates. Defaults to src/curriculum/templates.
        """
        self.data_dir = data_dir or Path(__file__).parent.parent.parent.parent / "data" / "units"
        self.template_dir = template_dir or Path(__file__).parent.parent / "templates"

        # Set up Jinja2 environment
        self.jinja_env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            trim_blocks=True,
            lstrip_blocks=True,
        )

    def load_unit_config(self, unit_path: str) -> UnitConfig:
        """Load a unit configuration from YAML.

        Args:
            unit_path: Path relative to data_dir (e.g., 'avancemos1/u2l2')

        Returns:
            Parsed UnitConfig object
        """
        yaml_path = self.data_dir / f"{unit_path}.yaml"
        if not yaml_path.exists():
            raise FileNotFoundError(f"Unit file not found: {yaml_path}")

        with open(yaml_path) as f:
            raw_data = yaml.safe_load(f)

        # Parse the YAML structure into UnitConfig
        unit_data = raw_data["unit"]
        lessons_data = raw_data.get("lessons", [])

        return UnitConfig(
            title=unit_data["title"],
            level=unit_data["level"],
            unit_number=unit_data.get("unit_number", ""),
            duration_weeks=unit_data.get("duration_weeks", 3),
            thematic_question=unit_data["thematic_question"],
            lessons=[self._parse_lesson_config(lesson) for lesson in lessons_data],
        )

    def _parse_lesson_config(self, data: dict) -> LessonConfig:
        """Parse a lesson configuration from raw YAML data."""
        from curriculum.models.unit import ObjectiveConfig

        objectives = [
            ObjectiveConfig(
                can_do=obj["can_do"],
                proficiency_level=obj.get("proficiency_level", "Novice Mid"),
                mode=obj.get("mode", "Interpersonal"),
            )
            for obj in data.get("objectives", [])
        ]

        warm_up = None
        if data.get("warm_up"):
            warm_up = self._parse_activity_config(data["warm_up"])

        activities = [
            self._parse_activity_config(act) for act in data.get("activities", [])
        ]

        stations = [
            self._parse_station_config(station) for station in data.get("stations", [])
        ]

        output_activity = None
        if data.get("output_activity"):
            output_activity = self._parse_activity_config(data["output_activity"])

        closure = None
        if data.get("closure"):
            closure = self._parse_activity_config(data["closure"])

        homework = None
        if data.get("homework"):
            homework = self._parse_activity_config(data["homework"])

        return LessonConfig(
            number=data["number"],
            title=data.get("title", ""),
            essential_question=data["essential_question"],
            target_grammar=data.get("target_grammar", []),
            vocabulary=data.get("vocabulary", []),
            cultural_connection=data.get("cultural_connection", ""),
            objectives=objectives,
            warm_up=warm_up,
            activities=activities,
            stations=stations,
            output_activity=output_activity,
            closure=closure,
            homework=homework,
        )

    def _parse_activity_config(self, data: dict) -> ActivityConfig:
        """Parse an activity configuration from raw YAML data."""
        questions = None
        if data.get("questions"):
            questions = self._parse_question_set(data["questions"], data["name"])

        return ActivityConfig(
            name=data["name"],
            type=data["type"],
            duration_min=data["duration_min"],
            description=data["description"],
            materials=data.get("materials", []),
            teacher_instructions=data.get("teacher_instructions", ""),
            student_instructions=data.get("student_instructions", ""),
            auto_gradable=data.get("auto_gradable", False),
            ai_feedback=data.get("ai_feedback", False),
            heritage_differentiation=data.get("heritage_differentiation", ""),
            questions=questions,
        )

    def _parse_station_config(self, data: dict) -> StationConfig:
        """Parse a station configuration from raw YAML data."""
        questions = None
        if data.get("questions"):
            questions = self._parse_question_set(data["questions"], data["name"])

        return StationConfig(
            name=data["name"],
            duration_min=data.get("duration_min", 7),
            description=data["description"],
            materials=data.get("materials", []),
            teacher_instructions=data.get("teacher_instructions", ""),
            student_instructions=data.get("student_instructions", ""),
            auto_gradable=data.get("auto_gradable", False),
            ai_feedback=data.get("ai_feedback", False),
            heritage_differentiation=data.get("heritage_differentiation", ""),
            questions=questions,
        )

    def _parse_question_set(self, data: dict, activity_name: str) -> QuestionSet:
        """Parse a question set from raw YAML data.

        Args:
            data: Questions dict with 'multiple_choice' and/or 'short_answer' keys
            activity_name: Name of the parent activity

        Returns:
            QuestionSet object
        """
        mc_questions = []
        for mc_data in data.get("multiple_choice", []):
            options = [
                MultipleChoiceOption(
                    label=opt["label"],
                    text=opt["text"]
                )
                for opt in mc_data.get("options", [])
            ]

            mc_questions.append(
                MultipleChoiceQuestion(
                    question_id=mc_data["question_id"],
                    question_text=mc_data["question_text"],
                    options=options,
                    correct_answer=mc_data["correct_answer"],
                    explanation=mc_data.get("explanation", ""),
                    points=mc_data.get("points", 1),
                )
            )

        sa_questions = []
        for sa_data in data.get("short_answer", []):
            sa_questions.append(
                ShortAnswerQuestion(
                    question_id=sa_data["question_id"],
                    question_text=sa_data["question_text"],
                    rubric=sa_data["rubric"],
                    sample_response=sa_data.get("sample_response", ""),
                    min_words=sa_data.get("min_words", 10),
                    max_words=sa_data.get("max_words", 100),
                    target_structures=sa_data.get("target_structures", []),
                    heritage_speaker_rubric=sa_data.get("heritage_speaker_rubric", ""),
                )
            )

        return QuestionSet(
            activity_name=activity_name,
            multiple_choice=mc_questions,
            short_answer=sa_questions,
        )

    def build_lesson(self, config: LessonConfig, unit_title: str) -> Lesson:
        """Build a complete Lesson object from a LessonConfig.

        Args:
            config: The lesson configuration
            unit_title: Title of the parent unit

        Returns:
            Complete Lesson object ready for rendering
        """
        # Convert objectives
        objectives = [
            LearningObjective(
                can_do=obj.can_do,
                proficiency_level=obj.proficiency_level,
                mode=obj.mode,  # type: ignore
            )
            for obj in config.objectives
        ]

        # Build warm-up
        warm_up = self._build_activity_from_config(config.warm_up, "warm-up")

        # Build main activities
        activities = []

        # Add input/other activities
        for act_config in config.activities:
            activities.append(self._build_activity_from_config(act_config, act_config.type))

        # Add stations as activities with station numbers
        for i, station in enumerate(config.stations, 1):
            activities.append(self._build_station_activity(station, i))

        # Add output activity if present
        if config.output_activity:
            activities.append(
                self._build_activity_from_config(config.output_activity, "output")
            )

        # Build closure
        closure = self._build_activity_from_config(config.closure, "closure")

        # Build homework if present
        homework = None
        if config.homework:
            homework = self._build_activity_from_config(config.homework, "guided-practice")

        return Lesson(
            unit=unit_title,
            lesson_number=config.number,
            title=config.title or f"Lesson {config.number}",
            essential_question=config.essential_question,
            cultural_connection=config.cultural_connection,
            objectives=objectives,
            target_grammar=config.target_grammar,
            vocabulary_focus=config.vocabulary,
            warm_up=warm_up,
            activities=activities,
            closure=closure,
            homework=homework,
        )

    def _build_activity_from_config(
        self, config: ActivityConfig | None, activity_type: str
    ) -> Activity:
        """Build an Activity from an ActivityConfig."""
        if config is None:
            # Return a minimal placeholder activity
            return Activity(
                title="(No activity defined)",
                duration_min=5,
                activity_type=activity_type,  # type: ignore
                description="",
                materials=[],
                instructions_teacher="",
                instructions_students="",
                differentiation_heritage="",
                auto_gradable=False,
                ai_feedback_enabled=False,
            )

        return Activity(
            title=config.name,
            duration_min=config.duration_min,
            activity_type=activity_type,  # type: ignore
            description=config.description,
            materials=config.materials,
            instructions_teacher=config.teacher_instructions,
            instructions_students=config.student_instructions,
            differentiation_heritage=config.heritage_differentiation,
            auto_gradable=config.auto_gradable,
            ai_feedback_enabled=config.ai_feedback,
            questions=config.questions,
        )

    def _build_station_activity(self, station: StationConfig, station_number: int) -> Activity:
        """Build an Activity from a StationConfig."""
        # Use student_instructions if provided, otherwise fall back to description
        student_instructions = station.student_instructions if station.student_instructions else station.description
        teacher_instructions = station.teacher_instructions if station.teacher_instructions else f"Station {station_number}: {station.description}"
        
        return Activity(
            title=station.name,
            duration_min=station.duration_min,
            activity_type="guided-practice",
            description=station.description,
            materials=station.materials,
            instructions_teacher=teacher_instructions,
            instructions_students=student_instructions,
            differentiation_heritage=station.heritage_differentiation,
            auto_gradable=station.auto_gradable,
            ai_feedback_enabled=station.ai_feedback,
            station_number=station_number,
            questions=station.questions,
        )

    def render_markdown(self, lesson: Lesson, template_name: str = "lesson_plan.md.j2") -> str:
        """Render a lesson to Markdown using the Jinja2 template.

        Args:
            lesson: The Lesson object to render
            template_name: Name of the template file to use (default: lesson_plan.md.j2)

        Returns:
            Rendered Markdown string
        """
        template = self.jinja_env.get_template(template_name)
        return template.render(lesson=lesson)

    def render_html(self, lesson: Lesson, template_name: str = "lesson_plan_student.html.j2") -> str:
        """Render a lesson to HTML using the Jinja2 template.

        Args:
            lesson: The Lesson object to render
            template_name: Name of the HTML template file to use

        Returns:
            Rendered HTML string
        """
        template = self.jinja_env.get_template(template_name)
        return template.render(lesson=lesson)

    def render_json(self, lesson: Lesson) -> str:
        """Render a lesson to JSON.

        Args:
            lesson: The Lesson object to render

        Returns:
            JSON string representation
        """
        return lesson.model_dump_json(indent=2)

    def generate_lesson(
        self, unit_path: str, lesson_index: int = 0, output_format: str = "markdown", template: str = "teacher"
    ) -> tuple[Lesson, str]:
        """Generate a complete lesson from a unit YAML file.

        Args:
            unit_path: Path to unit YAML (e.g., 'avancemos1/u2l2')
            lesson_index: Which lesson in the unit (0-indexed)
            output_format: 'markdown', 'html', or 'json'
            template: 'teacher' (detailed) or 'student' (simplified) format

        Returns:
            Tuple of (Lesson object, rendered output string)
        """
        # Load unit configuration
        unit_config = self.load_unit_config(unit_path)

        # Get the specified lesson
        if lesson_index >= len(unit_config.lessons):
            raise IndexError(
                f"Lesson index {lesson_index} out of range. "
                f"Unit has {len(unit_config.lessons)} lessons."
            )

        lesson_config = unit_config.lessons[lesson_index]

        # Build the lesson
        lesson = self.build_lesson(lesson_config, unit_config.title)

        # Render output
        if output_format == "json":
            output = self.render_json(lesson)
        elif output_format == "html":
            # Choose HTML template based on format
            if template == "interactive":
                html_template = "lesson_plan_interactive.html.j2"
            elif template == "student":
                html_template = "lesson_plan_student.html.j2"
            else:
                html_template = "lesson_plan_student.html.j2"  # Default
            output = self.render_html(lesson, template_name=html_template)
        else:
            # Choose markdown template based on format
            template_name = "lesson_plan_student.md.j2" if template == "student" else "lesson_plan.md.j2"
            output = self.render_markdown(lesson, template_name=template_name)

        return lesson, output

