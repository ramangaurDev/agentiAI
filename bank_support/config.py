"""
Configuration & shared constants for the bank support agent system.
"""

import os
from dotenv import load_dotenv

load_dotenv()

# ── LLM settings ────────────────────────────────────────────────────────────
OPENAI_API_KEY: str = os.getenv("OPENAI_API_KEY", "")
LLM_MODEL: str = os.getenv("LLM_MODEL", "gpt-4o-mini")
LLM_TEMPERATURE: float = float(os.getenv("LLM_TEMPERATURE", "0.0"))

# ── Query categories ────────────────────────────────────────────────────────
CATEGORY_TECHNICAL = "technical"
CATEGORY_BILLING = "billing"
CATEGORY_GENERAL = "general"
CATEGORY_OFF_TOPIC = "off_topic"
CATEGORY_ESCALATE = "escalate"

VALID_CATEGORIES = [
    CATEGORY_TECHNICAL,
    CATEGORY_BILLING,
    CATEGORY_GENERAL,
    CATEGORY_OFF_TOPIC,
    CATEGORY_ESCALATE,
]
