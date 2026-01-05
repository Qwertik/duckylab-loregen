"""
Tests for the ContextBuilder service.
"""

import pytest

from services.context_builder import ContextBuilder, estimate_tokens


class TestContextBuilder:
    """Tests for ContextBuilder class."""

    @pytest.fixture
    def builder(self):
        """Create a ContextBuilder instance."""
        return ContextBuilder()

    def test_init(self, builder):
        """ContextBuilder should initialize with default token budget."""
        assert builder is not None
        assert builder.token_budget > 0

    def test_format_context_preview_empty(self, builder):
        """format_context_preview should handle empty context."""
        preview = builder.format_context_preview(
            lore_spine={},
            upstream={},
            completed={},
        )
        assert preview == "No context available yet"

    def test_format_context_preview_with_lore_spine(self, builder):
        """format_context_preview should include lore spine content."""
        preview = builder.format_context_preview(
            lore_spine={"convergence": "The worlds merged in fire."},
            upstream={},
            completed={},
        )
        assert preview is not None
        assert "convergence" in preview.lower()

    def test_format_context_preview_with_completed(self, builder):
        """format_context_preview should include completed fields."""
        preview = builder.format_context_preview(
            lore_spine={},
            upstream={},
            completed={"mother_world": "A realm of eternal twilight."},
        )
        assert preview is not None
        assert "mother_world" in preview.lower()

    def test_format_context_preview_with_upstream(self, builder):
        """format_context_preview should include upstream context."""
        preview = builder.format_context_preview(
            lore_spine={},
            upstream={"bubble": {"bubble_name": "The Twilight Vale"}},
            completed={},
        )
        assert preview is not None
        assert "bubble" in preview.lower()

    def test_format_context_for_prompt(self, builder):
        """format_context_for_prompt should create formatted string."""
        context = {
            "lore_spine": {"convergence": "Test convergence content."},
            "completed": {"field1": "Field 1 content"},
        }
        result = builder.format_context_for_prompt(context, max_tokens=1000)
        assert isinstance(result, str)

    def test_format_context_for_prompt_respects_token_limit(self, builder):
        """format_context_for_prompt should respect token limits."""
        # Create a very long context
        long_content = "A" * 10000
        context = {
            "lore_spine": {"convergence": long_content},
            "completed": {"field1": long_content},
        }
        result = builder.format_context_for_prompt(context, max_tokens=100)
        # Result should be truncated (either empty or smaller than original)
        # Note: With very tight limits, might not include anything
        assert len(result) < len(long_content)


class TestContextBuilderStrategies:
    """Tests for context building strategies."""

    @pytest.fixture
    def builder(self):
        """Create a ContextBuilder instance."""
        return ContextBuilder()

    def test_lore_spine_strategy_exists(self, builder):
        """LoreSpine strategy should exist."""
        strategy = builder.get_strategy("lore_spine")
        assert strategy is not None

    def test_bubble_strategy_exists(self, builder):
        """Bubble strategy should exist."""
        strategy = builder.get_strategy("bubble")
        assert strategy is not None

    def test_door_strategy_exists(self, builder):
        """Door strategy should exist."""
        strategy = builder.get_strategy("door")
        assert strategy is not None

    def test_poi_strategy_exists(self, builder):
        """POI strategy should exist."""
        strategy = builder.get_strategy("poi")
        assert strategy is not None

    def test_npc_strategy_exists(self, builder):
        """NPC strategy should exist."""
        strategy = builder.get_strategy("npc")
        assert strategy is not None

    def test_unknown_strategy_raises(self, builder):
        """Unknown entity type should raise ValueError."""
        with pytest.raises(ValueError):
            builder.get_strategy("unknown_entity")


class TestTokenEstimation:
    """Tests for token estimation."""

    def test_estimate_tokens(self):
        """estimate_tokens should return reasonable estimates."""
        text = "This is a test sentence with some words."
        tokens = estimate_tokens(text)
        assert tokens > 0
        assert tokens < len(text)  # Tokens should be fewer than characters

    def test_estimate_tokens_empty(self):
        """estimate_tokens should handle empty string."""
        tokens = estimate_tokens("")
        assert tokens == 0

    def test_estimate_tokens_none(self):
        """estimate_tokens should handle None."""
        tokens = estimate_tokens(None)
        assert tokens == 0
