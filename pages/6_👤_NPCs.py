"""
NPCs page - Create and edit Non-Player Characters.
"""

import streamlit as st

from models.database import init_db
from services.campaign_service import CampaignService
from services.field_service import FieldService
from services.generation_service import GenerationService
from services.context_builder import ContextBuilder
from schemas.field_schemas import NPC_FIELDS
from components.field_editor import field_editor, field_progress_bar
from components.export_controls import export_section
from components.image_generator import entity_image_section
from services.export_service import ExportService
from services.image_generation_service import ImageGenerationService
from prompts.npc_prompts import get_npc_prompt, get_npc_system_prompt
from utils.formatters import extract_bubble_name


# Initialize database
if "db_initialized" not in st.session_state:
    init_db()
    st.session_state.db_initialized = True


st.set_page_config(
    page_title="NPCs - Bubble Worlds",
    page_icon="👤",
    layout="wide",
)

# Check for active campaign
if "current_campaign_id" not in st.session_state:
    st.error("No campaign selected. Please select a campaign first.")
    if st.button("Go to Home"):
        st.switch_page("pages/1_🏠_Home.py")
    st.stop()

campaign_id = st.session_state["current_campaign_id"]
campaign_name = st.session_state.get("current_campaign_name", "Unknown")

# Initialize services
campaign_service = CampaignService()
field_service = FieldService()
gen_service = GenerationService()
context_builder = ContextBuilder()
image_service = ImageGenerationService()

# Get campaign and lore spine
campaign = campaign_service.get_campaign(campaign_id)
if not campaign:
    st.error("Campaign not found.")
    st.stop()

lore_spine = campaign_service.get_lore_spine(campaign_id)
lore_spine_context = {}
if lore_spine:
    lore_spine_context = {f.field_name: f.content for f in lore_spine.fields if f.content}

# Get all bubbles
bubbles = campaign_service.get_all_bubbles(campaign_id)

# Page header
st.title(f"👤 NPCs: {campaign_name}")

# Check if we have bubbles
if not bubbles:
    st.warning("You need at least one Bubble to create NPCs.")
    if st.button("Create a Bubble →"):
        st.switch_page("pages/3_🫧_Bubbles.py")
    st.stop()


# Helper functions
def get_bubble_name(bubble) -> str:
    """Get the display name for a bubble."""
    name_field = next(
        (f for f in bubble.fields if f.field_name == "bubble_name" and f.content),
        None
    )
    if name_field:
        return extract_bubble_name(name_field.content)[:30]
    return f"Bubble {bubble.id[:8]}"


def get_bubble_context(bubble) -> dict:
    """Get relevant fields from a bubble for NPC context."""
    return {f.field_name: f.content for f in bubble.fields if f.content}


def get_poi_name(poi) -> str:
    """Get the display name for a POI."""
    name_field = next(
        (f for f in poi.fields if f.field_name == "poi_name" and f.content),
        None
    )
    if name_field:
        return name_field.content.split("\n")[0][:25]
    return f"POI {poi.id[:8]}"


def get_poi_context(poi) -> dict:
    """Get relevant fields from a POI for NPC context."""
    return {f.field_name: f.content for f in poi.fields if f.content}


# Get all NPCs across all bubbles
all_npcs = []
bubble_lookup = {}
poi_lookup = {}

for bubble in bubbles:
    bubble_lookup[bubble.id] = bubble
    npcs = campaign_service.get_bubble_npcs(bubble.id)
    all_npcs.extend(npcs)

    # Also get POIs for association
    pois = campaign_service.get_bubble_pois(bubble.id)
    for poi in pois:
        poi_lookup[poi.id] = poi

bubble_names = {b.id: get_bubble_name(b) for b in bubbles}

