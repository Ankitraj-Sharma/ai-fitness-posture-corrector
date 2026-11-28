# Contributing to FitTrack AI

Thank you for your interest in contributing to **FitTrack AI — Biomechanical Workout Analyzer & Real-Time Form Corrector**!

## Development Setup

1. Fork and clone the repository:
   ```bash
   git clone https://github.com/Ankitraj-Sharma/ai-fitness-posture-corrector.git
   cd ai-fitness-posture-corrector
   ```

2. Create a virtual environment and install dependencies:
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. Run the Streamlit application:
   ```bash
   streamlit run app.py
   ```

## Adding New Exercises

To add a new exercise tracker:
1. Create a new tracker file inside `exercises/` inheriting from the base tracker.
2. Implement `process_landmarks()` and angle evaluation criteria.
3. Export the class in `exercises/__init__.py`.
4. Add unit test coverage in `tests/`.

## Pull Request Guidelines

- Ensure all existing unit tests pass:
  ```bash
  pytest
  ```
- Keep video frame processing non-blocking (<15ms per frame) to prevent WebRTC dropouts.
- Include descriptive commit messages following the Conventional Commits specification.
