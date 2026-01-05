"""
Field definitions for all entity types in Bubble Worlds Generator.

Each field schema contains:
- name: Internal identifier
- label: Display label for UI
- description: Help text for generation
- order: Sequence order within entity/layer
- layer: (Bubbles only) Which layer the field belongs to
"""

from typing import TypedDict, Optional


class FieldSchema(TypedDict, total=False):
    """Schema for a single field definition."""

    name: str
    label: str
    description: str
    order: int
    layer: Optional[int]  # Only for bubble fields


# =============================================================================
# Lore Spine Fields
# =============================================================================

LORE_SPINE_FIELDS: list[FieldSchema] = [
    {
        "name": "convergence",
        "label": "The Convergence",
        "description": "What happened when all worlds were pulled together? What did witnesses experience?",
        "order": 1,
    },
    {
        "name": "time_since",
        "label": "Time Since",
        "description": "How long ago did the Convergence occur? Do all Bubbles agree on the timeframe?",
        "order": 2,
    },
    {
        "name": "purpose_theories",
        "label": "The Purpose (Theories)",
        "description": "Generate 4-5 competing theories about why the Convergence happened. Different factions believe different theories.",
        "order": 3,
    },
    {
        "name": "the_between",
        "label": "The Between",
        "description": "What exists in the void between Bubbles? What dangers lurk there?",
        "order": 4,
    },
    {
        "name": "door_nature",
        "label": "Door Nature",
        "description": "How do Doors work? Were they always there or did they form? Who can use them?",
        "order": 5,
    },
    {
        "name": "pantheon_status",
        "label": "Pantheon Status",
        "description": "What happened to the gods? Did they come with their Bubbles? Are they cut off? Changed?",
        "order": 6,
    },
    {
        "name": "universal_ancestries",
        "label": "Universal Ancestries",
        "description": "Which ancestries appear across multiple Bubbles? Use Draw Steel ancestries.",
        "order": 7,
    },
    {
        "name": "magic_traditions",
        "label": "Magic Traditions",
        "description": "How does magic function post-Convergence? Any changes or limitations?",
        "order": 8,
    },
    {
        "name": "mother_worlds",
        "label": "Mother Worlds",
        "description": "Define 3-5 distinct Mother Worlds that Bubbles can originate from. Each should have a unique theme and aesthetic.",
        "order": 9,
    },
    {
        "name": "themes",
        "label": "Themes & Tone",
        "description": "What are the overarching themes of this campaign? Tone guidance for generation.",
        "order": 10,
    },
]

# =============================================================================
# Bubble Fields (organized by layer)
# =============================================================================

