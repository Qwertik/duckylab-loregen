"""
POIs page - Create and edit Points of Interest.
"""

import streamlit as st

from models.database import init_db
from services.campaign_service import CampaignService
from services.field_service import FieldService
from services.generation_service import GenerationService
from services.context_builder import ContextBuilder
from schemas.field_schemas import POI_FIELDS
from components.field_editor import field_editor, field_progress_bar
from components.export_controls import export_section
from components.image_generator import entity_image_section
from services.export_service import ExportService
from services.image_generation_service import ImageGenerationService
from prompts.poi_prompts import get_poi_prompt, get_poi_system_prompt
from utils.formatters import extract_bubble_name, extract_poi_name


# Initialize database
if "db_initialized" not in st.session_state:
    init_db()
    st.session_state.db_initialized = True


st.set_page_config(
    page_title="POIs - Bubble Worlds",
    page_icon="📍",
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
st.title(f"📍 POIs: {campaign_name}")

# Check if we have bubbles
if not bubbles:
    st.warning("You need at least one Bubble to create POIs.")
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
    """Get relevant fields from a bubble for POI context."""
    return {f.field_name: f.content for f in bubble.fields if f.content}


# Get all POIs across all bubbles
all_pois = []
bubble_lookup = {}
for bubble in bubbles:
    bubble_lookup[bubble.id] = bubble
    pois = campaign_service.get_bubble_pois(bubble.id)
    all_pois.extend(pois)

bubble_names = {b.id: get_bubble_name(b) for b in bubbles}

# Sidebar: POI list and creation
with st.sidebar:
    st.markdown(f"**Campaign:** {campaign_name}")
    st.markdown("---")

    st.subheader("Your POIs")

    if all_pois:
        # Group POIs by bubble
        for bubble in bubbles:
            bubble_pois = [p for p in all_pois if p.bubble_id == bubble.id]
            if bubble_pois:
                st.caption(f"📍 {get_bubble_name(bubble)}")
                for poi in bubble_pois:
                    # Get POI name
                    name_field = next(
                        (f for f in poi.fields if f.field_name == "poi_name" and f.content),
                        None
                    )
                    poi_label = extract_poi_name(name_field.content)[:25] if name_field else f"POI {poi.id[:8]}"

                    # Get POI type
                    type_field = next(
                        (f for f in poi.fields if f.field_name == "poi_type" and f.content),
                        None
                    )
                    type_icon = "📍"
                    if type_field:
                        type_lower = type_field.content.lower()
                        if "settlement" in type_lower:
                            type_icon = "🏘️"
                        elif "dungeon" in type_lower or "ruin" in type_lower:
                            type_icon = "🏚️"
                        elif "landmark" in type_lower:
                            type_icon = "🗿"

                    col1, col2 = st.columns([4, 1])
                    with col1:
                        if st.button(
                            f"{type_icon} {poi_label}",
                            key=f"select_poi_{poi.id}",
                            use_container_width=True,
                        ):
                            st.session_state["current_poi_id"] = poi.id
                            st.rerun()

                    with col2:
                        completed = sum(1 for f in poi.fields if f.content)
                        st.caption(f"{completed}")
    else:
        st.info("No POIs yet. Create one below!")

    st.markdown("---")

    # Create new POI
    st.subheader("Create POI")

    bubble_options = [f"{get_bubble_name(b)} ({b.id[:8]})" for b in bubbles]
    bubble_selection = st.selectbox(
        "In Bubble",
        options=bubble_options,
        key="new_poi_bubble",
    )

    # Get selected bubble ID
    bubble_idx = bubble_options.index(bubble_selection) if bubble_selection else 0
    selected_bubble_id = bubbles[bubble_idx].id if bubbles else None

    if st.button("➕ New POI", use_container_width=True, disabled=not selected_bubble_id):
        new_poi = campaign_service.create_poi(selected_bubble_id)
        st.session_state["current_poi_id"] = new_poi.id
        st.success("Created new POI!")
        st.rerun()


# Main content area
if "current_poi_id" not in st.session_state:
    if all_pois:
        st.session_state["current_poi_id"] = all_pois[0].id
    else:
        st.info("👈 Create a POI to get started!")
        st.stop()

# Get current POI
current_poi = campaign_service.get_poi(st.session_state["current_poi_id"])
if not current_poi:
    st.error("POI not found.")
    del st.session_state["current_poi_id"]
    st.rerun()

# Get parent bubble
parent_bubble = bubble_lookup.get(current_poi.bubble_id)
bubble_context = get_bubble_context(parent_bubble) if parent_bubble else {}

# POI header
header_cols = st.columns([5, 1, 1])
with header_cols[0]:
    name_field = next(
        (f for f in current_poi.fields if f.field_name == "poi_name" and f.content),
        None
    )
    poi_display_name = extract_poi_name(name_field.content) if name_field else f"POI {current_poi.id[:8]}"
    st.subheader(f"Editing: {poi_display_name}")

    if parent_bubble:
        st.caption(f"In: {get_bubble_name(parent_bubble)}")

with header_cols[1]:
    pass  # Spacer

with header_cols[2]:
    if st.button("🗑️ Delete", key="delete_poi", help="Delete this POI"):
        st.session_state["confirm_delete_poi"] = current_poi.id

# Delete confirmation
if st.session_state.get("confirm_delete_poi") == current_poi.id:
    st.warning("⚠️ Delete this POI?")
    del_cols = st.columns(2)
    with del_cols[0]:
        if st.button("Yes, Delete", type="primary", use_container_width=True):
            campaign_service.delete_poi(current_poi.id)
            del st.session_state["current_poi_id"]
            del st.session_state["confirm_delete_poi"]
            st.rerun()
    with del_cols[1]:
        if st.button("Cancel", use_container_width=True):
            del st.session_state["confirm_delete_poi"]
            st.rerun()


# Image generation section
def on_generate_poi_image():
    """Trigger POI image generation."""
    st.session_state["generating_poi_image"] = True


def on_delete_poi_image():
    """Delete current POI image."""
    if current_poi.image_path:
        image_service.delete_image(current_poi.image_path)
        campaign_service.update_poi_image(current_poi.id, None, None)
        st.rerun()


# Check for pending image generation
if st.session_state.get("generating_poi_image"):
    with st.spinner("Generating POI image..."):
        # Build context from completed fields
        poi_image_context = {
            f.field_name: f.content
            for f in current_poi.fields
            if f.content
        }

        try:
            image_path, prompt = image_service.generate_poi_image(
                poi_id=current_poi.id,
                context=poi_image_context,
                bubble_context=bubble_context,
            )
            campaign_service.update_poi_image(
                current_poi.id,
                image_path,
                prompt,
            )
            st.success("Image generated successfully!")
        except Exception as e:
            st.error(f"Image generation failed: {e}")

    st.session_state["generating_poi_image"] = False
    st.rerun()


# Check if generation should be disabled (need description field)
has_description = any(
    f.field_name == "description" and f.content
    for f in current_poi.fields
)
poi_image_disabled = not has_description
poi_image_disabled_reason = "Generate the Description field first" if poi_image_disabled else ""

# Display image section
entity_image_section(
    entity_type="poi",
    entity_id=current_poi.id,
    entity_name=poi_display_name,
    image_path=current_poi.image_path,
    image_generated_at=current_poi.image_generated_at.isoformat() if current_poi.image_generated_at else None,
    on_generate=on_generate_poi_image,
    on_delete=on_delete_poi_image,
    generation_disabled=poi_image_disabled,
    disabled_reason=poi_image_disabled_reason,
    key_prefix="poi_",
)

st.markdown("---")

# Get existing fields
existing_fields = {f.field_name: f for f in current_poi.fields}

# Overall progress
completed_count = sum(1 for f in current_poi.fields if f.content)
total_count = len(POI_FIELDS)
field_progress_bar(completed_count, total_count, "POI Progress")

st.markdown("---")


# Callbacks
def on_generate(field_name: str, user_input: str | None):
    """Handle field generation."""
    st.session_state[f"generating_poi_{field_name}"] = True
    st.session_state[f"pending_poi_input_{field_name}"] = user_input


def on_lock(field_name: str, locked: bool):
    """Handle field lock toggle."""
    field_service.lock_field("poi", current_poi.id, field_name, locked)
    st.rerun()


def on_edit(field_name: str, new_content: str):
    """Handle content edit."""
    existing = existing_fields.get(field_name)
    field_service.save_field(
        entity_type="poi",
        entity_id=current_poi.id,
        field_name=field_name,
        content=new_content,
        user_input=existing.user_input if existing else None,
        input_mode="full",
    )
    st.rerun()


# Check for pending generation
for field_schema in POI_FIELDS:
    field_name = field_schema["name"]

    if st.session_state.get(f"generating_poi_{field_name}"):
        user_input = st.session_state.get(f"pending_poi_input_{field_name}")

        with st.spinner(f"Generating {field_schema['label']}..."):
            # Build context
            completed_fields = {
                f.field_name: f.content
                for f in current_poi.fields
                if f.content and f.field_name != field_name
            }

            context = {
                "completed": completed_fields,
                "lore_spine": lore_spine_context,
                "bubble": bubble_context,
                "user_seed": user_input,
                "mode": "seed" if user_input else "auto",
            }

            # Get prompt
            prompt = get_poi_prompt(field_name, context)
            system_prompt = get_poi_system_prompt()

            # Generate
            content, error = gen_service.generate_single_field(
                entity_type="poi",
                entity_id=current_poi.id,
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
        st.session_state[f"generating_poi_{field_name}"] = False
        st.rerun()


# Render field editors
for field_schema in POI_FIELDS:
    field_name = field_schema["name"]
    existing = existing_fields.get(field_name)

    # Build context preview
    completed_fields = {
        f.field_name: f.content
        for f in current_poi.fields
        if f.content and f.field_order < field_schema["order"]
    }

    context_preview = context_builder.format_context_preview(
        lore_spine=lore_spine_context,
        upstream={"bubble": bubble_context},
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
        key_prefix="poi_",
    )


# Bulk generation
st.markdown("---")
remaining = [
    f["name"] for f in POI_FIELDS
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
            field_schema = next(f for f in POI_FIELDS if f["name"] == field_name)

            status_text.text(f"Generating {field_schema['label']}...")
            progress_bar.progress((i + 1) / len(remaining))

            # Build context
            completed_fields = field_service.get_completed_fields("poi", current_poi.id)

            context = {
                "completed": completed_fields,
                "lore_spine": lore_spine_context,
                "bubble": bubble_context,
                "user_seed": None,
                "mode": "auto",
            }

            prompt = get_poi_prompt(field_name, context)
            system_prompt = get_poi_system_prompt()

            content, error = gen_service.generate_single_field(
                entity_type="poi",
                entity_id=current_poi.id,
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
    st.success("✅ POI complete! All fields generated.")


# Export section
st.markdown("---")

# Get associated NPCs for connected resources
poi_npcs = campaign_service.get_poi_npcs(current_poi.id) if hasattr(campaign_service, 'get_poi_npcs') else []
npc_names = []
for npc in poi_npcs:
    npc_name_field = next(
        (f for f in npc.fields if f.field_name == "npc_name" and f.content),
        None
    )
    npc_name = npc_name_field.content.split("\n")[0][:50] if npc_name_field else f"NPC {npc.id[:8]}"
    npc_names.append(npc_name)

# Get parent bubble name
bubble_name_for_export = get_bubble_name(parent_bubble) if parent_bubble else "Unknown Bubble"

# Generate markdown content
export_service = ExportService()
markdown_content = export_service.export_poi_markdown(
    poi=current_poi,
    bubble_name=bubble_name_for_export,
    npc_names=npc_names,
)

export_section(
    entity_type="POI",
    entity_name=poi_display_name,
    markdown_content=markdown_content,
    key_prefix="poi_export",
)


# Navigation
st.markdown("---")
nav_cols = st.columns(2)
with nav_cols[0]:
    if st.button("← Back to Doors", use_container_width=True):
        st.switch_page("pages/4_🚪_Doors.py")
with nav_cols[1]:
    if st.button("Continue to NPCs →", use_container_width=True):
        st.switch_page("pages/6_👤_NPCs.py")
