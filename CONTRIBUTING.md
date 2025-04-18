# Contributing Guidelines

Thank you for your interest in contributing to the Teacher Stress Monitor application. This document provides guidelines and instructions for contributing to this project.

## Development Setup

1. Clone this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure your environment:
   - Create a `.streamlit/secrets.toml` file with required API keys
   - Set up relevant wearable device connections

## Code Standards

### Python Guidelines

- Follow [PEP 8](https://www.python.org/dev/peps/pep-0008/) style guide
- Use descriptive variable and function names
- Keep functions focused on a single responsibility
- Add docstrings to all functions and classes
- Use type hints for function parameters and return values
- Write defensive code that handles potential errors

### Streamlit Guidelines

- Use Streamlit's built-in components when possible
- Follow Streamlit's recommended patterns for session state management
- Ensure all interactive elements have clear labels and instructions
- Test UI on both desktop and mobile viewports
- Optimize for performance in data-heavy visualizations

## Pull Request Process

1. Fork the repository and create a feature branch from `main`
2. Make your changes following the code standards
3. Update documentation to reflect any changes
4. Ensure all existing tests pass and add tests for new functionality
5. Submit a pull request with a clear description of the changes
6. Address any feedback from code reviews

## Commit Message Guidelines

Follow these guidelines for commit messages:

- Use the present tense ("Add feature" not "Added feature")
- Use the imperative mood ("Move cursor to..." not "Moves cursor to...")
- Limit the first line to 72 characters or fewer
- Reference issues and pull requests after the first line
- Consider using the following format:
  ```
  [Type]: Brief description

  Longer explanation if necessary

  Resolves #123
  ```

Where `Type` is one of:
- `Fix`: Bug fixes
- `Feature`: New features
- `Docs`: Documentation changes
- `Style`: Formatting, missing semicolons, etc; no code change
- `Refactor`: Refactoring production code
- `Test`: Adding tests, refactoring tests; no production code change
- `Chore`: Updating build tasks, package manager configs, etc; no production code change

## Testing Guidelines

- Write tests for all new functionality
- Ensure existing tests pass before submitting changes
- Follow test naming convention: `test_<function_name>_<scenario>`
- Cover both success and failure cases
- Mock external dependencies like API calls

## Documentation

- Update the README.md file with any necessary changes
- Maintain up-to-date docstrings in the code
- Update CHANGELOG.md for user-facing changes
- Add new issues to ISSUES.md as they are discovered
- Update ROADMAP.md when adding new planned features

## Code Review Process

All submissions require review. We use GitHub pull requests for this purpose:

1. Submit a pull request to the repository
2. Wait for a maintainer to review your submission
3. Address any comments or requested changes
4. Once approved, a maintainer will merge your changes

## Development Workflow

We follow a simplified GitFlow workflow:

- `main` branch contains production-ready code
- `develop` branch is for integration of features
- Feature branches are created from `develop` and merged back via pull requests
- Release branches are created from `develop` when preparing a new release
- Hotfixes branch directly from `main` for critical production fixes

## Communication

- Report bugs and request features through GitHub Issues
- Discuss architectural changes before implementing them
- Keep discussions focused and constructive
- Be respectful of differing viewpoints and experiences

## License

By contributing to this project, you agree that your contributions will be licensed under the project's license.