BUBBLE_FIELDS: list[FieldSchema] = [
    # -------------------------------------------------------------------------
    # Layer 1: Identity
    # -------------------------------------------------------------------------
    {
        "layer": 1,
        "name": "mother_world",
        "label": "Mother World (Lost)",
        "description": "Which Mother World was this Bubble taken from?",
        "order": 1,
    },
    {
        "layer": 1,
        "name": "the_taking",
        "label": "The Taking",
        "description": "What were inhabitants doing when the Convergence happened? What was lost?",
        "order": 2,
    },
    {
        "layer": 1,
        "name": "convergence_reaction",
        "label": "Convergence Reaction",
        "description": "How did inhabitants respond? Denial? War? New religion?",
        "order": 3,
    },
    {
        "layer": 1,
        "name": "time_perception",
        "label": "Time Perception",
        "description": "Do they agree with other Bubbles about how long it's been?",
        "order": 4,
    },
    {
        "layer": 1,
        "name": "bubble_name",
        "label": "Bubble Name",
        "description": "What do inhabitants call this place?",
        "order": 5,
    },
    {
        "layer": 1,
        "name": "bubble_size",
        "label": "Bubble Size",
        "description": "How large is this fragment? Village? Kingdom? Continent shard?",
        "order": 6,
    },
    {
        "layer": 1,
        "name": "boundary_nature",
        "label": "Boundary Nature",
        "description": "What exists at the edges? Mist? Cliff? Void?",
        "order": 7,
    },
    {
        "layer": 1,
        "name": "purpose_theory",
        "label": "Local Purpose Theory",
        "description": "What do THIS Bubble's people believe about why the Convergence happened?",
        "order": 8,
    },
    # -------------------------------------------------------------------------
    # Layer 2: Terrain
    # -------------------------------------------------------------------------
    {
        "layer": 2,
        "name": "primary_biome",
        "label": "Primary Biome",
        "description": "Dominant environment type",
        "order": 1,
    },
    {
        "layer": 2,
        "name": "climate_anomaly",
        "label": "Climate Anomaly",
        "description": "How did the Convergence warp the natural order?",
        "order": 2,
    },
    {
        "layer": 2,
        "name": "landmark_features",
        "label": "Landmark Features",
        "description": "3-5 notable geographic elements",
        "order": 3,
    },
    {
        "layer": 2,
        "name": "natural_resources",
        "label": "Natural Resources",
        "description": "What can be harvested, mined, hunted?",
        "order": 4,
    },
    {
        "layer": 2,
        "name": "terrain_hazards",
        "label": "Terrain Hazards",
        "description": "Environmental dangers. Include Draw Steel test difficulties.",
        "order": 5,
    },
    {
        "layer": 2,
        "name": "travel_difficulty",
        "label": "Travel Difficulty",
        "description": "Easy/Moderate/Hard/Deadly with notes on travel times",
        "order": 6,
    },
    # -------------------------------------------------------------------------
    # Layer 3: Fauna & Flora
    # -------------------------------------------------------------------------
    {
        "layer": 3,
        "name": "keystone_species",
        "label": "Keystone Species",
        "description": "Dominant animal that shapes the ecosystem",
        "order": 1,
    },
    {
        "layer": 3,
        "name": "useful_flora",
        "label": "Useful Flora",
        "description": "Plants with material or alchemical value",
        "order": 2,
    },
    {
        "layer": 3,
        "name": "dangerous_flora",
        "label": "Dangerous Flora",
        "description": "Carnivorous, toxic, or magical plants",
        "order": 3,
    },
    {
        "layer": 3,
        "name": "common_beasts",
        "label": "Common Beasts",
        "description": "Mundane animals, livestock, pests",
        "order": 4,
    },
    {
        "layer": 3,
        "name": "ecological_tension",
        "label": "Ecological Tension",
        "description": "What's out of balance? Overpopulation? Extinction?",
        "order": 5,
    },
    {
        "layer": 3,
        "name": "harvestables",
        "label": "Harvestables Table",
        "description": "What can heroes gather and sell? Include Draw Steel harvest tests.",
        "order": 6,
    },
    # -------------------------------------------------------------------------
    # Layer 4: Monsters
    # -------------------------------------------------------------------------
    {
        "layer": 4,
        "name": "apex_predator",
        "label": "Apex Predator",
        "description": "Most dangerous natural predator",
        "order": 1,
    },
    {
        "layer": 4,
        "name": "convergence_born",
        "label": "Convergence-Born",
        "description": "Creatures created or warped by the Convergence",
        "order": 2,
    },
    {
        "layer": 4,
        "name": "invasive_horrors",
        "label": "Invasive Horrors",
        "description": "Things that came from The Between",
        "order": 3,
    },
    {
        "layer": 4,
        "name": "intelligent_threats",
        "label": "Intelligent Threats",
        "description": "Which monsters scheme and plan?",
        "order": 4,
    },
    {
        "layer": 4,
        "name": "threat_hierarchy",
        "label": "Threat Hierarchy",
        "description": "Who fears whom? Territories?",
        "order": 5,
    },
    {
        "layer": 4,
        "name": "monster_lairs",
        "label": "Monster Lairs",
        "description": "Where do major threats nest or dwell?",
        "order": 6,
    },
    # -------------------------------------------------------------------------
    # Layer 5: Peoples
    # -------------------------------------------------------------------------
    {
        "layer": 5,
        "name": "founding_peoples",
        "label": "Founding Peoples",
        "description": "Who was here when it was taken? Use Draw Steel ancestries.",
        "order": 1,
    },
    {
        "layer": 5,
        "name": "survivors_adaptation",
        "label": "Survivors' Adaptation",
        "description": "How did they change post-Convergence?",
        "order": 2,
    },
    {
        "layer": 5,
        "name": "arrived_through_doors",
        "label": "Arrived Through Doors",
        "description": "Who came later? From which Bubbles?",
        "order": 3,
    },
    {
        "layer": 5,
        "name": "cultural_friction",
        "label": "Cultural Friction",
        "description": "How do natives and arrivals coexist?",
        "order": 4,
    },
    {
        "layer": 5,
        "name": "population_centers",
        "label": "Population Centers",
        "description": "Where do people concentrate?",
        "order": 5,
    },
    {
        "layer": 5,
        "name": "ancestry_distribution",
        "label": "Ancestry Distribution",
        "description": "Percentage breakdown by location",
        "order": 6,
    },
    # -------------------------------------------------------------------------
    # Layer 6: Factions
    # -------------------------------------------------------------------------
    {
        "layer": 6,
        "name": "the_authority",
        "label": "The Authority",
        "description": "Who officially rules? Source of legitimacy?",
        "order": 1,
    },
    {
        "layer": 6,
        "name": "the_opposition",
        "label": "The Opposition",
        "description": "Who challenges them? Why?",
        "order": 2,
    },
    {
        "layer": 6,
        "name": "the_merchants",
        "label": "The Merchants",
        "description": "Economic power players",
        "order": 3,
    },
    {
        "layer": 6,
        "name": "the_faithful",
        "label": "The Faithful",
        "description": "Religious organizations",
        "order": 4,
    },
    {
        "layer": 6,
        "name": "the_hidden",
        "label": "The Hidden",
        "description": "Secret societies, cults, criminal networks",
        "order": 5,
    },
    {
        "layer": 6,
        "name": "faction_relationships",
        "label": "Faction Relationship Map",
        "description": "Who allies, opposes, ignores whom?",
        "order": 6,
    },
    # -------------------------------------------------------------------------
    # Layer 7: Issues
    # -------------------------------------------------------------------------
    {
        "layer": 7,
        "name": "bleeding_wound",
        "label": "The Bleeding Wound",
        "description": "Ongoing consequence of the Convergence",
        "order": 1,
    },
    {
        "layer": 7,
        "name": "resource_war",
        "label": "Resource War",
        "description": "What's scarce? Who's fighting over it?",
        "order": 2,
    },
    {
        "layer": 7,
        "name": "faction_flashpoint",
        "label": "Faction Flashpoint",
        "description": "Imminent conflict between factions",
        "order": 3,
    },
    {
        "layer": 7,
        "name": "external_pressure",
        "label": "External Pressure",
        "description": "Threats from outside this Bubble",
        "order": 4,
    },
    {
        "layer": 7,
        "name": "cultural_crisis",
        "label": "Cultural Crisis",
        "description": "Identity struggle, generational divide",
        "order": 5,
    },
    {
        "layer": 7,
        "name": "ticking_clock",
        "label": "The Ticking Clock",
        "description": "What gets worse if heroes do nothing? Include timeline.",
        "order": 6,
    },
]

