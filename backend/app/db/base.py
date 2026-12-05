
"""
Shared SQLAlchemy declarative base.

All database models will inherit from Base.
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """Base class for all application database models."""

    ...
