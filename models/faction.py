"""
Faction model - power groups within Bubbles.
"""

from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import BaseEntityMixin, BaseFieldMixin
from models.database import Base

if TYPE_CHECKING:
    from models.bubble import Bubble
    from models.npc import NPC


# Faction type constants
FACTION_TYPE_AUTHORITY = "authority"
FACTION_TYPE_OPPOSITION = "opposition"
FACTION_TYPE_MERCHANTS = "merchants"
FACTION_TYPE_FAITHFUL = "faithful"
FACTION_TYPE_HIDDEN = "hidden"


class Faction(Base, BaseEntityMixin):
    """
    A Faction represents a power group within a Bubble.

    Types:
    - Authority: The ruling power
    - Opposition: Those who challenge the authority
    - Merchants: Economic power players
    - Faithful: Religious organizations
    - Hidden: Secret societies, cults, criminal networks
    """

    __tablename__ = "factions"

    bubble_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("bubbles.id"), nullable=False
    )

    faction_type: Mapped[str] = mapped_column(
        String(30), nullable=False, default=FACTION_TYPE_AUTHORITY
    )

    # Relationships
    bubble: Mapped["Bubble"] = relationship("Bubble", back_populates="factions")

    fields: Mapped[list["FactionField"]] = relationship(
        "FactionField",
        back_populates="faction",
        cascade="all, delete-orphan",
        order_by="FactionField.field_order",
    )

    npcs: Mapped[list["NPC"]] = relationship(
        "NPC",
        back_populates="faction",
    )

    def __repr__(self) -> str:
        return f"<Faction({self.name}, {self.faction_type})>"

    def get_field(self, field_name: str) -> "FactionField | None":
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
    def member_count(self) -> int:
        """Count NPCs in this faction."""
        return len(self.npcs) if self.npcs else 0

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "bubble_id": self.bubble_id,
            "faction_type": self.faction_type,
            "member_count": self.member_count,
            "fields": {f.field_name: f.content for f in self.fields if f.content},
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class FactionField(Base, BaseFieldMixin):
    """
    A single field within a Faction.

    Faction fields:
    - concept: Core identity and purpose
    - goals: What the faction wants
    - resources: What the faction controls
    - weaknesses: Vulnerabilities
    - renown_tiers: Benefits for faction reputation
    """

    __tablename__ = "faction_fields"

    faction_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("factions.id"), nullable=False
    )

    # Relationships
    faction: Mapped["Faction"] = relationship("Faction", back_populates="fields")

    def to_dict(self) -> dict:
        """Convert to dictionary including faction_id."""
        base = super().to_dict()
        base["faction_id"] = self.faction_id
        return base
