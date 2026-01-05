"""
Context builder service for assembling LLM context.

Uses the Strategy pattern to handle different context requirements
for different entity types (LoreSpine, Bubble, Door, POI, NPC).
"""

from abc import ABC, abstractmethod
from typing import Protocol

from config import CONTEXT_TOKEN_BUDGET
from models.database import get_session
from models.campaign import Campaign
from models.lore_spine import LoreSpine
from models.bubble import Bubble
from models.door import Door
from models.poi import POI
from models.npc import NPC


def estimate_tokens(text: str) -> int:
    """
    Estimate token count for a text string.

    Uses rough approximation of 4 characters per token.
    """
    if not text:
        return 0
    return len(text) // 4


class ContextStrategy(Protocol):
    """Protocol for context building strategies."""

    def build_upstream_context(self, entity_id: str) -> dict:
        """Build context from parent/upstream entities."""
        ...

    def build_sibling_context(self, entity_id: str) -> list[dict]:
        """Build context from sibling entities."""
        ...


class LoreSpineContextStrategy:
    """
    Context strategy for Lore Spine fields.

    Lore Spine has no upstream context - it IS the upstream for everything else.
    """

    def build_upstream_context(self, entity_id: str) -> dict:
        """Lore Spine has no upstream context."""
        return {}

    def build_sibling_context(self, entity_id: str) -> list[dict]:
        """Lore Spine has no siblings."""
        return []


class BubbleContextStrategy:
    """
    Context strategy for Bubble fields.

    Bubbles use the Lore Spine as upstream context.
    """

    def build_upstream_context(self, entity_id: str) -> dict:
        """Get Lore Spine context for this Bubble's campaign."""
        with get_session() as session:
            bubble = session.query(Bubble).filter_by(id=entity_id).first()
            if not bubble:
                return {}

            spine = session.query(LoreSpine).filter_by(
                campaign_id=bubble.campaign_id
            ).first()
            if not spine:
                return {}

            return spine.get_completed_fields()

    def build_sibling_context(self, entity_id: str) -> list[dict]:
        """Get summaries of other Bubbles in the same campaign."""
        with get_session() as session:
            bubble = session.query(Bubble).filter_by(id=entity_id).first()
            if not bubble:
                return []

            siblings = session.query(Bubble).filter(
                Bubble.campaign_id == bubble.campaign_id,
                Bubble.id != entity_id
            ).all()

            return [
                {"name": s.name, "summary": s.get_summary()}
                for s in siblings
            ]


class DoorContextStrategy:
    """
    Context strategy for Door fields.

    Doors use:
    - Lore Spine as high-level context
    - Source Bubble as primary upstream
    - Connected Bubble summary (for open doors)
    """

    def build_upstream_context(self, entity_id: str) -> dict:
        """Get source Bubble and Lore Spine context."""
        with get_session() as session:
            door = session.query(Door).filter_by(id=entity_id).first()
            if not door:
                return {}

            context = {}

            # Get source bubble context
            source_bubble = door.source_bubble
            if source_bubble:
                context["source_bubble"] = {
                    "name": source_bubble.name,
                    "fields": source_bubble.get_completed_fields(),
                }

            # Get connected bubble summary (for open doors)
            if door.connected_bubble:
                context["connected_bubble"] = {
                    "name": door.connected_bubble.name,
                    "summary": door.connected_bubble.get_summary(),
                }

            # Get lore spine
            bubble = door.source_bubble
            if bubble:
                spine = session.query(LoreSpine).filter_by(
                    campaign_id=bubble.campaign_id
                ).first()
                if spine:
                    context["lore_spine"] = spine.get_completed_fields()

            return context

    def build_sibling_context(self, entity_id: str) -> list[dict]:
        """Get other doors from the same source bubble."""
        with get_session() as session:
            door = session.query(Door).filter_by(id=entity_id).first()
            if not door:
                return []

            siblings = session.query(Door).filter(
                Door.bubble_id == door.bubble_id,
                Door.id != entity_id
            ).all()

            return [
                {
                    "name": d.name,
                    "status": d.status,
                    "connected_to": d.connected_bubble.name if d.connected_bubble else None,
                }
                for d in siblings
            ]


