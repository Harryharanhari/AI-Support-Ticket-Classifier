"""
utils/helpers.py — Utility functions for ticket processing, formatting, and UI helpers.
"""

import re
import uuid
from datetime import datetime, timezone
from utils.constants import (
    PRIORITY_COLORS, PRIORITY_BG, SENTIMENT_STYLES, TEAM_EMOJI, CATEGORY_EMOJI
)


# ── Ticket ID Generation ─────────────────────────────────────────────────────

def generate_ticket_id() -> str:
    """Generate a short, human-readable unique ticket ID."""
    short = uuid.uuid4().hex[:8].upper()
    return f"TKT-{short}"


# ── Timestamp Helpers ────────────────────────────────────────────────────────

def now_iso() -> str:
    """Return the current UTC time as an ISO 8601 string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def now_display() -> str:
    """Return a human-readable timestamp for display."""
    return datetime.now().strftime("%b %d, %Y · %H:%M:%S")


# ── PII Detection ────────────────────────────────────────────────────────────

_PII_PATTERNS = [
    re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+"),       # email
    re.compile(r"\b(\+?\d[\d\s\-().]{7,}\d)\b"),                            # phone
    re.compile(r"\b(?:\d[ -]?){13,16}\b"),                                  # credit card
    re.compile(r"\b\d{3}[-\s]?\d{2}[-\s]?\d{4}\b"),                        # SSN
]

def detect_pii(text: str) -> bool:
    """Return True if any PII pattern is detected in the text."""
    return any(p.search(text) for p in _PII_PATTERNS)


# ── Legal Threat Detection ───────────────────────────────────────────────────

_LEGAL_KEYWORDS = [
    "sue", "lawsuit", "attorney", "lawyer", "legal action",
    "court", "litigation", "solicitor", "bbb", "consumer protection",
    "fraud charge", "chargeback", "file a complaint",
]

def detect_legal_threat(text: str) -> bool:
    """Return True if legal threat keywords are detected in the text."""
    lower = text.lower()
    return any(kw in lower for kw in _LEGAL_KEYWORDS)


# ── UI Formatting Helpers ────────────────────────────────────────────────────

def get_priority_color(priority: str) -> str:
    """Return the hex color for a given priority level."""
    return PRIORITY_COLORS.get(priority, "#888888")


def get_priority_bg(priority: str) -> str:
    """Return the background RGBA for a given priority level."""
    return PRIORITY_BG.get(priority, "rgba(136,136,136,0.1)")


def get_sentiment_display(sentiment: str) -> tuple[str, str]:
    """Return (label_with_emoji, color_hex) for a given sentiment."""
    return SENTIMENT_STYLES.get(sentiment, (f"❔ {sentiment}", "#8b949e"))


def get_team_label(team: str) -> str:
    """Return the emoji-prefixed team label."""
    return TEAM_EMOJI.get(team, f"👤 {team}")


def get_category_label(category: str) -> str:
    """Return the emoji-prefixed category label."""
    return CATEGORY_EMOJI.get(category, f"📋 {category}")


def confidence_tier(score: float) -> tuple[str, str]:
    """
    Return (tier_label, tier_color) based on confidence score thresholds.

    >= 0.85  → Auto-route
    0.60-0.84 → Manual review
    < 0.60   → Human required
    """
    if score >= 0.85:
        return "Auto-Route ✅", "#00C853"
    elif score >= 0.60:
        return "Manual Review 👁️", "#FFD700"
    else:
        return "Human Required 🚨", "#FF4B4B"


def format_ticket_text(channel: str, name: str, email: str, subject: str, body: str) -> str:
    """
    Build a clean text representation of a web-form ticket for the LLM.
    """
    lines = [f"Channel: {channel}"]
    if name:
        lines.append(f"Customer Name: {name}")
    if email:
        lines.append(f"Customer Email: {email}")
    if subject:
        lines.append(f"Subject: {subject}")
    lines.append(f"\nMessage:\n{body}")
    return "\n".join(lines)


def format_email_text(raw_email: str) -> str:
    """
    Clean up pasted raw email text before sending to LLM.
    Strips excess whitespace while preserving structure.
    """
    lines = raw_email.strip().splitlines()
    cleaned = [line.strip() for line in lines]
    # Collapse 3+ blank lines into 2
    result = []
    blank_count = 0
    for line in cleaned:
        if line == "":
            blank_count += 1
            if blank_count <= 2:
                result.append(line)
        else:
            blank_count = 0
            result.append(line)
    return "\n".join(result)
