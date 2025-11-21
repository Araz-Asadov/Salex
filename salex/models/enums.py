# salex_backend/models/enums.py
"""
Application-wide enums (can be backed by DB enums or plain VARCHAR).
"""

from enum import StrEnum


class Platform(StrEnum):
    TAPAZ = "tapaz"
    LALAFO = "lalafo"


class AccountStatus(StrEnum):
    ACTIVE = "active"
    DISABLED = "disabled"
    ERROR = "error"


class ProductStatus(StrEnum):
    DRAFT = "draft"
    READY = "ready"
    PUBLISHED = "published"
    FAILED = "failed"
    ARCHIVED = "archived"


class ListingStatus(StrEnum):
    PUBLISHED = "published"
    DELETED = "deleted"
    HIDDEN = "hidden"
    ERROR = "error"


class AiOperation(StrEnum):
    DESCRIPTION = "description"
    PRICE = "price"


class AiLogStatus(StrEnum):
    SUCCESS = "success"
    ERROR = "error"


class ShareStatus(StrEnum):
    SUCCESS = "success"
    ERROR = "error"