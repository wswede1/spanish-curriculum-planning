"""CLI entry point for installed package."""

import sys
from pathlib import Path

import click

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
    type=click.Choice(["markdown", "json"]),
    default="markdown",
    help="Output format (default: markdown)",
)
@click.option(
    "--output",
    "-o",
    "output_dir",
    type=click.Path(path_type=Path),
    default=None,
    help="Output directory (default: ./output/)",
)
@click.option(
    "--stdout",
    is_flag=True,
    help="Print to stdout instead of saving to file",
)
def main(unit: str, lesson: int, output_format: str, output_dir: Path | None, stdout: bool):
    """Generate a lesson plan from unit YAML definitions."""
    builder = LessonBuilder()
    lesson_index = lesson - 1

    try:
        lesson_obj, output = builder.generate_lesson(
            unit_path=unit,
            lesson_index=lesson_index,
            output_format=output_format,
        )

        if stdout:
            click.echo(output)
        else:
            if output_dir is None:
                output_dir = Path.cwd() / "output"
            output_dir.mkdir(parents=True, exist_ok=True)

            ext = "md" if output_format == "markdown" else "json"
            filename = f"{lesson_obj.lesson_number.replace('.', '_')}.{ext}"
            output_path = output_dir / filename

            output_path.write_text(output)
            click.echo(f"Generated: {output_path}")

    except (FileNotFoundError, IndexError) as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


if __name__ == "__main__":
    main()

