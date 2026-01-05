"""
Image generation and display component for entity images.
"""

import streamlit as st
from pathlib import Path
from typing import Callable, Optional

from config import PROJECT_ROOT


def entity_image_section(
    entity_type: str,
    entity_id: str,
    entity_name: str,
    image_path: Optional[str],
    image_generated_at: Optional[str],
    on_generate: Callable[[], None],
    on_delete: Callable[[], None],
    generation_disabled: bool = False,
    disabled_reason: str = "",
    key_prefix: str = "",
) -> None:
    """
    Render the image display and generation section for an entity.

    Args:
        entity_type: "bubble", "poi", or "npc"
        entity_id: The entity's ID
        entity_name: Display name for the entity
        image_path: Current image path (relative) or None
        image_generated_at: ISO timestamp string of last generation or None
        on_generate: Callback to trigger image generation
        on_delete: Callback to delete current image
        generation_disabled: Whether generation is currently disabled
        disabled_reason: Reason for disabled state (shown as tooltip)
        key_prefix: Prefix for widget keys to ensure uniqueness
    """
    key_base = f"{key_prefix}image_{entity_id[:8]}"

    # Image type descriptions
    type_descriptions = {
        "bubble": "Scenic landscape of this realm",
        "poi": "Background image of this location",
        "npc": "Waist-up portrait of this character",
    }

    # Icons for entity types
    type_icons = {
        "bubble": "🏞️",
        "poi": "🖼️",
        "npc": "👤",
    }

    icon = type_icons.get(entity_type, "🖼️")
    description = type_descriptions.get(entity_type, "Entity image")

    with st.container(border=True):
        # Header row
        col_title, col_info = st.columns([3, 1])
        with col_title:
            st.markdown(f"**{icon} {entity_type.upper()} Image**")
        with col_info:
            if image_generated_at:
                # Parse and format timestamp
                try:
                    from datetime import datetime
                    dt = datetime.fromisoformat(image_generated_at.replace("Z", "+00:00"))
                    st.caption(f"Generated: {dt.strftime('%b %d, %H:%M')}")
                except Exception:
                    st.caption(f"Generated: {image_generated_at[:10]}")

        st.caption(description)

        if image_path:
            # Display existing image
            full_path = PROJECT_ROOT / image_path
            if full_path.exists():
                st.image(str(full_path), use_container_width=True)

                # Action buttons
                col1, col2, col3 = st.columns(3)
                with col1:
                    regen_help = disabled_reason if generation_disabled else "Generate a new image (replaces current)"
                    if st.button(
                        "🔄 Regenerate",
                        key=f"{key_base}_regen",
                        use_container_width=True,
                        disabled=generation_disabled,
                        help=regen_help,
                    ):
                        on_generate()
                        st.rerun()

                with col2:
                    # Download button
                    with open(full_path, "rb") as f:
                        image_bytes = f.read()
                    st.download_button(
                        label="⬇️ Download",
                        data=image_bytes,
                        file_name=full_path.name,
                        mime="image/png",
                        key=f"{key_base}_download",
                        use_container_width=True,
                    )

                with col3:
                    if st.button(
                        "🗑️ Delete",
                        key=f"{key_base}_delete",
                        use_container_width=True,
                        help="Delete this image",
                    ):
                        on_delete()
            else:
                st.warning("Image file not found. Generate a new one.")
                gen_help = disabled_reason if generation_disabled else "Generate an image"
                if st.button(
                    "✨ Generate Image",
                    key=f"{key_base}_gen_missing",
                    use_container_width=True,
                    disabled=generation_disabled,
                    help=gen_help,
                ):
                    on_generate()
                    st.rerun()
        else:
            # No image yet - show placeholder and generate button
            st.info("No image generated yet. Click below to create one.")

            gen_help = disabled_reason if generation_disabled else f"Generate a {entity_type} image using AI"
            if st.button(
                "✨ Generate Image",
                key=f"{key_base}_gen",
                use_container_width=True,
                disabled=generation_disabled,
                help=gen_help,
                type="primary",
            ):
                on_generate()
                st.rerun()

            if generation_disabled and disabled_reason:
                st.caption(f"⚠️ {disabled_reason}")
