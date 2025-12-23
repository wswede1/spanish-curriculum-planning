# Contributing to Spanish Curriculum-as-Code System

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Development Setup

1. Fork and clone the repository
2. Create a virtual environment:
   ```bash
   python3 -m venv venv
   source venv/bin/activate
   ```
3. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and configure your API keys

## Code Style

- Follow PEP 8 Python style guidelines
- Use type hints where appropriate
- Keep functions focused and well-documented
- Write docstrings for all public functions and classes

## Adding New Units/Lessons

1. Create YAML file in `data/units/avancemos1/` or appropriate directory
2. Follow the structure of existing lessons (see `u2l1.yaml` as example)
3. Include:
   - Complete activity definitions
   - Heritage speaker differentiation
   - Make it Stick principles
   - Proper scaffolding and questioning sequences

## Testing

Before submitting:
- Generate lesson plans and verify output
- Check HTML rendering in browser
- Ensure all activities are properly structured
- Verify heritage speaker differentiation is included

## Commit Messages

Use clear, descriptive commit messages:
- `Add Unit 3 Lesson 1: Daily routines`
- `Fix station activity instructions in u2l1`
- `Update HTML template styling for better mobile support`

## Pull Request Process

1. Create a feature branch from `main`
2. Make your changes
3. Test thoroughly
4. Update documentation if needed
5. Submit pull request with clear description

## Questions?

Open an issue for questions, bug reports, or feature requests.

