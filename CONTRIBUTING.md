# Contributing to E-Commerce AI Platform

First off, thank you for considering contributing to E-Commerce AI Platform! 🎉

## How Can I Contribute?

### Reporting Bugs

Before creating bug reports, please check the existing issues to avoid duplicates. When you create a bug report, include as many details as possible:

- **Use a clear and descriptive title**
- **Describe the exact steps to reproduce the problem**
- **Provide specific examples**
- **Describe the behavior you observed and what you expected**
- **Include screenshots if relevant**
- **Include your environment details** (OS, Python version, etc.)

### Suggesting Enhancements

Enhancement suggestions are tracked as GitHub issues. When creating an enhancement suggestion, include:

- **Use a clear and descriptive title**
- **Provide a detailed description of the suggested enhancement**
- **Explain why this enhancement would be useful**
- **List any similar features in other projects**

### Pull Requests

1. Fork the repository
2. Create a new branch (`git checkout -b feature/AmazingFeature`)
3. Make your changes
4. Run tests (`python manage.py test`)
5. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
6. Push to the branch (`git push origin feature/AmazingFeature`)
7. Open a Pull Request

#### Pull Request Guidelines

- **Follow the existing code style**
- **Write clear commit messages**
- **Include tests for new features**
- **Update documentation as needed**
- **Ensure all tests pass**
- **Keep pull requests focused on a single feature/fix**

## Development Setup

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/EcommerceAi.git
cd EcommerceAi

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Run tests
python manage.py test
```

## Code Style

- Follow PEP 8 for Python code
- Use meaningful variable and function names
- Add docstrings to functions and classes
- Keep functions focused and small
- Write self-documenting code

## Testing

- Write unit tests for new features
- Ensure all tests pass before submitting PR
- Aim for high test coverage
- Test edge cases

```bash
# Run all tests
python manage.py test

# Run specific test
python manage.py test store.tests.ModelTests.test_product_creation
```

## Documentation

- Update README.md if needed
- Add docstrings to new functions/classes
- Update SETUP_GUIDE.md for setup changes
- Include inline comments for complex logic

## Questions?

Feel free to open an issue with your question or reach out to the maintainers.

## Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Help others learn and grow

Thank you for contributing! 🚀
