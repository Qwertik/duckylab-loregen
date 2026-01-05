"""
Tests for the FieldService.
"""

import pytest
from unittest.mock import patch, MagicMock

from services.field_service import FieldService, FIELD_MODEL_MAP
from models.lore_spine import SpineField
from models.bubble import BubbleField
from models.door import DoorField
from models.poi import POIField
from models.npc import NPCField


class TestFieldService:
    """Tests for FieldService class."""

    @pytest.fixture
    def service(self):
        """Create a FieldService instance."""
        return FieldService()

    def test_init(self, service):
        """FieldService should initialize properly."""
        assert service is not None

    def test_get_field_model_lore_spine(self, service):
        """Should return correct model tuple for lore_spine."""
        model, id_column = service._get_field_model("lore_spine")
        assert model is SpineField
        assert id_column == "spine_id"

    def test_get_field_model_bubble(self, service):
        """Should return correct model tuple for bubble."""
        model, id_column = service._get_field_model("bubble")
        assert model is BubbleField
        assert id_column == "bubble_id"

    def test_get_field_model_door(self, service):
        """Should return correct model tuple for door."""
        model, id_column = service._get_field_model("door")
        assert model is DoorField
        assert id_column == "door_id"

    def test_get_field_model_poi(self, service):
        """Should return correct model tuple for poi."""
        model, id_column = service._get_field_model("poi")
        assert model is POIField
        assert id_column == "poi_id"

    def test_get_field_model_npc(self, service):
        """Should return correct model tuple for npc."""
        model, id_column = service._get_field_model("npc")
        assert model is NPCField
        assert id_column == "npc_id"

    def test_get_field_model_unknown(self, service):
        """Should raise ValueError for unknown entity type."""
        with pytest.raises(ValueError) as exc_info:
            service._get_field_model("unknown")
        assert "Unknown entity type" in str(exc_info.value)

    def test_field_model_map_completeness(self):
        """FIELD_MODEL_MAP should have all expected entity types."""
        expected_types = {"lore_spine", "bubble", "door", "faction", "poi", "npc"}
        assert set(FIELD_MODEL_MAP.keys()) == expected_types


