"""
Campaign model - the top-level container for a Bubble Worlds campaign.
"""

from typing import TYPE_CHECKING, Optional

from sqlalchemy import String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import BaseEntityMixin
from models.database import Base

if TYPE_CHECKING:
    from models.lore_spine import LoreSpine
    from models.bubble import Bubble


class Campaign(Base, BaseEntityMixin):
    """
    A campaign represents a complete Bubble Worlds setting.

    A campaign contains:
    - One LoreSpine (the shared lore across all bubbles)
    - Multiple Bubbles (world fragments)
    """

    __tablename__ = "campaigns"

    # Override name to add description
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    lore_spine: Mapped[Optional["LoreSpine"]] = relationship(
        "LoreSpine",
        back_populates="campaign",
        uselist=False,
        cascade="all, delete-orphan",
    )

    bubbles: Mapped[list["Bubble"]] = relationship(
        "Bubble",
        back_populates="campaign",
        cascade="all, delete-orphan",
        order_by="Bubble.created_at",
    )

    @property
    def bubble_count(self) -> int:
        """Number of bubbles in this campaign."""
        return len(self.bubbles) if self.bubbles else 0

    @property
    def has_lore_spine(self) -> bool:
        """Check if campaign has a lore spine."""
        return self.lore_spine is not None

    def to_dict(self) -> dict:
        """Convert campaign to dictionary for serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "description": self.description,
            "bubble_count": self.bubble_count,
            "has_lore_spine": self.has_lore_spine,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }
