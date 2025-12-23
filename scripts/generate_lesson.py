#!/usr/bin/env python3
"""CLI for generating Spanish curriculum lesson plans."""

import sys
from pathlib import Path

import click

# Add src to path for direct script execution
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from curriculum.generators.lesson_builder import LessonBuilder


@click.command()
@click.option(
    "--unit",
    "-u",
    required=True,
    help="Unit path relative to data/units (e.g., avancemos1/u2l2)",
)
@click.option(
    "--lesson",
    "-l",
    default=1,
    type=int,
    help="Lesson number within the unit (1-indexed, default: 1)",
)
@click.option(
    "--format",
    "-f",
    "output_format",
    type=click.Choice(["markdown", "html", "json"]),
    default="markdown",
    help="Output format (default: markdown)",
)
@click.option(
    "--open",
    "open_browser",
    is_flag=True,
    help="Open HTML file in browser (only works with --format html)",
)
@click.option(
    "--output",
    "-o",
    "output_dir",
    type=click.Path(path_type=Path),
    default=None,
    help="Output directory (default: output/)",
)
@click.option(
    "--stdout",
    is_flag=True,
    help="Print to stdout instead of saving to file",
)
@click.option(
    "--template",
    "-t",
    type=click.Choice(["teacher", "student", "interactive"]),
    default="teacher",
    help="Template format: 'teacher' (detailed), 'student' (simplified), or 'interactive' (with embedded questions)",
)
def main(unit: str, lesson: int, output_format: str, output_dir: Path | None, stdout: bool, template: str, open_browser: bool):
    """Generate a lesson plan from unit YAML definitions.

    Examples:

        python generate_lesson.py --unit avancemos1/u2l2 --lesson 1

        python generate_lesson.py -u avancemos1/u2l2 -l 1 -f json

        python generate_lesson.py -u avancemos1/u2l2 -l 1 --stdout
    """
    # Initialize builder
    data_dir = Path(__file__).parent.parent / "data" / "units"
    template_dir = Path(__file__).parent.parent / "src" / "curriculum" / "templates"
    builder = LessonBuilder(data_dir=data_dir, template_dir=template_dir)

    # Convert 1-indexed lesson to 0-indexed
    lesson_index = lesson - 1

    try:
        # Generate the lesson
        lesson_obj, output = builder.generate_lesson(
            unit_path=unit,
            lesson_index=lesson_index,
            output_format=output_format,
            template=template,
        )

        if stdout:
            click.echo(output)
        else:
            # Determine output path
            if output_dir is None:
                output_dir = Path(__file__).parent.parent / "output"
            output_dir.mkdir(parents=True, exist_ok=True)

            # Create filename
            if output_format == "html":
                ext = "html"
            elif output_format == "json":
                ext = "json"
            else:
                ext = "md"
            
            template_suffix = ""
            if template == "student":
                template_suffix = "_student"
            elif template == "interactive":
                template_suffix = "_interactive"
            filename = f"{lesson_obj.lesson_number.replace('.', '_')}{template_suffix}.{ext}"
            output_path = output_dir / filename

            # Write output
            output_path.write_text(output)
            click.echo(f"Generated: {output_path}")
            click.echo(f"  Unit: {lesson_obj.unit}")
            click.echo(f"  Lesson: {lesson_obj.lesson_number} - {lesson_obj.title}")
            click.echo(f"  Duration: {lesson_obj.total_duration_min} minutes")
            click.echo(f"  Activities: {len(lesson_obj.activities) + 2}")  # +2 for warm-up and closure
            
            # Open in browser if requested
            if open_browser and output_format == "html":
                import webbrowser
                import urllib.parse
                file_url = f"file://{output_path.absolute()}"
                webbrowser.open(file_url)
                click.echo(f"  Opened in browser: {file_url}")
            elif open_browser and output_format != "html":
                click.echo("  Warning: --open only works with --format html", err=True)

    except FileNotFoundError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)
    except IndexError as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

