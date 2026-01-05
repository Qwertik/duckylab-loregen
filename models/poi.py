"""
POI (Point of Interest) model - notable locations within Bubbles.
"""

from typing import TYPE_CHECKING, Optional

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import BaseEntityMixin, BaseFieldMixin
from models.database import Base

if TYPE_CHECKING:
    from models.bubble import Bubble
    from models.npc import NPC


# POI type constants
POI_TYPE_SETTLEMENT = "settlement"
POI_TYPE_RUIN = "ruin"
POI_TYPE_LAIR = "lair"
POI_TYPE_LANDMARK = "landmark"
POI_TYPE_DUNGEON = "dungeon"
POI_TYPE_DOOR_SITE = "door_site"


class POI(Base, BaseEntityMixin):
    """
    A Point of Interest is a notable location within a Bubble.

    Types:
    - Settlement: Town, village, city
    - Ruin: Abandoned or destroyed location
    - Lair: Monster or creature home
    - Landmark: Natural or magical feature
    - Dungeon: Adventure site
    - Door Site: Location of a Door between Bubbles
    """

    __tablename__ = "pois"

    bubble_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("bubbles.id"), nullable=False
    )

    poi_type: Mapped[str] = mapped_column(
        String(30), nullable=False, default=POI_TYPE_LANDMARK
    )

    # Image fields
    image_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    image_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image_generated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    bubble: Mapped["Bubble"] = relationship("Bubble", back_populates="pois")

    fields: Mapped[list["POIField"]] = relationship(
        "POIField",
        back_populates="poi",
        cascade="all, delete-orphan",
        order_by="POIField.field_order",
    )

    npcs: Mapped[list["NPC"]] = relationship(
        "NPC",
        back_populates="poi",
    )

    def __repr__(self) -> str:
        return f"<POI({self.name}, {self.poi_type})>"

    def get_field(self, field_name: str) -> "POIField | None":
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
    def npc_count(self) -> int:
        """Count NPCs at this POI."""
        return len(self.npcs) if self.npcs else 0

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "bubble_id": self.bubble_id,
            "poi_type": self.poi_type,
            "npc_count": self.npc_count,
            "fields": {f.field_name: f.content for f in self.fields if f.content},
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class POIField(Base, BaseFieldMixin):
    """
    A single field within a POI.

    POI fields:
    - poi_type: Type of location
    - poi_name: Name of the location
    - location: Where it is in the Bubble
    - description: Vivid 2-3 paragraph description
    - faction_presence: Which factions are here
    - current_issue: Local manifestation of Bubble conflicts
    - secrets: Hidden truths
    - hooks: Adventure opportunities
    - encounter_table: 2d6 encounter table
    """

    __tablename__ = "poi_fields"

    poi_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("pois.id"), nullable=False
    )

    # Relationships
    poi: Mapped["POI"] = relationship("POI", back_populates="fields")

    def to_dict(self) -> dict:
        """Convert to dictionary including poi_id."""
        base = super().to_dict()
        base["poi_id"] = self.poi_id
        return base