# Sidebar: NPC list and creation
with st.sidebar:
    st.markdown(f"**Campaign:** {campaign_name}")
    st.markdown("---")

    st.subheader("Your NPCs")

    if all_npcs:
        # Group NPCs by bubble
        for bubble in bubbles:
            bubble_npcs = [n for n in all_npcs if n.bubble_id == bubble.id]
            if bubble_npcs:
                st.caption(f"👤 {get_bubble_name(bubble)}")
                for npc in bubble_npcs:
                    # Get NPC name
                    name_field = next(
                        (f for f in npc.fields if f.field_name == "npc_name" and f.content),
                        None
                    )
                    npc_label = name_field.content.split("\n")[0][:25] if name_field else f"NPC {npc.id[:8]}"

                    col1, col2 = st.columns([4, 1])
                    with col1:
                        if st.button(
                            f"👤 {npc_label}",
                            key=f"select_npc_{npc.id}",
                            use_container_width=True,
                        ):
                            st.session_state["current_npc_id"] = npc.id
                            st.rerun()

                    with col2:
                        completed = sum(1 for f in npc.fields if f.content)
                        st.caption(f"{completed}")
    else:
        st.info("No NPCs yet. Create one below!")

    st.markdown("---")

    # Create new NPC
    st.subheader("Create NPC")

    bubble_options = [f"{get_bubble_name(b)} ({b.id[:8]})" for b in bubbles]
    bubble_selection = st.selectbox(
        "In Bubble",
        options=bubble_options,
        key="new_npc_bubble",
    )

    # Get selected bubble ID
    bubble_idx = bubble_options.index(bubble_selection) if bubble_selection else 0
    selected_bubble_id = bubbles[bubble_idx].id if bubbles else None

    # Optional POI association
    selected_poi_id = None
    if selected_bubble_id:
        bubble_pois = campaign_service.get_bubble_pois(selected_bubble_id)
        if bubble_pois:
            poi_options = ["(No POI association)"] + [f"{get_poi_name(p)} ({p.id[:8]})" for p in bubble_pois]
            poi_selection = st.selectbox(
                "Associate with POI (optional)",
                options=poi_options,
                key="new_npc_poi",
            )
            if poi_selection != "(No POI association)":
                poi_idx = poi_options.index(poi_selection) - 1  # -1 for the "no POI" option
                selected_poi_id = bubble_pois[poi_idx].id

    if st.button("➕ New NPC", use_container_width=True, disabled=not selected_bubble_id):
        new_npc = campaign_service.create_npc(selected_bubble_id, poi_id=selected_poi_id)
        st.session_state["current_npc_id"] = new_npc.id
        st.success("Created new NPC!")
        st.rerun()


# Main content area
if "current_npc_id" not in st.session_state:
    if all_npcs:
        st.session_state["current_npc_id"] = all_npcs[0].id
    else:
        st.info("👈 Create an NPC to get started!")
        st.stop()

# Get current NPC
current_npc = campaign_service.get_npc(st.session_state["current_npc_id"])
if not current_npc:
    st.error("NPC not found.")
    del st.session_state["current_npc_id"]
    st.rerun()

# Get parent bubble and optional POI
parent_bubble = bubble_lookup.get(current_npc.bubble_id)
bubble_context = get_bubble_context(parent_bubble) if parent_bubble else {}

# Check for POI association
poi_context = {}
associated_poi = None
if current_npc.poi_id:
    associated_poi = poi_lookup.get(current_npc.poi_id)
    if associated_poi:
        poi_context = get_poi_context(associated_poi)

# NPC header
header_cols = st.columns([5, 1, 1])
with header_cols[0]:
    name_field = next(
        (f for f in current_npc.fields if f.field_name == "npc_name" and f.content),
        None
    )
    npc_display_name = name_field.content.split("\n")[0][:50] if name_field else f"NPC {current_npc.id[:8]}"
    st.subheader(f"Editing: {npc_display_name}")

    location_info = []
    if parent_bubble:
        location_info.append(f"In: {get_bubble_name(parent_bubble)}")
    if associated_poi:
        location_info.append(f"At: {get_poi_name(associated_poi)}")
    if location_info:
        st.caption(" | ".join(location_info))

with header_cols[1]:
    pass  # Spacer

with header_cols[2]:
    if st.button("🗑️ Delete", key="delete_npc", help="Delete this NPC"):
        st.session_state["confirm_delete_npc"] = current_npc.id

# Delete confirmation
if st.session_state.get("confirm_delete_npc") == current_npc.id:
    st.warning("⚠️ Delete this NPC?")
    del_cols = st.columns(2)
    with del_cols[0]:
        if st.button("Yes, Delete", type="primary", use_container_width=True):
            campaign_service.delete_npc(current_npc.id)
            del st.session_state["current_npc_id"]
            del st.session_state["confirm_delete_npc"]
            st.rerun()
    with del_cols[1]:
        if st.button("Cancel", use_container_width=True):
            del st.session_state["confirm_delete_npc"]
            st.rerun()


# Image generation section
def on_generate_npc_image():
    """Trigger NPC image generation."""
    st.session_state["generating_npc_image"] = True


def on_delete_npc_image():
    """Delete current NPC image."""
    if current_npc.image_path:
        image_service.delete_image(current_npc.image_path)
        campaign_service.update_npc_image(current_npc.id, None, None)
        st.rerun()


# Check for pending image generation
if st.session_state.get("generating_npc_image"):
    with st.spinner("Generating NPC portrait..."):
        # Build context from completed fields
        npc_image_context = {
            f.field_name: f.content
            for f in current_npc.fields
            if f.content
        }

        try:
            image_path, prompt = image_service.generate_npc_image(
                npc_id=current_npc.id,
                context=npc_image_context,
                bubble_context=bubble_context,
                poi_context=poi_context if poi_context else None,
            )
            campaign_service.update_npc_image(
                current_npc.id,
                image_path,
                prompt,
            )
            st.success("Portrait generated successfully!")
        except Exception as e:
            st.error(f"Image generation failed: {e}")

    st.session_state["generating_npc_image"] = False
    st.rerun()


