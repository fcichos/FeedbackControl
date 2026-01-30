# Contributing to FeedbackControl

Thank you for your interest in contributing to FeedbackControl! We welcome contributions from everyone.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How to Contribute](#how-to-contribute)
- [Development Setup](#development-setup)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)
- [Testing](#testing)
- [Documentation](#documentation)

## 🤝 Code of Conduct

By participating in this project, you agree to abide by our [Code of Conduct](CODE_OF_CONDUCT.md).

## 🛠 How to Contribute

### Reporting Issues

Before reporting an issue, please:

1. Check if the issue already exists
2. Provide clear steps to reproduce
3. Include relevant logs and screenshots
4. Specify your platform and Python version

### Suggesting Features

Feature requests should include:
1. Clear description of the feature
2. Use cases and benefits
3. Potential implementation approaches

### Submitting Pull Requests

1. Fork the repository
2. Create a feature branch
3. Implement your changes
4. Write tests
5. Update documentation
6. Submit the pull request

## 💻 Development Setup

### Prerequisites

- Python 3.7+
- Git
- pip

### Installation

```bash
# Clone the repository
git clone https://github.com/fcichos/FeedbackControl.git
cd FeedbackControl

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
venv\Scripts\activate     # Windows

# Install dependencies
pip install -r requirements.txt
pip install -e .  # Install in development mode
```

### Running the Application

```bash
python src/main.py
```

### Running Tests

```bash
python test_installation.py
```

## 📤 Pull Request Process

1. **Fork the repository** and create your branch from `main`
2. **Implement your changes** following our coding standards
3. **Write tests** for new functionality
4. **Update documentation** as needed
5. **Run existing tests** to ensure nothing breaks
6. **Submit the pull request** with a clear description

### Pull Request Guidelines

- Use clear, descriptive commit messages
- Keep pull requests focused on a single feature/bug
- Include screenshots for UI changes
- Reference related issues in the PR description
- Be responsive to feedback

## 📏 Coding Standards

### Python

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guide
- Use type hints (Python 3.7+)
- Write docstrings for all public functions and classes
- Keep lines under 120 characters

### Example

```python
"""
Module docstring explaining the purpose of the module.
"""

import typing


class ExampleClass:
    """
    Class docstring explaining the purpose of the class.
    
    Attributes:
        attribute (type): Description of the attribute
    """
    
    def __init__(self, parameter: str) -> None:
        """
        Initialize the ExampleClass.
        
        Args:
            parameter (str): Description of the parameter
        """
        self.attribute = parameter
    
    def example_method(self, input_data: typing.List[int]) -> typing.Dict[str, int]:
        """
        Example method with type hints.
        
        Args:
            input_data (List[int]): Description of input
            
        Returns:
            Dict[str, int]: Description of return value
            
        Raises:
            ValueError: If input is invalid
        """
        if not input_data:
            raise ValueError("Input data cannot be empty")
        
        return {"result": sum(input_data)}
```

### Qt/PyQt

- Use Qt signals for inter-component communication
- Follow Qt naming conventions
- Use layout managers instead of fixed positioning
- Keep UI responsive during long operations

## 🧪 Testing

### Test Requirements

- All new features must include tests
- Tests should cover both happy paths and edge cases
- Maintain existing test coverage

### Running Tests

```bash
# Run all tests
python -m unittest discover tests/

# Run specific test
python -m unittest tests.test_module

# Run with coverage
python -m pytest --cov=src tests/
```

## 📚 Documentation

### Documentation Requirements

- Update README.md for new features
- Add docstrings to new code
- Update SYSTEM_SUMMARY.md for architectural changes
- Include examples in documentation

### Documentation Style

- Use clear, concise language
- Include code examples
- Explain "why" not just "how"
- Keep documentation up-to-date

## 🤝 Community

### Getting Help

- Check existing issues and discussions
- Ask questions in GitHub Discussions
- Join our community chat (if available)

### Recognition

Contributors will be:
- Added to the CONTRIBUTORS file
- Recognized in release notes
- Given credit in documentation

## 🎉 Thank You!

Your contributions help make FeedbackControl better for everyone! 🚀