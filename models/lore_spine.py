"""
LoreSpine model - the shared lore framework for a campaign.
"""

from typing import TYPE_CHECKING

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import BaseFieldMixin, TimestampMixin, generate_uuid
from models.database import Base

if TYPE_CHECKING:
    from models.campaign import Campaign


class LoreSpine(Base, TimestampMixin):
    """
    The Lore Spine contains campaign-wide lore that applies to all Bubbles.

    It defines:
    - The Convergence event
    - The nature of Doors and The Between
    - Pantheon status
    - Universal ancestries
    - Magic traditions
    - Mother Worlds
    - Campaign themes
    """

    __tablename__ = "lore_spines"

    id: Mapped[str] = mapped_column(
        String(36), primary_key=True, default=generate_uuid
    )

    campaign_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("campaigns.id"), nullable=False, unique=True
    )

    # Relationships
    campaign: Mapped["Campaign"] = relationship("Campaign", back_populates="lore_spine")

    fields: Mapped[list["SpineField"]] = relationship(
        "SpineField",
        back_populates="spine",
        cascade="all, delete-orphan",
        order_by="SpineField.field_order",
    )

    def __repr__(self) -> str:
        completed = sum(1 for f in self.fields if f.is_complete) if self.fields else 0
        total = len(self.fields) if self.fields else 0
        return f"<LoreSpine({completed}/{total} fields)>"

    def get_field(self, field_name: str) -> "SpineField | None":
        """Get a specific field by name."""
        for field in self.fields:
            if field.field_name == field_name:
                return field
        return None

    def get_completed_fields(self) -> dict[str, str]:
        """Get all completed fields as a dictionary."""
        return {
            field.field_name: field.content
            for field in self.fields
            if field.is_complete
        }

    @property
    def completion_percentage(self) -> float:
        """Calculate completion percentage."""
        if not self.fields:
            return 0.0
        completed = sum(1 for f in self.fields if f.is_complete)
        return (completed / len(self.fields)) * 100

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "campaign_id": self.campaign_id,
            "fields": {f.field_name: f.content for f in self.fields if f.content},
            "completion_percentage": self.completion_percentage,
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class SpineField(Base, BaseFieldMixin):
    """
    A single field within the Lore Spine.

    Lore Spine fields (in order):
    1. convergence - The Convergence event
    2. time_since - How long ago
    3. purpose_theories - Why it happened
    4. the_between - The void between Bubbles
    5. door_nature - How Doors work
    6. pantheon_status - What happened to the gods
    7. universal_ancestries - Shared ancestries
    8. magic_traditions - How magic works
    9. mother_worlds - Define the Mother Worlds
    10. themes - Campaign themes and tone
    """

    __tablename__ = "spine_fields"

    spine_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("lore_spines.id"), nullable=False
    )

    # Relationships
    spine: Mapped["LoreSpine"] = relationship("LoreSpine", back_populates="fields")