# Layer names for UI
LAYER_NAMES: dict[int, str] = {
    1: "Identity",
    2: "Terrain & Geography",
    3: "Fauna & Flora",
    4: "Monsters & Threats",
    5: "Ancestries & Peoples",
    6: "Factions & Power",
    7: "Issues & Conflicts",
}

# =============================================================================
# Door Fields
# =============================================================================

# Base identity fields for all doors
DOOR_IDENTITY_FIELDS: list[FieldSchema] = [
    {
        "name": "door_name",
        "label": "Door Name",
        "description": "What is this door called?",
        "order": 1,
    },
    {
        "name": "physical_form",
        "label": "Physical Form",
        "description": "Arch, cave, mirror, portal, etc.",
        "order": 2,
    },
    {
        "name": "location",
        "label": "Location",
        "description": "Where is this door located in the Bubble?",
        "order": 3,
    },
    {
        "name": "discovery",
        "label": "Discovery",
        "description": "How and when was it found?",
        "order": 4,
    },
]

# Additional fields for open doors
DOOR_OPEN_FIELDS: list[FieldSchema] = [
    {
        "name": "connected_summary",
        "label": "Connected World Summary",
        "description": "Auto-generated digest of connected Bubble",
        "order": 5,
    },
    {
        "name": "relation_history",
        "label": "Relation History",
        "description": "How did current relations develop?",
        "order": 6,
    },
    {
        "name": "exports",
        "label": "Exports (This → Other)",
        "description": "What flows from this Bubble through this door?",
        "order": 7,
    },
    {
        "name": "imports",
        "label": "Imports (Other → This)",
        "description": "What comes into this Bubble through this door?",
        "order": 8,
    },
    {
        "name": "trade_balance",
        "label": "Trade Balance",
        "description": "Is trade balanced, or does one side benefit more?",
        "order": 9,
    },
    {
        "name": "traffic_level",
        "label": "Traffic Level",
        "description": "How much movement through this door? Daily/weekly/rare?",
        "order": 10,
    },
    {
        "name": "controller",
        "label": "Controller",
        "description": "Who controls access?",
        "order": 11,
    },
    {
        "name": "active_accords",
        "label": "Active Accords",
        "description": "Treaties, agreements, joint efforts",
        "order": 12,
    },
    {
        "name": "active_tensions",
        "label": "Active Tensions",
        "description": "Conflicts, grievances, flash points",
        "order": 13,
    },
    {
        "name": "recent_incidents",
        "label": "Recent Incidents",
        "description": "Notable events at this door recently",
        "order": 14,
    },
    {
        "name": "cross_border_npcs",
        "label": "Key Cross-Border NPCs",
        "description": "Important people who work both sides",
        "order": 15,
    },
    {
        "name": "adventure_hooks",
        "label": "Adventure Hooks",
        "description": "Story opportunities related to this door",
        "order": 16,
    },
]

