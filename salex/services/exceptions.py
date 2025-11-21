# salex_backend/services/exceptions.py
"""
Domain-level service exceptions.
"""


class DomainError(Exception):
    """Base class for all domain-level errors."""


class LimitExceededError(DomainError):
    """User exceeded daily publishing limit."""


class PackageNotFoundError(DomainError):
    """No active package found for user (or Basic fallback not allowed)."""


class PublishFailedError(DomainError):
    """Publishing failed on all platforms."""


class AiServiceError(DomainError):
    """AI integration failed or is not allowed by package."""


class ValidationError(DomainError):
    """Input validation error inside a service."""