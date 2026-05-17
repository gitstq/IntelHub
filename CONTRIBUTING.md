# Contributing to IntelHub

Thank you for your interest in contributing to IntelHub! This document provides guidelines for contributing to this project.

## Getting Started

### Prerequisites
- Python 3.8 or higher
- Git
- A terminal/emulator

### Setup
```bash
git clone https://github.com/gitstq/IntelHub.git
cd IntelHub
pip install -e .
```

### Running Tests
```bash
python -m pytest tests/
```

## How to Contribute

### Reporting Bugs
1. Check if the bug has already been reported in [Issues](https://github.com/gitstq/IntelHub/issues)
2. If not, create a new issue with:
   - Clear description of the bug
   - Steps to reproduce
   - Expected vs actual behavior
   - Your environment (OS, Python version)

### Suggesting Features
1. Open an issue with the `[Feature Request]` label
2. Describe the feature and its use case
3. Explain why it would be useful

### Submitting Changes
1. Fork the repository
2. Create a feature branch: `git checkout -b feature/your-feature`
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass: `python -m pytest tests/`
6. Commit with conventional format: `git commit -m "feat: add new collector"`
7. Push to your fork: `git push origin feature/your-feature`
8. Create a Pull Request

### Commit Message Convention
We follow the Angular commit convention:
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation changes
- `refactor:` Code refactoring
- `test:` Test additions/changes
- `chore:` Maintenance tasks

### Code Style
- Follow PEP 8
- Use type hints where appropriate
- Add docstrings to all public functions and classes
- Keep functions focused and small
- Zero external dependencies for core functionality

### Adding New Collectors
1. Create a new file in `src/intelhub/collectors/`
2. Inherit from `BaseCollector` (or follow the same interface)
3. Implement the `collect()` method
4. Register in `src/intelhub/core/registry.py`
5. Add tests in `tests/`
6. Update documentation

## License
By contributing, you agree that your contributions will be licensed under the MIT License.
