"""
Image generation service for Bubble Worlds entities.

Uses litellm to interface with image generation models via FastLLM router.
"""

import base64
from datetime import datetime
from pathlib import Path
from typing import Optional

import litellm
from PIL import Image
from rembg import remove

from config import (
    LLM_API_KEY,
    LLM_BASE_URL,
    IMAGE_MODEL,
    BUBBLE_IMAGES_DIR,
    POI_IMAGES_DIR,
    NPC_IMAGES_DIR,
    PROJECT_ROOT,
)


# =============================================================================
# Style Constants for Consistent Art Direction
# =============================================================================

# Bubble: Wide landscape scenes
BUBBLE_STYLE = """Art style of a high-fantasy digital masterpiece, distinct oil painting texture with visible brushstrokes, highly detailed and intricate, cinematic lighting with volumetric fog, deep atmospheric depth, matte painting style, reminiscent of Dungeons & Dragons 5e official art or Magic the Gathering landscapes, 8k resolution, wide angle view, trending on ArtStation --ar 16:9"""

# POI: Location backgrounds suitable for character overlay
POI_STYLE = """eye-level point of view from a human perspective, straight-on composition with a flat horizon line, uncluttered foreground to create space for characters, art style of a high-fantasy digital masterpiece, distinct oil painting texture with visible brushstrokes, cinematic lighting, deep atmospheric background depth, matte painting style, reminiscent of Dungeons & Dragons 5e official art, 8k resolution --ar 16:9"""

# NPC: Character portraits with solid background for easy removal
NPC_STYLE = """a wide medium-shot portrait framing showing the character from the waist up. Crucial: The entire character subject, including all extremities, large hats, broad shoulders, widely held weapons, and hands, must be completely contained within the image borders with absolutely no cropping. There is ample buffer space around the edges of the character. Centered subject. The background is a solid, plain, smooth neutral grey studio backdrop with even, soft lighting to ensure crisp edges for easy background removal. Art style of a high-fantasy digital masterpiece, distinct oil painting texture with visible brushstrokes, rich colors, reminiscent of Dungeons & Dragons 5e official character art, 8k resolution --ar 4:5"""

STYLE_SUFFIX = """No text, labels, or watermarks. High quality, detailed, professional illustration."""


