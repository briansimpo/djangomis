# ==============================================================================
# Development Dependencies
# ==============================================================================

-r production.txt


# Testing
# ------------------------------------------------------------------------------
pytest>=9.0.3
pytest-django>=4.14.0
pytest-sugar>=1.1.1
coverage>=7.16.1
django-coverage-plugin>=3.2.2
factory-boy>=3.3.3


# Type Checking
# ------------------------------------------------------------------------------
mypy>=2.3.1
django-stubs>=6.0.8
django-stubs-ext>=6.0.8


# Code Quality and Formatting
# ------------------------------------------------------------------------------
ruff>=0.16.9
black
isort
djlint>=1.46.2
pre-commit>=4.6.2


# Documentation
# ------------------------------------------------------------------------------
Sphinx>=9.1.0
sphinx-autobuild>=2025.8.25


# Development Utilities
# ------------------------------------------------------------------------------
django-extensions>=4.1
django-browser-reload>=1.21.0
watchfiles>=1.3.0
Werkzeug>=3.1.8