class TestFieldServiceWithMockDB:
    """Tests for FieldService with mocked database."""

    @pytest.fixture
    def service(self):
        """Create a FieldService instance."""
        return FieldService()

    @patch("services.field_service.get_session")
    def test_save_field_creates_new(self, mock_session_ctx, service):
        """save_field should create a new field if it doesn't exist."""
        # Setup mock
        mock_session = MagicMock()
        mock_session_ctx.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_session_ctx.return_value.__exit__ = MagicMock(return_value=False)
        mock_session.query.return_value.filter.return_value.first.return_value = None

        # Call method
        service.save_field(
            entity_type="lore_spine",
            entity_id="test-id",
            field_name="convergence",
            content="Test content",
            user_input=None,
            input_mode="auto",
        )

        # Verify
        mock_session.add.assert_called_once()

    @patch("services.field_service.get_session")
    def test_save_field_updates_existing(self, mock_session_ctx, service):
        """save_field should update an existing field."""
        # Setup mock
        mock_session = MagicMock()
        mock_session_ctx.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_session_ctx.return_value.__exit__ = MagicMock(return_value=False)

        existing_field = MagicMock()
        existing_field.content = "Old content"
        mock_session.query.return_value.filter.return_value.first.return_value = existing_field

        # Call method
        service.save_field(
            entity_type="lore_spine",
            entity_id="test-id",
            field_name="convergence",
            content="New content",
            user_input=None,
            input_mode="auto",
        )

        # Verify update
        assert existing_field.content == "New content"

    @patch("services.field_service.get_session")
    def test_lock_field(self, mock_session_ctx, service):
        """lock_field should update the is_locked flag."""
        # Setup mock
        mock_session = MagicMock()
        mock_session_ctx.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_session_ctx.return_value.__exit__ = MagicMock(return_value=False)

        existing_field = MagicMock()
        existing_field.is_locked = False
        mock_session.query.return_value.filter.return_value.first.return_value = existing_field

        # Call method
        result = service.lock_field(
            entity_type="lore_spine",
            entity_id="test-id",
            field_name="convergence",
            locked=True,
        )

        # Verify
        assert result is True
        assert existing_field.is_locked is True

    @patch("services.field_service.get_session")
    def test_lock_field_not_found(self, mock_session_ctx, service):
        """lock_field should return False if field not found."""
        # Setup mock
        mock_session = MagicMock()
        mock_session_ctx.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_session_ctx.return_value.__exit__ = MagicMock(return_value=False)
        mock_session.query.return_value.filter.return_value.first.return_value = None

        # Call method
        result = service.lock_field(
            entity_type="lore_spine",
            entity_id="test-id",
            field_name="convergence",
            locked=True,
        )

        # Verify
        assert result is False

    @patch("services.field_service.get_session")
    def test_get_completed_fields(self, mock_session_ctx, service):
        """get_completed_fields should return dict of completed fields."""
        # Setup mock
        mock_session = MagicMock()
        mock_session_ctx.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_session_ctx.return_value.__exit__ = MagicMock(return_value=False)

        field1 = MagicMock()
        field1.field_name = "convergence"
        field1.content = "Convergence content"

        field2 = MagicMock()
        field2.field_name = "time_since"
        field2.content = "Time since content"

        mock_session.query.return_value.filter.return_value.all.return_value = [
            field1, field2
        ]

        # Call method
        result = service.get_completed_fields("lore_spine", "test-id")

        # Verify - fields with content should be returned
        assert "convergence" in result
        assert "time_since" in result
        assert result["convergence"] == "Convergence content"

    @patch("services.field_service.get_session")
    def test_get_fields_returns_list(self, mock_session_ctx, service):
        """get_fields should return list of field data."""
        # Setup mock
        mock_session = MagicMock()
        mock_session_ctx.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_session_ctx.return_value.__exit__ = MagicMock(return_value=False)

        field1 = MagicMock()
        field1.to_dict.return_value = {
            "field_name": "convergence",
            "field_order": 0,
            "content": "Content",
            "user_input": None,
            "input_mode": "auto",
            "is_locked": False,
        }

        mock_session.query.return_value.filter.return_value.order_by.return_value.all.return_value = [
            field1
        ]

        # Call method
        result = service.get_fields("lore_spine", "test-id")

        # Verify
        assert isinstance(result, list)
        assert len(result) == 1

    @patch("services.field_service.get_session")
    def test_get_field(self, mock_session_ctx, service):
        """get_field should return field data or None."""
        # Setup mock
        mock_session = MagicMock()
        mock_session_ctx.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_session_ctx.return_value.__exit__ = MagicMock(return_value=False)

        field = MagicMock()
        field.to_dict.return_value = {
            "field_name": "convergence",
            "content": "Content",
        }
        mock_session.query.return_value.filter.return_value.first.return_value = field

        # Call method
        result = service.get_field("lore_spine", "test-id", "convergence")

        # Verify
        assert result is not None
        assert result["field_name"] == "convergence"

    @patch("services.field_service.get_session")
    def test_get_field_not_found(self, mock_session_ctx, service):
        """get_field should return None if field not found."""
        # Setup mock
        mock_session = MagicMock()
        mock_session_ctx.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_session_ctx.return_value.__exit__ = MagicMock(return_value=False)
        mock_session.query.return_value.filter.return_value.first.return_value = None

        # Call method
        result = service.get_field("lore_spine", "test-id", "nonexistent")

        # Verify
        assert result is None

    @patch("services.field_service.get_session")
    def test_delete_field(self, mock_session_ctx, service):
        """delete_field should remove field and return True."""
        # Setup mock
        mock_session = MagicMock()
        mock_session_ctx.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_session_ctx.return_value.__exit__ = MagicMock(return_value=False)

        field = MagicMock()
        mock_session.query.return_value.filter.return_value.first.return_value = field

        # Call method
        result = service.delete_field("lore_spine", "test-id", "convergence")

        # Verify
        assert result is True
        mock_session.delete.assert_called_once_with(field)

    @patch("services.field_service.get_session")
    def test_get_locked_fields(self, mock_session_ctx, service):
        """get_locked_fields should return set of locked field names."""
        # Setup mock
        mock_session = MagicMock()
        mock_session_ctx.return_value.__enter__ = MagicMock(return_value=mock_session)
        mock_session_ctx.return_value.__exit__ = MagicMock(return_value=False)

        mock_session.query.return_value.filter.return_value.all.return_value = [
            ("convergence",),
            ("time_since",),
        ]

        # Call method
        result = service.get_locked_fields("lore_spine", "test-id")

        # Verify
        assert isinstance(result, set)
        assert "convergence" in result
        assert "time_since" in result