# Check if generation should be disabled (need appearance field)
has_appearance = any(
    f.field_name == "appearance" and f.content
    for f in current_npc.fields
)
npc_image_disabled = not has_appearance
npc_image_disabled_reason = "Generate the Appearance field first" if npc_image_disabled else ""

# Display image section
entity_image_section(
    entity_type="npc",
    entity_id=current_npc.id,
    entity_name=npc_display_name,
    image_path=current_npc.image_path,
    image_generated_at=current_npc.image_generated_at.isoformat() if current_npc.image_generated_at else None,
    on_generate=on_generate_npc_image,
    on_delete=on_delete_npc_image,
    generation_disabled=npc_image_disabled,
    disabled_reason=npc_image_disabled_reason,
    key_prefix="npc_",
)

st.markdown("---")

# Get existing fields
existing_fields = {f.field_name: f for f in current_npc.fields}

# Overall progress
completed_count = sum(1 for f in current_npc.fields if f.content)
total_count = len(NPC_FIELDS)
field_progress_bar(completed_count, total_count, "NPC Progress")

st.markdown("---")


# Callbacks
def on_generate(field_name: str, user_input: str | None):
    """Handle field generation."""
    st.session_state[f"generating_npc_{field_name}"] = True
    st.session_state[f"pending_npc_input_{field_name}"] = user_input


def on_lock(field_name: str, locked: bool):
    """Handle field lock toggle."""
    field_service.lock_field("npc", current_npc.id, field_name, locked)
    st.rerun()


def on_edit(field_name: str, new_content: str):
    """Handle content edit."""
    existing = existing_fields.get(field_name)
    field_service.save_field(
        entity_type="npc",
        entity_id=current_npc.id,
        field_name=field_name,
        content=new_content,
        user_input=existing.user_input if existing else None,
        input_mode="full",
    )
    st.rerun()


# Check for pending generation
for field_schema in NPC_FIELDS:
    field_name = field_schema["name"]

    if st.session_state.get(f"generating_npc_{field_name}"):
        user_input = st.session_state.get(f"pending_npc_input_{field_name}")

        with st.spinner(f"Generating {field_schema['label']}..."):
            # Build context
            completed_fields = {
                f.field_name: f.content
                for f in current_npc.fields
                if f.content and f.field_name != field_name
            }

            context = {
                "completed": completed_fields,
                "lore_spine": lore_spine_context,
                "bubble": bubble_context,
                "poi": poi_context,
                "user_seed": user_input,
                "mode": "seed" if user_input else "auto",
            }

            # Get prompt
            prompt = get_npc_prompt(field_name, context)
            system_prompt = get_npc_system_prompt()

            # Generate
            content, error = gen_service.generate_single_field(
                entity_type="npc",
                entity_id=current_npc.id,
                campaign_id=campaign_id,
                field_name=field_name,
                user_input=user_input,
                system_prompt=system_prompt,
            )

            if error:
                st.error(f"Generation failed: {error}")
            else:
                st.success(f"Generated {field_schema['label']}")

        # Clear generation flag
        st.session_state[f"generating_npc_{field_name}"] = False
        st.rerun()


# Tabs for field categories
identity_tab, personality_tab, mechanics_tab = st.tabs(["🎭 Identity", "💭 Personality", "⚔️ Mechanics"])

with identity_tab:
    st.markdown("### Identity & Background")
    identity_fields = ["concept", "npc_name", "ancestry_background", "appearance"]

    for field_name in identity_fields:
        field_schema = next((f for f in NPC_FIELDS if f["name"] == field_name), None)
        if not field_schema:
            continue

        existing = existing_fields.get(field_name)

        # Build context preview
        completed_fields = {
            f.field_name: f.content
            for f in current_npc.fields
            if f.content and f.field_order < field_schema["order"]
        }

        context_preview = context_builder.format_context_preview(
            lore_spine=lore_spine_context,
            upstream={"bubble": bubble_context, "poi": poi_context},
            completed=completed_fields,
        )

        field_editor(
            field_name=field_name,
            field_label=field_schema["label"],
            field_description=field_schema["description"],
            current_content=existing.content if existing else None,
            user_input=existing.user_input if existing else None,
            is_locked=existing.is_locked if existing else False,
            on_generate=on_generate,
            on_lock=on_lock,
            on_edit=on_edit,
            context_preview=context_preview,
            key_prefix="npc_identity_",
        )

