"""
Lore Spine page - Campaign-wide lore editor.
"""

import streamlit as st

from models.database import init_db
from services.campaign_service import CampaignService
from services.field_service import FieldService
from services.generation_service import GenerationService
from services.context_builder import ContextBuilder
from schemas.field_schemas import LORE_SPINE_FIELDS
from components.field_editor import field_editor, field_progress_bar
from components.export_controls import export_section
from services.export_service import ExportService
from prompts.lore_spine_prompts import get_lore_spine_prompt, get_lore_spine_system_prompt
from utils.formatters import extract_bubble_name


# Initialize database
if "db_initialized" not in st.session_state:
    init_db()
    st.session_state.db_initialized = True


st.set_page_config(
    page_title="Lore Spine - Bubble Worlds",
    page_icon="📜",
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

# Get campaign and lore spine
campaign = campaign_service.get_campaign(campaign_id)
if not campaign:
    st.error("Campaign not found.")
    st.stop()

spine = campaign_service.get_lore_spine(campaign_id)
if not spine:
    st.error("Lore spine not found.")
    st.stop()

# Page header
st.title(f"📜 Lore Spine: {campaign_name}")

# Get current field data
existing_fields = {f.field_name: f for f in spine.fields}
completed_count = sum(1 for f in spine.fields if f.content)
total_count = len(LORE_SPINE_FIELDS)

# Progress bar
field_progress_bar(completed_count, total_count, "Lore Spine Progress")

st.markdown("---")

# Callbacks for field editor
def on_generate(field_name: str, user_input: str | None):
    """Handle field generation."""
    st.session_state[f"generating_{field_name}"] = True
    st.session_state[f"pending_input_{field_name}"] = user_input
    st.rerun()


def on_lock(field_name: str, locked: bool):
    """Handle field lock toggle."""
    field_service.lock_field("lore_spine", spine.id, field_name, locked)
    st.rerun()


def on_edit(field_name: str, new_content: str):
    """Handle content edit."""
    existing = existing_fields.get(field_name)
    field_service.save_field(
        entity_type="lore_spine",
        entity_id=spine.id,
        field_name=field_name,
        content=new_content,
        user_input=existing.user_input if existing else None,
        input_mode="full",  # Manual edit is always "full"
    )
    st.rerun()


# Check for pending generation
for field_schema in LORE_SPINE_FIELDS:
    field_name = field_schema["name"]

    if st.session_state.get(f"generating_{field_name}"):
        user_input = st.session_state.get(f"pending_input_{field_name}")

        with st.spinner(f"Generating {field_schema['label']}..."):
            # Build context
            completed_fields = {
                f.field_name: f.content
                for f in spine.fields
                if f.content and f.field_name != field_name
            }

            context = {
                "completed": completed_fields,
                "user_seed": user_input,
                "mode": "seed" if user_input else "auto",
            }

            # Get prompt
            prompt = get_lore_spine_prompt(field_name, context)
            system_prompt = get_lore_spine_system_prompt()

            # Generate
            content, error = gen_service.generate_single_field(
                entity_type="lore_spine",
                entity_id=spine.id,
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
        st.session_state[f"generating_{field_name}"] = False
        st.rerun()


# Render field editors
for field_schema in LORE_SPINE_FIELDS:
    field_name = field_schema["name"]
    existing = existing_fields.get(field_name)

    # Build context preview
    completed_fields = {
        f.field_name: f.content
        for f in spine.fields
        if f.content and f.field_order < field_schema["order"]
    }

    context_preview = context_builder.format_context_preview(
        lore_spine={},  # No upstream lore spine for lore spine itself
        upstream={},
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
        context_preview=context_preview if completed_fields else None,
        key_prefix="spine_",
    )


# Bulk generation section
st.markdown("---")

remaining_fields = [
    f["name"] for f in LORE_SPINE_FIELDS
    if f["name"] not in existing_fields or not existing_fields[f["name"]].content
]

if remaining_fields:
    st.subheader("Bulk Generation")

    if st.button(
        f"🚀 Generate All Remaining ({len(remaining_fields)} fields)",
        use_container_width=True,
    ):
        progress_bar = st.progress(0)
        status_text = st.empty()

        for i, field_name in enumerate(remaining_fields):
            field_schema = next(f for f in LORE_SPINE_FIELDS if f["name"] == field_name)

            status_text.text(f"Generating {field_schema['label']}...")
            progress_bar.progress((i + 1) / len(remaining_fields))

            # Build context
            completed_fields = field_service.get_completed_fields("lore_spine", spine.id)

            context = {
                "completed": completed_fields,
                "user_seed": None,
                "mode": "auto",
            }

            prompt = get_lore_spine_prompt(field_name, context)
            system_prompt = get_lore_spine_system_prompt()

            content, error = gen_service.generate_single_field(
                entity_type="lore_spine",
                entity_id=spine.id,
                campaign_id=campaign_id,
                field_name=field_name,
                system_prompt=system_prompt,
            )

            if error:
                st.warning(f"Failed to generate {field_schema['label']}: {error}")

        status_text.text("Generation complete!")
        st.success("All remaining fields generated!")
        st.rerun()

else:
    st.success("✅ Lore Spine complete! All fields have been generated.")
    if st.button("Continue to Bubbles →", use_container_width=True):
        st.switch_page("pages/3_🫧_Bubbles.py")


# Export section
st.markdown("---")

# Get bubble names for connected resources
bubbles = campaign_service.get_all_bubbles(campaign_id)
bubble_names = []
for bubble in bubbles:
    name_field = next(
        (f for f in bubble.fields if f.field_name == "bubble_name" and f.content),
        None
    )
    if name_field:
        bubble_names.append(extract_bubble_name(name_field.content))
    else:
        bubble_names.append(f"Bubble {bubble.id[:8]}")

# Generate markdown content
export_service = ExportService()
markdown_content = export_service.export_lore_spine_markdown(
    lore_spine=spine,
    campaign_name=campaign_name,
    bubble_names=bubble_names,
)

export_section(
    entity_type="Lore Spine",
    entity_name=f"Lore Spine - {campaign_name}",
    markdown_content=markdown_content,
    key_prefix="lore_spine_export",
)


# Sidebar navigation
with st.sidebar:
    st.markdown(f"**Campaign:** {campaign_name}")
    st.markdown(f"**Progress:** {completed_count}/{total_count} fields")

    st.markdown("---")

    st.markdown("### Field Status")
    for field_schema in LORE_SPINE_FIELDS:
        field_name = field_schema["name"]
        existing = existing_fields.get(field_name)

        if existing and existing.content:
            if existing.is_locked:
                st.markdown(f"🔒 {field_schema['label']}")
            else:
                st.markdown(f"✅ {field_schema['label']}")
        else:
            st.markdown(f"⬜ {field_schema['label']}")