# Additional fields for sealed doors
DOOR_SEALED_FIELDS: list[FieldSchema] = [
    {
        "name": "sealed_since",
        "label": "Sealed Since",
        "description": "When was this door sealed?",
        "order": 5,
    },
    {
        "name": "sealed_by",
        "label": "Sealed By",
        "description": "Who sealed it?",
        "order": 6,
    },
    {
        "name": "seal_method",
        "label": "Seal Method",
        "description": "How is it sealed? Magic? Physical barrier?",
        "order": 7,
    },
    {
        "name": "whats_known",
        "label": "What's Known",
        "description": "What do people remember or believe about what's on the other side?",
        "order": 8,
    },
    {
        "name": "who_wants_open",
        "label": "Who Wants It Open",
        "description": "Who wants to unseal it and why?",
        "order": 9,
    },
    {
        "name": "adventure_hooks",
        "label": "Adventure Hooks",
        "description": "Story opportunities related to this sealed door",
        "order": 10,
    },
]

# Additional fields for unknown doors
DOOR_UNKNOWN_FIELDS: list[FieldSchema] = [
    {
        "name": "evidence",
        "label": "Evidence",
        "description": "What suggests this door exists?",
        "order": 5,
    },
    {
        "name": "location_theories",
        "label": "Location Theories",
        "description": "Where might it be?",
        "order": 6,
    },
    {
        "name": "whos_searching",
        "label": "Who's Searching",
        "description": "Who is looking for this door?",
        "order": 7,
    },
    {
        "name": "what_they_hope",
        "label": "What They Hope to Find",
        "description": "Why do they want to find it?",
        "order": 8,
    },
    {
        "name": "adventure_hooks",
        "label": "Adventure Hooks",
        "description": "Story opportunities related to searching for this door",
        "order": 9,
    },
]

# =============================================================================
# Faction Fields
# =============================================================================

FACTION_FIELDS: list[FieldSchema] = [
    {
        "name": "concept",
        "label": "Concept",
        "description": "Core identity and purpose of this faction",
        "order": 1,
    },
    {
        "name": "goals",
        "label": "Goals",
        "description": "What does this faction want to achieve?",
        "order": 2,
    },
    {
        "name": "resources",
        "label": "Resources",
        "description": "What does this faction control? Money, people, knowledge, territory?",
        "order": 3,
    },
    {
        "name": "weaknesses",
        "label": "Weaknesses",
        "description": "Vulnerabilities and limitations",
        "order": 4,
    },
    {
        "name": "renown_tiers",
        "label": "Renown Tiers",
        "description": "Benefits for faction reputation levels",
        "order": 5,
    },
]

# =============================================================================
# POI Fields
# =============================================================================

POI_FIELDS: list[FieldSchema] = [
    {
        "name": "poi_type",
        "label": "POI Type",
        "description": "Settlement, Ruin, Lair, Landmark, Dungeon, or Door Site",
        "order": 1,
    },
    {
        "name": "poi_name",
        "label": "Name",
        "description": "What is this place called?",
        "order": 2,
    },
    {
        "name": "location",
        "label": "Location",
        "description": "Where is it in the Bubble?",
        "order": 3,
    },
    {
        "name": "description",
        "label": "Description",
        "description": "2-3 paragraph vivid description of this place",
        "order": 4,
    },
    {
        "name": "faction_presence",
        "label": "Faction Presence",
        "description": "Which factions have influence here?",
        "order": 5,
    },
    {
        "name": "current_issue",
        "label": "Current Issue",
        "description": "Which Bubble conflict manifests here?",
        "order": 6,
    },
    {
        "name": "secrets",
        "label": "Secrets",
        "description": "1-3 hidden truths about this location",
        "order": 7,
    },
    {
        "name": "hooks",
        "label": "Adventure Hooks",
        "description": "Story opportunities at this location",
        "order": 8,
    },
    {
        "name": "encounter_table",
        "label": "Encounter Table",
        "description": "2d6 encounter table for this location",
        "order": 9,
    },
]

# =============================================================================
# NPC Fields
# =============================================================================

