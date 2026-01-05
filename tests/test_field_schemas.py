"""
Tests for field schema definitions.
"""

import pytest

from schemas.field_schemas import (
    LORE_SPINE_FIELDS,
    BUBBLE_FIELDS,
    DOOR_IDENTITY_FIELDS,
    DOOR_OPEN_FIELDS,
    POI_FIELDS,
    NPC_FIELDS,
    get_field_sequence,
    get_field_schema,
    get_fields_for_entity,
)


class TestLoreSpineFields:
    """Tests for Lore Spine field definitions."""

    def test_lore_spine_fields_exist(self):
        """Lore spine fields should be defined."""
        assert len(LORE_SPINE_FIELDS) > 0

    def test_lore_spine_fields_have_required_keys(self):
        """Each field should have required keys."""
        required_keys = {"name", "label", "description", "order"}
        for field in LORE_SPINE_FIELDS:
            assert required_keys.issubset(field.keys()), f"Field {field.get('name')} missing keys"

    def test_lore_spine_field_orders_unique(self):
        """Field orders should be unique."""
        orders = [f["order"] for f in LORE_SPINE_FIELDS]
        assert len(orders) == len(set(orders)), "Duplicate field orders found"

    def test_lore_spine_field_names_unique(self):
        """Field names should be unique."""
        names = [f["name"] for f in LORE_SPINE_FIELDS]
        assert len(names) == len(set(names)), "Duplicate field names found"

    def test_convergence_is_first(self):
        """Convergence should be the first field (order 1)."""
        convergence = next((f for f in LORE_SPINE_FIELDS if f["name"] == "convergence"), None)
        assert convergence is not None
        assert convergence["order"] == 1  # First field has order 1


class TestBubbleFields:
    """Tests for Bubble field definitions."""

    def test_bubble_fields_exist(self):
        """Bubble fields should be defined."""
        assert len(BUBBLE_FIELDS) > 0

    def test_bubble_fields_have_layer(self):
        """Each bubble field should have a layer."""
        for field in BUBBLE_FIELDS:
            assert "layer" in field, f"Field {field['name']} missing layer"
            assert field["layer"] in range(1, 8), f"Invalid layer for {field['name']}"

    def test_bubble_fields_have_required_keys(self):
        """Each field should have required keys."""
        required_keys = {"name", "label", "description", "order", "layer"}
        for field in BUBBLE_FIELDS:
            assert required_keys.issubset(field.keys()), f"Field {field['name']} missing keys"

    def test_layer_1_identity_fields_exist(self):
        """Layer 1 (Identity) fields should exist."""
        layer_1 = [f for f in BUBBLE_FIELDS if f["layer"] == 1]
        assert len(layer_1) >= 6  # At least mother_world, the_taking, etc.

    def test_layer_2_terrain_fields_exist(self):
        """Layer 2 (Terrain) fields should exist."""
        layer_2 = [f for f in BUBBLE_FIELDS if f["layer"] == 2]
        assert len(layer_2) >= 4  # At least primary_biome, climate_anomaly, etc.


class TestDoorFields:
    """Tests for Door field definitions."""

    def test_door_identity_fields_exist(self):
        """Door identity fields should be defined."""
        assert len(DOOR_IDENTITY_FIELDS) > 0

    def test_door_open_fields_exist(self):
        """Door open status fields should be defined."""
        assert len(DOOR_OPEN_FIELDS) > 0

    def test_door_fields_have_required_keys(self):
        """Each door field should have required keys."""
        required_keys = {"name", "label", "description", "order"}
        for field in DOOR_IDENTITY_FIELDS + DOOR_OPEN_FIELDS:
            assert required_keys.issubset(field.keys()), f"Field {field['name']} missing keys"


class TestPOIFields:
    """Tests for POI field definitions."""

    def test_poi_fields_exist(self):
        """POI fields should be defined."""
        assert len(POI_FIELDS) > 0

    def test_poi_has_essential_fields(self):
        """POI should have essential fields."""
        field_names = [f["name"] for f in POI_FIELDS]
        assert "poi_type" in field_names
        assert "poi_name" in field_names
        assert "description" in field_names  # Field is named 'description', not 'poi_description'


class TestNPCFields:
    """Tests for NPC field definitions."""

    def test_npc_fields_exist(self):
        """NPC fields should be defined."""
        assert len(NPC_FIELDS) > 0

    def test_npc_has_essential_fields(self):
        """NPC should have essential fields."""
        field_names = [f["name"] for f in NPC_FIELDS]
        assert "concept" in field_names
        assert "npc_name" in field_names
        assert "personality" in field_names


class TestHelperFunctions:
    """Tests for schema helper functions."""

    def test_get_field_sequence_lore_spine(self):
        """get_field_sequence should return ordered field names."""
        sequence = get_field_sequence("lore_spine")
        assert len(sequence) > 0
        assert sequence[0] == "convergence"  # First field

    def test_get_field_sequence_bubble(self):
        """get_field_sequence for bubble should return fields."""
        sequence = get_field_sequence("bubble")
        assert len(sequence) > 0

    def test_get_field_sequence_unknown_entity(self):
        """get_field_sequence should raise for unknown entity."""
        with pytest.raises(ValueError):
            get_field_sequence("unknown_entity")

    def test_get_field_schema_exists(self):
        """get_field_schema should return schema for valid field."""
        schema = get_field_schema("lore_spine", "convergence")
        assert schema is not None
        assert schema["name"] == "convergence"

    def test_get_field_schema_not_found(self):
        """get_field_schema should return None for invalid field."""
        schema = get_field_schema("lore_spine", "nonexistent_field")
        assert schema is None

    def test_get_fields_for_entity(self):
        """get_fields_for_entity should return fields for valid entity."""
        fields = get_fields_for_entity("lore_spine")
        assert len(fields) > 0
        assert all("name" in f for f in fields)

    def test_get_fields_for_unknown_entity(self):
        """get_fields_for_entity should raise for unknown entity."""
        with pytest.raises(ValueError):
            get_fields_for_entity("unknown")
