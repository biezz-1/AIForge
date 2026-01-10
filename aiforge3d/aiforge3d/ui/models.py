"""
MiniMax AI Models configuration.
"""

# MiniMax model options
# Note: Vision support is via MiniMax-Text-01 with image input
MODELS = {
    "MiniMax Text 01 (Vision)": "MiniMax-Text-01",
    "MiniMax M2.1": "MiniMax-M2.1",
    "MiniMax M2": "MiniMax-M2",
}

MODEL_OPTIONS = list(MODELS.keys())

MODELS_REVERSE = {v: k for k, v in MODELS.items()}

# Use Text-01 as default for vision support
DEFAULT_MODEL_INTERNAL = "MiniMax-Text-01"
DEFAULT_MODEL_DISPLAY = "MiniMax Text 01 (Vision)"


def display_to_internal(display_name: str) -> str:
    """Convert display name to internal model ID."""
    return MODELS.get(display_name, display_name)


def internal_to_display(internal_name: str) -> str:
    """Convert internal model ID to display name."""
    return MODELS_REVERSE.get(internal_name, DEFAULT_MODEL_DISPLAY)


def get_model_info(model_id: str) -> dict:
    """Get model information."""
    model_info = {
        "MiniMax-Text-01": {
            "name": "MiniMax Text 01",
            "max_tokens": 16384,
            "description": "General purpose text model"
        },
        "MiniMax-Text-01-Turbo": {
            "name": "MiniMax Text 01 Turbo",
            "max_tokens": 8192,
            "description": "Faster text model"
        }
    }
    return model_info.get(model_id, {
        "name": model_id,
        "max_tokens": 4096,
        "description": "MiniMax model"
    })
