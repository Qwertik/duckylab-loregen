"""
NPC (Non-Player Character) model - characters within Bubbles.
"""

from typing import TYPE_CHECKING, Optional

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import BaseEntityMixin, BaseFieldMixin
from models.database import Base

if TYPE_CHECKING:
    from models.bubble import Bubble
    from models.faction import Faction
    from models.poi import POI


class NPC(Base, BaseEntityMixin):
    """
    An NPC is a non-player character within a Bubble.

    NPCs can be:
    - Associated with a POI (their location)
    - Members of a Faction
    - Have combat stats (Draw Steel format)
    - Have negotiation stats
    """

    __tablename__ = "npcs"

    bubble_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("bubbles.id"), nullable=False
    )

    # Optional associations
    poi_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("pois.id"), nullable=True
    )

    faction_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("factions.id"), nullable=True
    )

    # Image fields
    image_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    image_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image_generated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    bubble: Mapped["Bubble"] = relationship("Bubble", back_populates="npcs")

    poi: Mapped[Optional["POI"]] = relationship("POI", back_populates="npcs")

    faction: Mapped[Optional["Faction"]] = relationship("Faction", back_populates="npcs")

    fields: Mapped[list["NPCField"]] = relationship(
        "NPCField",
        back_populates="npc",
        cascade="all, delete-orphan",
        order_by="NPCField.field_order",
    )

    def __repr__(self) -> str:
        affiliations = []
        if self.faction:
            affiliations.append(self.faction.name)
        if self.poi:
            affiliations.append(f"@{self.poi.name}")
        affil_str = f" ({', '.join(affiliations)})" if affiliations else ""
        return f"<NPC({self.name}{affil_str})>"

    def get_field(self, field_name: str) -> "NPCField | None":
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
    def has_combat_stats(self) -> bool:
        """Check if NPC has combat stats."""
        field = self.get_field("combat_stats")
        return field is not None and field.is_complete

    @property
    def has_negotiation_stats(self) -> bool:
        """Check if NPC has negotiation stats."""
        field = self.get_field("negotiation_stats")
        return field is not None and field.is_complete

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "bubble_id": self.bubble_id,
            "poi_id": self.poi_id,
            "faction_id": self.faction_id,
            "has_combat_stats": self.has_combat_stats,
            "has_negotiation_stats": self.has_negotiation_stats,
            "fields": {f.field_name: f.content for f in self.fields if f.content},
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class NPCField(Base, BaseFieldMixin):
    """
    A single field within an NPC.

    NPC fields:
    - concept: Role and basic identity
    - npc_name: Character name
    - ancestry_background: Draw Steel ancestry + history
    - appearance: Physical description
    - personality: Traits and flaw
    - motivation: What drives them
    - secret: Hidden truth
    - relationships: Connections to others
    - combat_stats: Draw Steel stat block
    - negotiation_stats: Draw Steel negotiation profile
    """

    __tablename__ = "npc_fields"

    npc_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("npcs.id"), nullable=False
    )

    # Relationships
    npc: Mapped["NPC"] = relationship("NPC", back_populates="fields")

    def to_dict(self) -> dict:
        """Convert to dictionary including npc_id."""
        base = super().to_dict()
        base["npc_id"] = self.npc_id
        return base
