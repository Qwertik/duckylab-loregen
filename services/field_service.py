"""
Unified field service for all entity types.

Provides CRUD operations for fields across all entity types
(SpineField, BubbleField, DoorField, etc.).
"""

from datetime import datetime
from typing import Any

from models.database import get_session
from models.base import generate_uuid
from models.lore_spine import SpineField
from models.bubble import BubbleField
from models.door import DoorField
from models.faction import FactionField
from models.poi import POIField
from models.npc import NPCField


# Mapping of entity types to their field models and ID columns
FIELD_MODEL_MAP: dict[str, tuple[Any, str]] = {
    "lore_spine": (SpineField, "spine_id"),
    "bubble": (BubbleField, "bubble_id"),
    "door": (DoorField, "door_id"),
    "faction": (FactionField, "faction_id"),
    "poi": (POIField, "poi_id"),
    "npc": (NPCField, "npc_id"),
}


class FieldService:
    """
    Unified service for field operations across all entity types.
    """

    def _get_field_model(self, entity_type: str) -> tuple[Any, str]:
        """Get the field model class and ID column for an entity type."""
        if entity_type not in FIELD_MODEL_MAP:
            raise ValueError(f"Unknown entity type: {entity_type}")
        return FIELD_MODEL_MAP[entity_type]

    def save_field(
        self,
        entity_type: str,
        entity_id: str,
        field_name: str,
        content: str,
        user_input: str | None = None,
        input_mode: str = "auto",
        field_order: int | None = None,
        layer: int | None = None,
    ) -> None:
        """
        Save or update a field.

        Args:
            entity_type: Type of entity (lore_spine, bubble, etc.)
            entity_id: UUID of the parent entity
            field_name: Name of the field
            content: Generated or user-provided content
            user_input: Original user input (preserved separately)
            input_mode: How content was generated (full/seed/auto)
            field_order: Order in sequence (optional, will be looked up)
            layer: Layer number (for bubble fields only)
        """
        FieldModel, id_column = self._get_field_model(entity_type)

        with get_session() as session:
            # Check if field exists
            existing = session.query(FieldModel).filter(
                getattr(FieldModel, id_column) == entity_id,
                FieldModel.field_name == field_name,
            ).first()

            if existing:
                # Update existing
                existing.content = content
                existing.user_input = user_input
                existing.input_mode = input_mode
                existing.updated_at = datetime.utcnow()
            else:
                # Create new
                field_data = {
                    "id": generate_uuid(),
                    "field_name": field_name,
                    "content": content,
                    "user_input": user_input,
                    "input_mode": input_mode,
                    "is_locked": False,
                    "created_at": datetime.utcnow(),
                    "updated_at": datetime.utcnow(),
                }

                # Set the parent ID
                field_data[id_column] = entity_id

                # Set field order if provided or look it up
                if field_order is not None:
                    field_data["field_order"] = field_order
                else:
                    from schemas.field_schemas import get_field_schema
                    schema = get_field_schema(entity_type, field_name)
                    if schema:
                        field_data["field_order"] = schema.get("order", 0)

                # Set layer for bubble fields
                if entity_type == "bubble" and layer is not None:
                    field_data["layer"] = layer
                elif entity_type == "bubble":
                    from schemas.field_schemas import get_field_schema
                    schema = get_field_schema(entity_type, field_name)
                    if schema:
                        field_data["layer"] = schema.get("layer", 1)

                new_field = FieldModel(**field_data)
                session.add(new_field)

    def get_field(
        self,
        entity_type: str,
        entity_id: str,
        field_name: str,
    ) -> dict | None:
        """
        Get a specific field.

        Returns:
            Field data as dict or None if not found
        """
        FieldModel, id_column = self._get_field_model(entity_type)

        with get_session() as session:
            field = session.query(FieldModel).filter(
                getattr(FieldModel, id_column) == entity_id,
                FieldModel.field_name == field_name,
            ).first()

            if field:
                return field.to_dict()
            return None

    def get_fields(
        self,
        entity_type: str,
        entity_id: str,
    ) -> list[dict]:
        """
        Get all fields for an entity.

        Returns:
            List of field data dicts, ordered by field_order
        """
        FieldModel, id_column = self._get_field_model(entity_type)

        with get_session() as session:
            fields = session.query(FieldModel).filter(
                getattr(FieldModel, id_column) == entity_id,
            ).order_by(FieldModel.field_order).all()

            return [f.to_dict() for f in fields]

    def get_completed_fields(
        self,
        entity_type: str,
        entity_id: str,
    ) -> dict[str, str]:
        """
        Get all completed fields as a dict.

        Returns:
            Dict of field_name -> content for fields with content
        """
        FieldModel, id_column = self._get_field_model(entity_type)

        with get_session() as session:
            fields = session.query(FieldModel).filter(
                getattr(FieldModel, id_column) == entity_id,
                FieldModel.content.isnot(None),
            ).all()

            return {f.field_name: f.content for f in fields}

    def get_locked_fields(
        self,
        entity_type: str,
        entity_id: str,
    ) -> set[str]:
        """
        Get set of locked field names.

        Returns:
            Set of field names that are locked
        """
        FieldModel, id_column = self._get_field_model(entity_type)

        with get_session() as session:
            fields = session.query(FieldModel.field_name).filter(
                getattr(FieldModel, id_column) == entity_id,
                FieldModel.is_locked == True,
            ).all()

            return {f[0] for f in fields}

    def lock_field(
        self,
        entity_type: str,
        entity_id: str,
        field_name: str,
        locked: bool = True,
    ) -> bool:
        """
        Lock or unlock a field.

        Returns:
            True if field was found and updated
        """
        FieldModel, id_column = self._get_field_model(entity_type)

        with get_session() as session:
            field = session.query(FieldModel).filter(
                getattr(FieldModel, id_column) == entity_id,
                FieldModel.field_name == field_name,
            ).first()

            if field:
                field.is_locked = locked
                field.updated_at = datetime.utcnow()
                return True
            return False

    def delete_field(
        self,
        entity_type: str,
        entity_id: str,
        field_name: str,
    ) -> bool:
        """
        Delete a field.

        Returns:
            True if field was found and deleted
        """
        FieldModel, id_column = self._get_field_model(entity_type)

        with get_session() as session:
            field = session.query(FieldModel).filter(
                getattr(FieldModel, id_column) == entity_id,
                FieldModel.field_name == field_name,
            ).first()

            if field:
                session.delete(field)
                return True
            return False

    def clear_fields(
        self,
        entity_type: str,
        entity_id: str,
        exclude_locked: bool = True,
    ) -> int:
        """
        Clear all fields for an entity.

        Args:
            entity_type: Type of entity
            entity_id: Entity UUID
            exclude_locked: If True, don't delete locked fields

        Returns:
            Number of fields deleted
        """
        FieldModel, id_column = self._get_field_model(entity_type)

        with get_session() as session:
            query = session.query(FieldModel).filter(
                getattr(FieldModel, id_column) == entity_id,
            )

            if exclude_locked:
                query = query.filter(FieldModel.is_locked == False)

            count = query.count()
            query.delete()

            return count

    def get_completion_stats(
        self,
        entity_type: str,
        entity_id: str,
    ) -> dict:
        """
        Get completion statistics for an entity.

        Returns:
            Dict with completed, locked, total, and percentage
        """
        from schemas.field_schemas import get_field_sequence

        FieldModel, id_column = self._get_field_model(entity_type)
        total_fields = len(get_field_sequence(entity_type))

        with get_session() as session:
            fields = session.query(FieldModel).filter(
                getattr(FieldModel, id_column) == entity_id,
            ).all()

            completed = sum(1 for f in fields if f.content)
            locked = sum(1 for f in fields if f.is_locked)

            return {
                "completed": completed,
                "locked": locked,
                "total": total_fields,
                "percentage": (completed / total_fields * 100) if total_fields > 0 else 0,
            }