class POIContextStrategy:
    """
    Context strategy for POI fields.

    POIs use:
    - Lore Spine as high-level context
    - Parent Bubble as primary upstream
    """

    def build_upstream_context(self, entity_id: str) -> dict:
        """Get parent Bubble and Lore Spine context."""
        with get_session() as session:
            poi = session.query(POI).filter_by(id=entity_id).first()
            if not poi:
                return {}

            context = {}

            # Get parent bubble
            bubble = poi.bubble
            if bubble:
                context["bubble"] = {
                    "name": bubble.name,
                    "fields": bubble.get_completed_fields(),
                }

                # Get lore spine
                spine = session.query(LoreSpine).filter_by(
                    campaign_id=bubble.campaign_id
                ).first()
                if spine:
                    context["lore_spine"] = spine.get_completed_fields()

            return context

    def build_sibling_context(self, entity_id: str) -> list[dict]:
        """Get other POIs in the same Bubble."""
        with get_session() as session:
            poi = session.query(POI).filter_by(id=entity_id).first()
            if not poi:
                return []

            siblings = session.query(POI).filter(
                POI.bubble_id == poi.bubble_id,
                POI.id != entity_id
            ).all()

            return [
                {"name": s.name, "type": s.poi_type}
                for s in siblings
            ]


class NPCContextStrategy:
    """
    Context strategy for NPC fields.

    NPCs use:
    - Lore Spine as high-level context
    - Parent Bubble as primary upstream
    - Associated POI (if any)
    - Associated Faction (if any)
    """

    def build_upstream_context(self, entity_id: str) -> dict:
        """Get parent Bubble, POI, Faction, and Lore Spine context."""
        with get_session() as session:
            npc = session.query(NPC).filter_by(id=entity_id).first()
            if not npc:
                return {}

            context = {}

            # Get parent bubble
            bubble = npc.bubble
            if bubble:
                context["bubble"] = {
                    "name": bubble.name,
                    "fields": bubble.get_completed_fields(),
                }

                # Get lore spine
                spine = session.query(LoreSpine).filter_by(
                    campaign_id=bubble.campaign_id
                ).first()
                if spine:
                    context["lore_spine"] = spine.get_completed_fields()

            # Get associated POI
            if npc.poi:
                context["poi"] = {
                    "name": npc.poi.name,
                    "type": npc.poi.poi_type,
                    "fields": npc.poi.get_completed_fields(),
                }

            # Get associated faction
            if npc.faction:
                context["faction"] = {
                    "name": npc.faction.name,
                    "type": npc.faction.faction_type,
                    "fields": npc.faction.get_completed_fields(),
                }

            return context

    def build_sibling_context(self, entity_id: str) -> list[dict]:
        """Get other NPCs at the same POI or in the same faction."""
        with get_session() as session:
            npc = session.query(NPC).filter_by(id=entity_id).first()
            if not npc:
                return []

            siblings = []

            # NPCs at same POI
            if npc.poi_id:
                poi_siblings = session.query(NPC).filter(
                    NPC.poi_id == npc.poi_id,
                    NPC.id != entity_id
                ).all()
                for s in poi_siblings:
                    siblings.append({
                        "name": s.name,
                        "relation": f"at {npc.poi.name}",
                    })

            # NPCs in same faction
            if npc.faction_id:
                faction_siblings = session.query(NPC).filter(
                    NPC.faction_id == npc.faction_id,
                    NPC.id != entity_id
                ).all()
                for s in faction_siblings:
                    if s.id not in [sib.get("id") for sib in siblings]:
                        siblings.append({
                            "name": s.name,
                            "relation": f"member of {npc.faction.name}",
                        })

            return siblings


# Strategy registry
CONTEXT_STRATEGIES: dict[str, type[ContextStrategy]] = {
    "lore_spine": LoreSpineContextStrategy,
    "bubble": BubbleContextStrategy,
    "door": DoorContextStrategy,
    "poi": POIContextStrategy,
    "npc": NPCContextStrategy,
}


