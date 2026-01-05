"""
Door model - connections between Bubbles.
"""

from typing import TYPE_CHECKING, Optional

from sqlalchemy import ForeignKey, String
from sqlalchemy.orm import Mapped, mapped_column, relationship

from models.base import BaseEntityMixin, BaseFieldMixin
from models.database import Base

if TYPE_CHECKING:
    from models.bubble import Bubble


# Door status constants
DOOR_STATUS_OPEN = "open"
DOOR_STATUS_SEALED = "sealed"
DOOR_STATUS_UNKNOWN = "unknown"

# Relation status constants
RELATION_ALLIANCE = "alliance"
RELATION_PEACE = "peace"
RELATION_TENSE_TRADE = "tense_trade"
RELATION_WARY_PEACE = "wary_peace"
RELATION_COLD_CONFLICT = "cold_conflict"
RELATION_QUARANTINE = "quarantine"
RELATION_WAR = "war"


class Door(Base, BaseEntityMixin):
    """
    A Door connects two Bubbles (or leads to an unknown/sealed destination).

    Doors can be:
    - Open: Active connection with trade, diplomacy, conflict
    - Sealed: Deliberately closed, possibly for safety
    - Unknown: Rumored to exist but not yet discovered

    Open doors have relationship tracking:
    - Trade flows (exports/imports)
    - Political relations (alliance to war)
    - Accords and tensions
    """

    __tablename__ = "doors"

    # Source bubble (where the door is located)
    bubble_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("bubbles.id"), nullable=False
    )

    # Connected bubble (nullable for sealed/unknown doors)
    connected_bubble_id: Mapped[Optional[str]] = mapped_column(
        String(36), ForeignKey("bubbles.id"), nullable=True
    )

    # Door status
    status: Mapped[str] = mapped_column(
        String(20), nullable=False, default=DOOR_STATUS_OPEN
    )  # "open" | "sealed" | "unknown"

    # Relationship status (for open doors)
    relation_status: Mapped[Optional[str]] = mapped_column(
        String(30), nullable=True
    )  # "alliance" | "peace" | "tense_trade" | etc.

    # Relationships
    source_bubble: Mapped["Bubble"] = relationship(
        "Bubble",
        back_populates="doors",
        foreign_keys=[bubble_id],
    )

    connected_bubble: Mapped[Optional["Bubble"]] = relationship(
        "Bubble",
        back_populates="incoming_doors",
        foreign_keys=[connected_bubble_id],
    )

    fields: Mapped[list["DoorField"]] = relationship(
        "DoorField",
        back_populates="door",
        cascade="all, delete-orphan",
        order_by="DoorField.field_order",
    )

    def __repr__(self) -> str:
        if self.status == DOOR_STATUS_OPEN and self.connected_bubble:
            return f"<Door({self.name}: {self.source_bubble.name} ↔ {self.connected_bubble.name})>"
        return f"<Door({self.name}, {self.status})>"

    def get_field(self, field_name: str) -> "DoorField | None":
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
    def is_open(self) -> bool:
        """Check if door is open."""
        return self.status == DOOR_STATUS_OPEN

    @property
    def is_sealed(self) -> bool:
        """Check if door is sealed."""
        return self.status == DOOR_STATUS_SEALED

    @property
    def is_unknown(self) -> bool:
        """Check if door location/destination is unknown."""
        return self.status == DOOR_STATUS_UNKNOWN

    def to_dict(self) -> dict:
        """Convert to dictionary for serialization."""
        return {
            "id": self.id,
            "name": self.name,
            "bubble_id": self.bubble_id,
            "connected_bubble_id": self.connected_bubble_id,
            "status": self.status,
            "relation_status": self.relation_status,
            "fields": {f.field_name: f.content for f in self.fields if f.content},
            "created_at": self.created_at.isoformat() if self.created_at else None,
            "updated_at": self.updated_at.isoformat() if self.updated_at else None,
        }


class DoorField(Base, BaseFieldMixin):
    """
    A single field within a Door.

    Door fields vary based on door status:
    - All doors: door_name, physical_form, location, discovery
    - Open doors: connected_summary, relation_history, exports, imports, etc.
    - Sealed doors: sealed_since, sealed_by, seal_method, etc.
    - Unknown doors: evidence, location_theories, whos_searching, etc.
    """

    __tablename__ = "door_fields"

    door_id: Mapped[str] = mapped_column(
        String(36), ForeignKey("doors.id"), nullable=False
    )

    # Relationships
    door: Mapped["Door"] = relationship("Door", back_populates="fields")

    def to_dict(self) -> dict:
        """Convert to dictionary including door_id."""
        base = super().to_dict()
        base["door_id"] = self.door_id
        return base
