# Contributing to PII Detection Service

Thank you for your interest in contributing to the PII Detection Service! This document provides guidelines for contributing to this project.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [How to Contribute](#how-to-contribute)
- [Development Setup](#development-setup)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)

## Code of Conduct

This project adheres to a code of conduct. By participating, you are expected to uphold this code. Please be respectful and constructive in all interactions.

## Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/YOUR-USERNAME/pii_detection.git`
3. Create a new branch: `git checkout -b feature/your-feature-name`
4. Make your changes
5. Test your changes
6. Submit a pull request

## How to Contribute

### Reporting Bugs

- Use the GitHub Issues tab
- Include a clear title and description
- Provide steps to reproduce the issue
- Include system information (OS, Docker version)
- Add relevant logs or screenshots

### Suggesting Enhancements

- Use GitHub Issues with the "enhancement" label
- Clearly describe the feature and its use case
- Explain why this enhancement would be useful

### Code Contributions

We welcome contributions for:
- Bug fixes
- New PII entity recognizers
- Performance improvements
- Documentation improvements
- Test coverage
- New features

## Development Setup

### Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development)
- Git

### Local Development

```bash
# Clone the repository
git clone https://github.com/YOUR-USERNAME/pii_detection.git
cd pii_detection

# Build the Docker image
docker-compose build

# Run tests
docker-compose run --rm detector

# For Python development (optional)
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -m spacy download en_core_web_lg
```

## Pull Request Process

1. **Update Documentation**: Ensure README.md and other docs reflect your changes
2. **Test Your Changes**: Verify everything works with Docker
3. **Follow Coding Standards**: See below
4. **Update CHANGELOG**: If applicable
5. **One Feature Per PR**: Keep PRs focused and manageable
6. **Clear Commit Messages**: Use descriptive commit messages

### Commit Message Format

```
type: Brief description (50 chars or less)

More detailed explanation if needed (wrap at 72 chars)

- Bullet points are okay
- Use present tense: "Add feature" not "Added feature"
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes (formatting, etc.)
- `refactor`: Code refactoring
- `test`: Adding or updating tests
- `chore`: Maintenance tasks

## Coding Standards

### Python Code Style

- Follow [PEP 8](https://peps.python.org/pep-0008/) style guide
- Use meaningful variable and function names
- Add docstrings to all functions and classes
- Keep functions focused and small
- Maximum line length: 100 characters

### Code Example

```python
def detect_pii(text: str, min_confidence: float = 0.5) -> List[Dict[str, Any]]:
    """
    Detect PII in a text string.
    
    Args:
        text: Input text to analyze
        min_confidence: Minimum confidence threshold (0.0 to 1.0)
        
    Returns:
        List of detected PII entities with metadata
        
    Raises:
        ValueError: If text is empty or min_confidence is invalid
    """
    # Implementation here
    pass
```

### Docker Best Practices

- Keep Dockerfile layers minimal
- Use multi-stage builds when possible
- Don't store secrets in images
- Use .dockerignore appropriately
- Pin dependency versions

### Documentation

- Update README.md for user-facing changes
- Add inline comments for complex logic
- Update CONFIG_GUIDE.md for configuration changes
- Keep documentation clear and concise

## Testing

### Manual Testing

```bash
# Build and test
docker-compose build
docker-compose run --rm detector

# Test with custom config
docker-compose run --rm -e MIN_CONFIDENCE=0.8 detector
```

### Automated Testing (Future)

We welcome contributions to add:
- Unit tests with pytest
- Integration tests
- Performance benchmarks
- CI/CD improvements

## Project Structure

```
pii_detection/
├── src/
│   └── detector.py        # Main detection logic
├── .github/
│   └── workflows/         # GitHub Actions
├── Dockerfile             # Docker configuration
├── docker-compose.yml     # Docker Compose config
├── requirements.txt       # Python dependencies
├── pii_config.csv        # PII entity configuration
└── README.md             # Main documentation
```

## Questions?

- Open an issue for general questions
- Tag issues appropriately
- Be patient and respectful

## Recognition

Contributors will be acknowledged in:
- README.md (Contributors section)
- Release notes
- Project documentation

Thank you for contributing! 🎉