class ContextBuilder:
    """
    Builds context for LLM generation with token budget management.

    Assembles context from:
    - Lore Spine (campaign-level)
    - Upstream entities (parent context)
    - Completed fields (already generated for this entity)
    - Sibling entities (related entities at same level)
    """

    def __init__(self, token_budget: int = CONTEXT_TOKEN_BUDGET):
        self.token_budget = token_budget

    def get_strategy(self, entity_type: str) -> ContextStrategy:
        """Get the appropriate context strategy for an entity type."""
        strategy_class = CONTEXT_STRATEGIES.get(entity_type)
        if not strategy_class:
            raise ValueError(f"Unknown entity type: {entity_type}")
        return strategy_class()

    def get_lore_spine_context(self, campaign_id: str) -> dict:
        """Get lore spine fields for a campaign."""
        with get_session() as session:
            spine = session.query(LoreSpine).filter_by(
                campaign_id=campaign_id
            ).first()
            if not spine:
                return {}
            return spine.get_completed_fields()

    def build_full_context(
        self,
        entity_type: str,
        entity_id: str,
        campaign_id: str,
        completed_fields: dict[str, str],
    ) -> dict:
        """
        Build complete context for field generation.

        Args:
            entity_type: Type of entity being generated
            entity_id: ID of the entity
            campaign_id: ID of the campaign
            completed_fields: Already generated fields for this entity

        Returns:
            Dictionary with lore_spine, upstream, siblings, and completed sections
        """
        strategy = self.get_strategy(entity_type)

        context = {
            "lore_spine": {},
            "upstream": {},
            "siblings": [],
            "completed": completed_fields,
        }

        # Get lore spine (for all types except lore_spine itself)
        if entity_type != "lore_spine":
            context["lore_spine"] = self.get_lore_spine_context(campaign_id)

        # Get upstream context
        context["upstream"] = strategy.build_upstream_context(entity_id)

        # Get sibling context
        context["siblings"] = strategy.build_sibling_context(entity_id)

        return context

    def format_context_for_prompt(
        self,
        context: dict,
        max_tokens: int | None = None,
    ) -> str:
        """
        Format context dictionary into a string for LLM prompt.

        Respects token budget by prioritizing:
        1. Completed fields (most important for continuity)
        2. Lore spine (campaign coherence)
        3. Upstream context (parent entity)
        4. Siblings (nice to have)

        Args:
            context: Context dictionary from build_full_context
            max_tokens: Optional token limit (defaults to self.token_budget)

        Returns:
            Formatted context string
        """
        max_tokens = max_tokens or self.token_budget
        parts = []
        used_tokens = 0

        # Priority 1: Completed fields
        if context.get("completed"):
            completed_text = self._format_completed_fields(context["completed"])
            tokens = estimate_tokens(completed_text)
            if used_tokens + tokens <= max_tokens:
                parts.append(completed_text)
                used_tokens += tokens

        # Priority 2: Lore spine
        if context.get("lore_spine"):
            spine_text = self._format_lore_spine(context["lore_spine"])
            tokens = estimate_tokens(spine_text)
            if used_tokens + tokens <= max_tokens:
                parts.append(spine_text)
                used_tokens += tokens
            elif used_tokens + tokens // 2 <= max_tokens:
                # Use summarized version
                spine_text = self._format_lore_spine_summary(context["lore_spine"])
                parts.append(spine_text)
                used_tokens += estimate_tokens(spine_text)

        # Priority 3: Upstream context
        if context.get("upstream"):
            upstream_text = self._format_upstream(context["upstream"])
            tokens = estimate_tokens(upstream_text)
            if used_tokens + tokens <= max_tokens:
                parts.append(upstream_text)
                used_tokens += tokens
            elif used_tokens + tokens // 2 <= max_tokens:
                upstream_text = self._format_upstream_summary(context["upstream"])
                parts.append(upstream_text)
                used_tokens += estimate_tokens(upstream_text)

        # Priority 4: Siblings
        if context.get("siblings"):
            siblings_text = self._format_siblings(context["siblings"])
            tokens = estimate_tokens(siblings_text)
            if used_tokens + tokens <= max_tokens:
                parts.append(siblings_text)

        return "\n\n".join(parts)

    def _format_completed_fields(self, completed: dict[str, str]) -> str:
        """Format completed fields section."""
        if not completed:
            return ""

        lines = ["## Already Generated (This Entity)"]
        for name, content in completed.items():
            # Truncate long content
            display_content = content[:500] + "..." if len(content) > 500 else content
            lines.append(f"**{name}**: {display_content}")

        return "\n".join(lines)

    def _format_lore_spine(self, spine: dict[str, str]) -> str:
        """Format lore spine section."""
        if not spine:
            return ""

        lines = ["## Campaign Lore Spine"]
        for name, content in spine.items():
            display_content = content[:300] + "..." if len(content) > 300 else content
            lines.append(f"**{name}**: {display_content}")

        return "\n".join(lines)

    def _format_lore_spine_summary(self, spine: dict[str, str]) -> str:
        """Format abbreviated lore spine section."""
        if not spine:
            return ""

        # Only include key fields
        key_fields = ["convergence", "mother_worlds", "themes"]
        lines = ["## Campaign Lore (Summary)"]

        for name in key_fields:
            if name in spine:
                content = spine[name][:200] + "..." if len(spine[name]) > 200 else spine[name]
                lines.append(f"**{name}**: {content}")

        return "\n".join(lines)

    def _format_upstream(self, upstream: dict) -> str:
        """Format upstream context section."""
        if not upstream:
            return ""

        lines = ["## Parent Entity Context"]

        for key, value in upstream.items():
            if isinstance(value, dict):
                if "name" in value:
                    lines.append(f"**{key}**: {value['name']}")
                if "fields" in value:
                    for fname, fcontent in list(value["fields"].items())[:5]:
                        content = fcontent[:200] + "..." if len(fcontent) > 200 else fcontent
                        lines.append(f"  - {fname}: {content}")
                if "summary" in value:
                    lines.append(f"  Summary: {value['summary']}")
            else:
                lines.append(f"**{key}**: {value}")

        return "\n".join(lines)

    def _format_upstream_summary(self, upstream: dict) -> str:
        """Format abbreviated upstream context."""
        if not upstream:
            return ""

        lines = ["## Parent Context (Summary)"]

        for key, value in upstream.items():
            if isinstance(value, dict):
                if "name" in value:
                    lines.append(f"**{key}**: {value['name']}")
                if "summary" in value:
                    lines.append(f"  {value['summary'][:200]}")

        return "\n".join(lines)

    def _format_siblings(self, siblings: list[dict]) -> str:
        """Format siblings section."""
        if not siblings:
            return ""

        lines = ["## Related Entities"]
        for sibling in siblings[:5]:  # Limit to 5 siblings
            if "name" in sibling:
                parts = [sibling["name"]]
                if "type" in sibling:
                    parts.append(f"({sibling['type']})")
                if "relation" in sibling:
                    parts.append(f"- {sibling['relation']}")
                if "summary" in sibling:
                    parts.append(f": {sibling['summary'][:100]}")
                lines.append("- " + " ".join(parts))

        return "\n".join(lines)

    def format_context_preview(
        self,
        lore_spine: dict,
        upstream: dict,
        completed: dict,
    ) -> str:
        """
        Format a brief context preview for UI display.

        Shows what context will be used without full content.
        """
        lines = []

        if lore_spine:
            lines.append("**Lore Spine:**")
            for key in list(lore_spine.keys())[:3]:
                lines.append(f"  - {key}")
            if len(lore_spine) > 3:
                lines.append(f"  - ... and {len(lore_spine) - 3} more")

        if upstream:
            lines.append("\n**Parent Context:**")
            for key in upstream.keys():
                lines.append(f"  - {key}")

        if completed:
            lines.append("\n**Completed Fields:**")
            for key in list(completed.keys())[-3:]:
                lines.append(f"  - {key}")

        return "\n".join(lines) if lines else "No context available yet"