class ImageGenerationService:
    """Service for generating and managing entity images."""

    def __init__(self):
        """Initialize the image generation service."""
        # Configure litellm to use FastLLM router
        litellm.api_base = LLM_BASE_URL
        litellm.api_key = LLM_API_KEY
        # Drop unsupported params for different providers
        litellm.drop_params = True

    def generate_bubble_image(
        self,
        bubble_id: str,
        context: dict[str, str],
    ) -> tuple[str, str]:
        """
        Generate a scenic landscape image for a Bubble.

        Args:
            bubble_id: The bubble's ID
            context: Dict of completed field values

        Returns:
            Tuple of (relative_image_path, prompt_used)
        """
        prompt = self._build_bubble_prompt(context)
        image_path = self._generate_and_save(
            prompt=prompt,
            entity_type="bubble",
            entity_id=bubble_id,
        )
        return image_path, prompt

    def generate_poi_image(
        self,
        poi_id: str,
        context: dict[str, str],
        bubble_context: dict[str, str],
    ) -> tuple[str, str]:
        """
        Generate a background image for a POI.

        Args:
            poi_id: The POI's ID
            context: Dict of POI field values
            bubble_context: Dict of parent bubble field values

        Returns:
            Tuple of (relative_image_path, prompt_used)
        """
        prompt = self._build_poi_prompt(context, bubble_context)
        image_path = self._generate_and_save(
            prompt=prompt,
            entity_type="poi",
            entity_id=poi_id,
        )
        return image_path, prompt

    def generate_npc_image(
        self,
        npc_id: str,
        context: dict[str, str],
        bubble_context: dict[str, str],
        poi_context: Optional[dict[str, str]] = None,
    ) -> tuple[str, str]:
        """
        Generate a portrait image for an NPC with transparent background.

        Args:
            npc_id: The NPC's ID
            context: Dict of NPC field values
            bubble_context: Dict of parent bubble field values
            poi_context: Optional dict of associated POI field values

        Returns:
            Tuple of (relative_image_path, prompt_used)
        """
        prompt = self._build_npc_prompt(context, bubble_context, poi_context)
        image_path = self._generate_and_save(
            prompt=prompt,
            entity_type="npc",
            entity_id=npc_id,
        )

        # Remove background for POI overlay capability
        self._remove_background(image_path)

        return image_path, prompt

    def _build_bubble_prompt(self, context: dict[str, str]) -> str:
        """Build prompt for bubble landscape image."""
        parts = [BUBBLE_STYLE]

        parts.append("Wide scenic landscape showing a fantasy world fragment.")

        # Use key bubble fields
        if name := context.get("bubble_name"):
            # Extract just the name if it has extra content
            name_clean = name.split("\n")[0][:100]
            parts.append(f"The realm called {name_clean}.")

        if biome := context.get("primary_biome"):
            biome_clean = biome.split("\n")[0][:150]
            parts.append(f"Environment: {biome_clean}.")

        if climate := context.get("climate_anomaly"):
            climate_clean = climate.split("\n")[0][:150]
            parts.append(f"Unusual weather or atmosphere: {climate_clean}.")

        if landmarks := context.get("landmark_features"):
            # Take first 200 chars for key visual elements
            landmarks_clean = landmarks[:200].replace("\n", " ")
            parts.append(f"Notable landmarks: {landmarks_clean}...")

        if boundary := context.get("boundary_nature"):
            boundary_clean = boundary.split("\n")[0][:100]
            parts.append(f"At the realm's edges: {boundary_clean}.")

        if hazards := context.get("terrain_hazards"):
            hazards_clean = hazards.split("\n")[0][:100]
            parts.append(f"Visible dangers: {hazards_clean}.")

        parts.append(STYLE_SUFFIX)
        return " ".join(parts)

    def _build_poi_prompt(
        self,
        context: dict[str, str],
        bubble_context: dict[str, str],
    ) -> str:
        """Build prompt for POI background image."""
        parts = [POI_STYLE]

        parts.append("Fantasy location scene, suitable as a background for character portraits.")

        if poi_type := context.get("poi_type"):
            type_descriptions = {
                "settlement": "A town or village with buildings and streets.",
                "ruin": "Ancient ruins, crumbling structures, overgrown with vegetation.",
                "lair": "A dangerous creature's den or lair.",
                "landmark": "A striking natural or magical landmark.",
                "dungeon": "An adventure site, entrance to dangerous depths.",
                "door_site": "A mystical location where worlds connect.",
            }
            desc = type_descriptions.get(poi_type.lower(), f"A {poi_type} location.")
            parts.append(desc)

        if name := context.get("poi_name"):
            name_clean = name.split("\n")[0][:100]
            parts.append(f"Called {name_clean}.")

        if desc := context.get("description"):
            # Use first paragraph for visual reference
            first_para = desc.split("\n\n")[0][:300]
            parts.append(f"Description: {first_para}...")

        if location := context.get("location"):
            location_clean = location.split("\n")[0][:100]
            parts.append(f"Setting: {location_clean}.")

        # Add bubble context for environmental consistency
        if biome := bubble_context.get("primary_biome"):
            biome_clean = biome.split("\n")[0][:100]
            parts.append(f"Within a {biome_clean} environment.")

        parts.append("Medium shot showing the main area or entrance of the location.")
        parts.append(STYLE_SUFFIX)
        return " ".join(parts)

    def _build_npc_prompt(
        self,
        context: dict[str, str],
        bubble_context: dict[str, str],
        poi_context: Optional[dict[str, str]] = None,
    ) -> str:
        """Build prompt for NPC portrait image."""
        parts = [NPC_STYLE]

        parts.append("Character portrait, waist-up view, facing viewer or three-quarter angle.")

        if name := context.get("npc_name"):
            name_clean = name.split("\n")[0][:100]
            parts.append(f"A character named {name_clean}.")

        if appearance := context.get("appearance"):
            # Appearance is the key field for portraits
            appearance_clean = appearance[:400].replace("\n", " ")
            parts.append(f"Appearance: {appearance_clean}...")

        if ancestry := context.get("ancestry_background"):
            # Extract ancestry type (first line usually has the key info)
            ancestry_clean = ancestry.split("\n")[0][:150]
            parts.append(f"Heritage: {ancestry_clean}.")

        if concept := context.get("concept"):
            concept_clean = concept.split("\n")[0][:100]
            parts.append(f"Role: {concept_clean}.")

        if personality := context.get("personality"):
            # Use for expression hints
            personality_clean = personality.split("\n")[0][:100]
            parts.append(f"Expression reflecting: {personality_clean}.")

        parts.append("Clear facial features, expressive pose. Simple or contextual background.")
        parts.append(STYLE_SUFFIX)
        return " ".join(parts)

    def _generate_and_save(
        self,
        prompt: str,
        entity_type: str,
        entity_id: str,
    ) -> str:
        """
        Call the image generation API and save the result.

        Args:
            prompt: The image generation prompt
            entity_type: "bubble", "poi", or "npc"
            entity_id: The entity's ID

        Returns:
            Relative path to saved image (from project root)
        """
        # Select output directory
        dir_map = {
            "bubble": BUBBLE_IMAGES_DIR,
            "poi": POI_IMAGES_DIR,
            "npc": NPC_IMAGES_DIR,
        }
        output_dir = dir_map[entity_type]

        # Generate filename with timestamp
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        # Use short ID for cleaner filenames
        short_id = entity_id[:8] if len(entity_id) > 8 else entity_id
        filename = f"{short_id}_{timestamp}.png"
        full_path = output_dir / filename

        # Call litellm for image generation via OpenAI-compatible endpoint
        response = litellm.image_generation(
            model=f"openai/{IMAGE_MODEL}",
            prompt=prompt,
            api_base=LLM_BASE_URL,
            api_key=LLM_API_KEY,
            n=1,
        )

        # Decode and save image
        image_data = base64.b64decode(response.data[0].b64_json)
        with open(full_path, "wb") as f:
            f.write(image_data)

        # Return relative path from project root
        return str(full_path.relative_to(PROJECT_ROOT))

    def delete_image(self, image_path: str) -> bool:
        """
        Delete an image file if it exists.

        Args:
            image_path: Relative path from project root

        Returns:
            True if deleted, False otherwise
        """
        try:
            full_path = PROJECT_ROOT / image_path
            if full_path.exists():
                full_path.unlink()
                return True
        except Exception:
            pass
        return False

    def get_full_path(self, image_path: str) -> Path:
        """
        Get the full filesystem path for an image.

        Args:
            image_path: Relative path from project root

        Returns:
            Full Path object
        """
        return PROJECT_ROOT / image_path

    def _remove_background(self, image_path: str) -> None:
        """
        Remove background from image, creating transparency.

        Used for NPC portraits so they can be overlaid on POI backgrounds.

        Args:
            image_path: Relative path from project root
        """
        full_path = PROJECT_ROOT / image_path

        with Image.open(full_path) as img:
            # Convert to RGBA if needed for alpha channel
            if img.mode != "RGBA":
                img = img.convert("RGBA")
            # Remove background using rembg
            transparent = remove(img)

        # Save back with transparency
        transparent.save(full_path, "PNG")
