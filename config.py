"""
Configuration and settings for Bubble Worlds Generator.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# =============================================================================
# Paths
# =============================================================================

# Project root directory
PROJECT_ROOT = Path(__file__).parent

# Database
DATA_DIR = PROJECT_ROOT / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

DATABASE_PATH = DATA_DIR / "bubble_worlds.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

# =============================================================================
# API Configuration (FastLLM Router - OpenAI Compatible)
# =============================================================================

LLM_API_KEY = os.getenv("LLM_API_KEY", "sk-ncdwoR70KVOHy4MVw6AM2A")
LLM_BASE_URL = os.getenv("LLM_BASE_URL", "http://100.83.15.40:4000/")

# Legacy Anthropic key (kept for reference)
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

# =============================================================================
# LLM Settings
# =============================================================================

DEFAULT_MODEL = os.getenv("LLM_MODEL", "gemini-3-flash-preview")
MAX_TOKENS = 2000
TEMPERATURE = 0.8

# Context budget for field generation (in estimated tokens)
# We reserve space for system prompt + field prompt + safety margin
CONTEXT_TOKEN_BUDGET = 4000

# =============================================================================
# Generation Settings
# =============================================================================

# Retry configuration for LLM calls
LLM_RETRY_ATTEMPTS = 3
LLM_RETRY_MIN_WAIT = 1  # seconds
LLM_RETRY_MAX_WAIT = 10  # seconds

# =============================================================================
# UI Settings
# =============================================================================

STREAMLIT_PAGE_TITLE = "Bubble Worlds Generator"
STREAMLIT_PAGE_ICON = "🫧"
STREAMLIT_LAYOUT = "wide"

# =============================================================================
# Field Input Mode Thresholds
# =============================================================================

# Word count threshold for auto-detecting seed vs full input
# If user input has fewer words than this, treat as seed
SEED_MODE_WORD_THRESHOLD = 20

# =============================================================================
# Image Generation Settings
# =============================================================================

# Image generation model (via litellm)
IMAGE_MODEL = os.getenv("IMAGE_MODEL", "gemini-3-pro-image-preview")

# Image storage directories
IMAGES_DIR = PROJECT_ROOT / "images"
BUBBLE_IMAGES_DIR = IMAGES_DIR / "bubbles"
POI_IMAGES_DIR = IMAGES_DIR / "pois"
NPC_IMAGES_DIR = IMAGES_DIR / "npcs"

# Create image directories on startup
for _img_dir in [IMAGES_DIR, BUBBLE_IMAGES_DIR, POI_IMAGES_DIR, NPC_IMAGES_DIR]:
    _img_dir.mkdir(parents=True, exist_ok=True)
