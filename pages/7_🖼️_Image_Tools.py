"""
Image Tools page - Background removal and image utilities.
"""

import io
import streamlit as st
from pathlib import Path
from datetime import datetime
from PIL import Image
from rembg import remove

from config import PROJECT_ROOT


def get_image_bytes(image_path: Path) -> bytes:
    """Read image file as bytes for download."""
    with open(image_path, "rb") as f:
        return f.read()


def pil_to_bytes(image: Image.Image, format: str = "PNG") -> bytes:
    """Convert PIL Image to bytes for download."""
    buffer = io.BytesIO()
    image.save(buffer, format=format)
    return buffer.getvalue()

# Output directory for processed images
ONEOFF_IMAGES_DIR = PROJECT_ROOT / "images" / "oneoffs"
ONEOFF_IMAGES_DIR.mkdir(parents=True, exist_ok=True)


st.set_page_config(
    page_title="Image Tools - Bubble Worlds",
    page_icon="🖼️",
    layout="wide",
)

st.title("🖼️ Image Tools")
st.markdown("Upload images for background removal and other processing.")

st.markdown("---")

# Background Removal Tab
st.subheader("✂️ Background Remover")
st.caption("Upload an image to remove its background. Output saved to `images/oneoffs/`")

uploaded_file = st.file_uploader(
    "Choose an image",
    type=["png", "jpg", "jpeg", "webp"],
    key="bg_remover_upload",
)

if uploaded_file is not None:
    col1, col2 = st.columns(2)

    with col1:
        st.markdown("**Original**")
        original_image = Image.open(uploaded_file)
        st.image(original_image, use_container_width=True)
        st.caption(f"Size: {original_image.size[0]}x{original_image.size[1]}, Mode: {original_image.mode}")

    with col2:
        st.markdown("**Result**")
        result_placeholder = st.empty()
        result_placeholder.info("Click 'Remove Background' to process")

    if st.button("✂️ Remove Background", type="primary", use_container_width=True):
        with st.spinner("Removing background..."):
            # Convert to RGBA if needed
            if original_image.mode != "RGBA":
                original_image = original_image.convert("RGBA")

            # Remove background
            result_image = remove(original_image)

            # Generate filename
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            original_name = Path(uploaded_file.name).stem
            output_filename = f"{original_name}_{timestamp}.png"
            output_path = ONEOFF_IMAGES_DIR / output_filename

            # Save result
            result_image.save(output_path, "PNG")

            # Display result
            with col2:
                result_placeholder.empty()
                st.image(result_image, use_container_width=True)
                st.caption(f"Mode: {result_image.mode}")

                # Download button for result
                st.download_button(
                    label="⬇️ Download",
                    data=pil_to_bytes(result_image),
                    file_name=output_filename,
                    mime="image/png",
                    use_container_width=True,
                )

            st.success(f"Saved to: `images/oneoffs/{output_filename}`")

st.markdown("---")

# Show existing one-off images
st.subheader("📁 Processed Images")

existing_images = list(ONEOFF_IMAGES_DIR.glob("*.png"))
if existing_images:
    st.caption(f"{len(existing_images)} images in `images/oneoffs/`")

    # Show in grid
    cols = st.columns(4)
    for i, img_path in enumerate(sorted(existing_images, reverse=True)[:12]):
        with cols[i % 4]:
            st.image(str(img_path), use_container_width=True)
            st.download_button(
                label=f"⬇️ {img_path.name[:20]}...",
                data=get_image_bytes(img_path),
                file_name=img_path.name,
                mime="image/png",
                key=f"dl_{img_path.name}",
                use_container_width=True,
            )
else:
    st.info("No processed images yet. Upload one above!")
