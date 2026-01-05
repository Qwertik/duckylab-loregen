"""
Base mixins and utilities for database models.
"""

import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import Boolean, DateTime, Integer, String, Text
from sqlalchemy.orm import Mapped, declared_attr, mapped_column


def generate_uuid() -> str:
    """Generate a new UUID string."""
    return str(uuid.uuid4())


class TimestampMixin:
    """Mixin that adds created_at and updated_at timestamps."""

    created_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False
    )


class BaseFieldMixin(TimestampMixin):
    """
    Base mixin for all field tables (SpineField, BubbleField, DoorField, etc.).

    All field tables share the same columns:
    - id: UUID primary key
    - field_name: The field identifier (e.g., "convergence", "mother_world")
    - field_order: Sequence order for generation
    - content: The generated or user-provided content
    - user_input: Original user input (preserved separately)
    - input_mode: How the content was generated ("full", "seed", "auto")
    - is_locked: Whether the field is locked from regeneration
    """

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_uuid
    )

    field_name: Mapped[str] = mapped_column(String(100), nullable=False)
    field_order: Mapped[int] = mapped_column(Integer, nullable=False, default=0)

    content: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    user_input: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    input_mode: Mapped[str] = mapped_column(
        String(20), nullable=False, default="auto"
    )  # "full" | "seed" | "auto"

    is_locked: Mapped[bool] = mapped_column(Boolean, nullable=False, default=False)

    def __repr__(self) -> str:
        status = "locked" if self.is_locked else ("filled" if self.content else "empty")
        return f"<{self.__class__.__name__}({self.field_name}, {status})>"

    @property
    def is_complete(self) -> bool:
        """Check if the field has content."""
        return self.content is not None and self.content.strip() != ""

    def to_dict(self) -> dict:
        """Convert field to dictionary for serialization."""
        return {
            "id": self.id,
            "field_name": self.field_name,
            "field_order": self.field_order,
            "content": self.content,
            "user_input": self.user_input,
            "input_mode": self.input_mode,
            "is_locked": self.is_locked,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class BaseEntityMixin(TimestampMixin):
    """
    Base mixin for main entities (Campaign, Bubble, Door, etc.).

    Provides:
    - id: UUID primary key
    - name: Entity name
    - Timestamps from TimestampMixin
    """

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_uuid
    )

    name: Mapped[str] = mapped_column(String(200), nullable=False)

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}({self.name})>"