NPC_FIELDS: list[FieldSchema] = [
    {
        "name": "concept",
        "label": "Concept",
        "description": "Role and basic identity",
        "order": 1,
    },
    {
        "name": "npc_name",
        "label": "Name",
        "description": "Character's name",
        "order": 2,
    },
    {
        "name": "ancestry_background",
        "label": "Ancestry & Background",
        "description": "Draw Steel ancestry plus personal history",
        "order": 3,
    },
    {
        "name": "appearance",
        "label": "Appearance",
        "description": "Physical description",
        "order": 4,
    },
    {
        "name": "personality",
        "label": "Personality",
        "description": "2-3 traits plus 1 flaw",
        "order": 5,
    },
    {
        "name": "motivation",
        "label": "Motivation",
        "description": "What drives this character?",
        "order": 6,
    },
    {
        "name": "secret",
        "label": "Secret",
        "description": "Something hidden about this character",
        "order": 7,
    },
    {
        "name": "relationships",
        "label": "Relationships",
        "description": "Connections to other NPCs and factions",
        "order": 8,
    },
    {
        "name": "combat_stats",
        "label": "Combat Stats (Draw Steel)",
        "description": "Full Draw Steel stat block if combatant",
        "order": 9,
    },
    {
        "name": "negotiation_stats",
        "label": "Negotiation Stats",
        "description": "Draw Steel negotiation profile",
        "order": 10,
    },
]


# =============================================================================
# Helper Functions
# =============================================================================


def get_field_sequence(entity_type: str, door_status: str = "open") -> list[str]:
    """
    Get the ordered list of field names for an entity type.

    Args:
        entity_type: One of "lore_spine", "bubble", "door", "faction", "poi", "npc"
        door_status: For doors, one of "open", "sealed", "unknown"

    Returns:
        List of field names in generation order
    """
    if entity_type == "lore_spine":
        return [f["name"] for f in LORE_SPINE_FIELDS]
    elif entity_type == "bubble":
        return [f["name"] for f in BUBBLE_FIELDS]
    elif entity_type == "door":
        base = [f["name"] for f in DOOR_IDENTITY_FIELDS]
        if door_status == "open":
            base.extend([f["name"] for f in DOOR_OPEN_FIELDS])
        elif door_status == "sealed":
            base.extend([f["name"] for f in DOOR_SEALED_FIELDS])
        elif door_status == "unknown":
            base.extend([f["name"] for f in DOOR_UNKNOWN_FIELDS])
        return base
    elif entity_type == "faction":
        return [f["name"] for f in FACTION_FIELDS]
    elif entity_type == "poi":
        return [f["name"] for f in POI_FIELDS]
    elif entity_type == "npc":
        return [f["name"] for f in NPC_FIELDS]
    else:
        raise ValueError(f"Unknown entity type: {entity_type}")


def get_field_schema(entity_type: str, field_name: str, door_status: str = "open") -> FieldSchema | None:
    """
    Get the schema for a specific field.

    Args:
        entity_type: One of "lore_spine", "bubble", "door", "faction", "poi", "npc"
        field_name: The field name to look up
        door_status: For doors, one of "open", "sealed", "unknown"

    Returns:
        FieldSchema or None if not found
    """
    fields = get_fields_for_entity(entity_type, door_status)
    for field in fields:
        if field["name"] == field_name:
            return field
    return None


def get_fields_for_entity(entity_type: str, door_status: str = "open") -> list[FieldSchema]:
    """
    Get all field schemas for an entity type.

    Args:
        entity_type: One of "lore_spine", "bubble", "door", "faction", "poi", "npc"
        door_status: For doors, one of "open", "sealed", "unknown"

    Returns:
        List of FieldSchema dictionaries
    """
    if entity_type == "lore_spine":
        return LORE_SPINE_FIELDS
    elif entity_type == "bubble":
        return BUBBLE_FIELDS
    elif entity_type == "door":
        base = list(DOOR_IDENTITY_FIELDS)
        if door_status == "open":
            base.extend(DOOR_OPEN_FIELDS)
        elif door_status == "sealed":
            base.extend(DOOR_SEALED_FIELDS)
        elif door_status == "unknown":
            base.extend(DOOR_UNKNOWN_FIELDS)
        return base
    elif entity_type == "faction":
        return FACTION_FIELDS
    elif entity_type == "poi":
        return POI_FIELDS
    elif entity_type == "npc":
        return NPC_FIELDS
    else:
        raise ValueError(f"Unknown entity type: {entity_type}")


def get_bubble_fields_by_layer(layer: int) -> list[FieldSchema]:
    """
    Get bubble fields for a specific layer.

    Args:
        layer: Layer number (1-7)

    Returns:
        List of FieldSchema for that layer
    """
    return [f for f in BUBBLE_FIELDS if f.get("layer") == layer]
