"""
Bubble model - a world fragment in the Bubble Worlds setting.
"""

from typing import TYPE_CHECKING, Optional

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import BaseEntityMixin, BaseFieldMixin
from models.database import Base

if TYPE_CHECKING:
    from models.campaign import Campaign
    from models.door import Door
    from models.faction import Faction
    from models.poi import POI
    from models.npc import NPC


class Bubble(Base, BaseEntityMixin):
    """
    A Bubble is a fragment of a Mother World brought together by the Convergence.

    Bubbles have 7 layers of detail:
    1. Identity - Origin, reaction to Convergence, name, size
    2. Terrain - Biome, climate, landmarks, resources, hazards
    3. Fauna & Flora - Species, plants, ecological balance
    4. Monsters - Predators, Convergence-born, threats
    5. Peoples - Ancestries, populations, cultural dynamics
    6. Factions - Power structures, organizations
    7. Issues - Conflicts, tensions, ticking clocks
    """

    __tablename__ = "bubbles"

    campaign_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("campaigns.id"), nullable=False
    )

    # Image fields
    image_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    image_prompt: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    image_generated_at: Mapped[Optional[datetime]] = mapped_column(DateTime, nullable=True)

    # Relationships
    campaign: Mapped["Campaign"] = relationship("Campaign", back_populates="bubbles")

    fields: Mapped[list["BubbleField"]] = relationship(
        "BubbleField",
        back_populates="bubble",
        cascade="all, delete-orphan",
        order_by="BubbleField.layer, BubbleField.field_order",
    )

    # Doors originating from this bubble
    doors: Mapped[list["Door"]] = relationship(
        "Door",
        back_populates="source_bubble",
        foreign_keys="Door.bubble_id",
        cascade="all, delete-orphan",
    )

    # Doors connecting TO this bubble (from other bubbles)
    incoming_doors: Mapped[list["Door"]] = relationship(
        "Door",
        back_populates="connected_bubble",
        foreign_keys="Door.connected_bubble_id",
    )

    factions: Mapped[list["Faction"]] = relationship(
        "Faction",
        back_populates="bubble",
        cascade="all, delete-orphan",
    )

    pois: Mapped[list["POI"]] = relationship(
        "POI",
        back_populates="bubble",
        cascade="all, delete-orphan",
    )

    npcs: Mapped[list["NPC"]] = relationship(
        "NPC",
        back_populates="bubble",
        cascade="all, delete-orphan",
    )

    def __repr__(self) -> str:
        return f"<Bubble({self.name}, {len(self.doors) if self.doors else 0} doors)>"

    def get_field(self, field_name: str) -> "BubbleField | None":
        """Get a specific field by name."""
        for field in self.fields:
            if field.field_name == field_name:
                return field
        return None

    def get_layer_fields(self, layer: int) -> list["BubbleField"]:
        """Get all fields for a specific layer."""
        return [f for f in self.fields if f.layer == layer]

    def get_completed_fields(self) -> dict[str, str]:
        """Get all completed fields as a dictionary."""
        return {
            field.field_name: field.content
            for field in self.fields
            if field.is_complete
        }

    def get_layer_completion(self, layer: int) -> tuple[int, int]:
        """Get completion status for a layer (completed, total)."""
        layer_fields = self.get_layer_fields(layer)
        completed = sum(1 for f in layer_fields if f.is_complete)
        return completed, len(layer_fields)

    @property
    def open_door_count(self) -> int:
        """Count of open doors from this bubble."""
        if not self.doors:
            return 0
        return sum(1 for d in self.doors if d.status == "open")

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "campaign_id": self.campaign_id,
            "door_count": len(self.doors) if self.doors else 0,
            "open_door_count": self.open_door_count,
            "fields": {f.field_name: f.content for f in self.fields if f.content},
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }

    def get_summary(self) -> str:
        """Generate a brief summary of this bubble for door connections."""
        fields = self.get_completed_fields()

        mother_world = fields.get("mother_world", "unknown origin")
        biome = fields.get("primary_biome", "")
        authority = fields.get("the_authority", "")
        size = fields.get("bubble_size", "")

        parts = [f"{self.name}"]
        if size:
            parts.append(f"is a {size} fragment")
        if mother_world:
            parts.append(f"from {mother_world}")

        summary = " ".join(parts) + "."

        if biome:
            summary += f" {biome}."
        if authority:
            summary += f" Ruled by {authority}."

        return summary.strip()


class BubbleField(Base, BaseFieldMixin):
    """
    A single field within a Bubble.

    Fields are organized into 7 layers.
    """

    __tablename__ = "bubble_fields"

    bubble_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("bubbles.id"), nullable=False
    )

    # Layer number (1-7)
    layer: Mapped[int] = mapped_column(Integer, nullable=False, default=1)

    # Relationships
    bubble: Mapped["Bubble"] = relationship("Bubble", back_populates="fields")

    def to_dict(self) -> dict:
        """Convert to dictionary including layer."""
        base = super().to_dict()
        base["layer"] = self.layer
        base["bubble_id"] = self.bubble_id
        return base
