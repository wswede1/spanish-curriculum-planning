#!/usr/bin/env python3
"""Generate HTML for the comprehensive lesson."""

import sys
sys.path.insert(0, '/Users/wadeswede/Desktop/python/curriculum_planning/src')

from pathlib import Path
from curriculum.generators.lesson_builder import LessonBuilder

# Initialize builder
builder = LessonBuilder()

# Load the interactive example YAML (which already has great structure)
yaml_path = Path('/Users/wadeswede/Desktop/python/curriculum_planning/data/units/avancemos1/u2l2_interactive_example.yaml')
print(f"📚 Loading lesson from: {yaml_path}")

# Load unit config - use relative path WITHOUT .yaml extension (builder adds it)
unit_config = builder.load_unit_config('avancemos1/u2l2_interactive_example')

# Get the first lesson (should be the only one)
lesson_config = unit_config.lessons[0]

# Build the lesson
print(f"🔨 Building lesson: {lesson_config.title}")
lesson = builder.build_lesson(lesson_config, unit_config.title)

# Generate HTML with interactive template
print("🎨 Generating interactive HTML...")
html = builder.render_html(lesson, template_name="lesson_plan_interactive.html.j2")

# Save to output
output_path = Path('output/u2l2_interactive.html')
output_path.parent.mkdir(exist_ok=True)
output_path.write_text(html, encoding='utf-8')

print(f"\n✅ SUCCESS! HTML generated:")
print(f"   {output_path.absolute()}")
print(f"\n🌐 Open in browser:")
print(f"   file://{output_path.absolute()}")
