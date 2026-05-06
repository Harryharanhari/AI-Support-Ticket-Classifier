"""
models/response_schema.py — Pydantic schemas for LLM response validation.

Ensures all AI outputs conform to the expected JSON structure before
being consumed by the UI or downstream services.
"""

from typing import Literal, Optional
from pydantic import BaseModel, Field, field_validator


# ── Valid Enum Values ────────────────────────────────────────────────────────

VALID_CATEGORIES = {
    "Payment Issue",
    "Refund Request",
    "Delivery Delay",
    "Product Defect",
    "Login Problem",
    "Account Suspension",
    "Technical Bug",
    "Order Cancellation",
    "Wrong Product",
    "General Inquiry",
}

VALID_TEAMS = {
    "Billing Team",
    "Delivery Team",
    "Tech Support",
    "Customer Service",
    "Fraud Team",
    "Inventory Team",
}

VALID_PRIORITIES = {"Low", "Medium", "High", "Critical"}
VALID_SENTIMENTS = {"Positive", "Neutral", "Negative", "Angry"}


# ── Response Schema ──────────────────────────────────────────────────────────

class TicketClassification(BaseModel):
    """
    Validated Pydantic model for AI classification output.
    All fields are required and must conform to allowed enum values.
    """

    issue_category: str = Field(
        ...,
        description="One of the predefined issue categories",
    )
    assigned_team: str = Field(
        ...,
        description="The team responsible for handling this ticket",
    )
    priority: str = Field(
        ...,
        description="Urgency level: Low | Medium | High | Critical",
    )
    sentiment: str = Field(
        ...,
        description="Customer emotional tone: Positive | Neutral | Negative | Angry",
    )
    confidence_score: float = Field(
        ...,
        ge=0.0,
        le=1.0,
        description="Classification certainty between 0 and 1",
    )
    summary: str = Field(
        ...,
        min_length=5,
        description="One-sentence summary of the core customer issue",
    )
    recommended_action: str = Field(
        ...,
        min_length=5,
        description="Specific next-step action for the support agent",
    )

    # ── Validators ──────────────────────────────────────────────────────────

    @field_validator("issue_category")
    @classmethod
    def validate_category(cls, v: str) -> str:
        """Case-insensitive match then normalize to title case."""
        for valid in VALID_CATEGORIES:
            if v.lower() == valid.lower():
                return valid
        # Try fuzzy partial match as fallback
        for valid in VALID_CATEGORIES:
            if v.lower() in valid.lower() or valid.lower() in v.lower():
                return valid
        return "General Inquiry"  # Safe default

    @field_validator("assigned_team")
    @classmethod
    def validate_team(cls, v: str) -> str:
        for valid in VALID_TEAMS:
            if v.lower() == valid.lower():
                return valid
        for valid in VALID_TEAMS:
            if v.lower() in valid.lower() or valid.lower() in v.lower():
                return valid
        return "Customer Service"  # Safe default

    @field_validator("priority")
    @classmethod
    def validate_priority(cls, v: str) -> str:
        for valid in VALID_PRIORITIES:
            if v.lower() == valid.lower():
                return valid
        return "Medium"  # Safe default

    @field_validator("sentiment")
    @classmethod
    def validate_sentiment(cls, v: str) -> str:
        for valid in VALID_SENTIMENTS:
            if v.lower() == valid.lower():
                return valid
        # Map legacy / alternate labels
        mapping = {
            "furious": "Angry",
            "frustrated": "Negative",
            "satisfied": "Positive",
            "confused": "Neutral",
        }
        return mapping.get(v.lower(), "Neutral")

    @field_validator("confidence_score")
    @classmethod
    def clamp_confidence(cls, v: float) -> float:
        """Ensure score is within [0, 1] regardless of model output."""
        return max(0.0, min(1.0, float(v)))