with personality_tab:
    st.markdown("### Personality & Relationships")
    personality_fields = ["personality", "motivation", "secret", "relationships"]

    for field_name in personality_fields:
        field_schema = next((f for f in NPC_FIELDS if f["name"] == field_name), None)
        if not field_schema:
            continue

        existing = existing_fields.get(field_name)

        # Build context preview
        completed_fields = {
            f.field_name: f.content
            for f in current_npc.fields
            if f.content and f.field_order < field_schema["order"]
        }

        context_preview = context_builder.format_context_preview(
            lore_spine=lore_spine_context,
            upstream={"bubble": bubble_context, "poi": poi_context},
            completed=completed_fields,
        )

        field_editor(
            field_name=field_name,
            field_label=field_schema["label"],
            field_description=field_schema["description"],
            current_content=existing.content if existing else None,
            user_input=existing.user_input if existing else None,
            is_locked=existing.is_locked if existing else False,
            on_generate=on_generate,
            on_lock=on_lock,
            on_edit=on_edit,
            context_preview=context_preview,
            key_prefix="npc_personality_",
        )

with mechanics_tab:
    st.markdown("### Game Mechanics")
    st.info("⚠️ Full Draw Steel stat blocks will be implemented when samples are provided. For now, these fields generate narrative descriptions.")

    mechanics_fields = ["combat_stats", "negotiation_stats"]

    for field_name in mechanics_fields:
        field_schema = next((f for f in NPC_FIELDS if f["name"] == field_name), None)
        if not field_schema:
            continue

        existing = existing_fields.get(field_name)

        # Build context preview
        completed_fields = {
            f.field_name: f.content
            for f in current_npc.fields
            if f.content and f.field_order < field_schema["order"]
        }

        context_preview = context_builder.format_context_preview(
            lore_spine=lore_spine_context,
            upstream={"bubble": bubble_context, "poi": poi_context},
            completed=completed_fields,
        )

        field_editor(
            field_name=field_name,
            field_label=field_schema["label"],
            field_description=field_schema["description"],
            current_content=existing.content if existing else None,
            user_input=existing.user_input if existing else None,
            is_locked=existing.is_locked if existing else False,
            on_generate=on_generate,
            on_lock=on_lock,
            on_edit=on_edit,
            context_preview=context_preview,
            key_prefix="npc_mechanics_",
        )


# Bulk generation
st.markdown("---")
remaining = [
    f["name"] for f in NPC_FIELDS
    if f["name"] not in existing_fields or not existing_fields[f["name"]].content
]

if remaining:
    if st.button(
        f"🚀 Generate All Remaining ({len(remaining)} fields)",
        use_container_width=True,
    ):
        progress_bar = st.progress(0)
        status_text = st.empty()

        for i, field_name in enumerate(remaining):
            field_schema = next(f for f in NPC_FIELDS if f["name"] == field_name)

            status_text.text(f"Generating {field_schema['label']}...")
            progress_bar.progress((i + 1) / len(remaining))

            # Build context
            completed_fields = field_service.get_completed_fields("npc", current_npc.id)

            context = {
                "completed": completed_fields,
                "lore_spine": lore_spine_context,
                "bubble": bubble_context,
                "poi": poi_context,
                "user_seed": None,
                "mode": "auto",
            }

            prompt = get_npc_prompt(field_name, context)
            system_prompt = get_npc_system_prompt()

            content, error = gen_service.generate_single_field(
                entity_type="npc",
                entity_id=current_npc.id,
                campaign_id=campaign_id,
                field_name=field_name,
                system_prompt=system_prompt,
            )

            if error:
                st.warning(f"Failed: {field_schema['label']}: {error}")

        status_text.text("Complete!")
        st.success("All fields generated!")
        st.rerun()
else:
    st.success("✅ NPC complete! All fields generated.")


# Export section
st.markdown("---")

# Get associated names for connected resources
bubble_name_for_export = get_bubble_name(parent_bubble) if parent_bubble else "Unknown Bubble"
poi_name_for_export = get_poi_name(associated_poi) if associated_poi else None

# For now, faction support isn't implemented, so pass None
faction_name_for_export = None

# Generate markdown content
export_service = ExportService()
markdown_content = export_service.export_npc_markdown(
    npc=current_npc,
    bubble_name=bubble_name_for_export,
    poi_name=poi_name_for_export,
    faction_name=faction_name_for_export,
)

export_section(
    entity_type="NPC",
    entity_name=npc_display_name,
    markdown_content=markdown_content,
    key_prefix="npc_export",
)


# Navigation
st.markdown("---")
nav_cols = st.columns(2)
with nav_cols[0]:
    if st.button("← Back to POIs", use_container_width=True):
        st.switch_page("pages/5_📍_POIs.py")
with nav_cols[1]:
    st.info("🎉 Vertical slice complete! More features coming soon.")
