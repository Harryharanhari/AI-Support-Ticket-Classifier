"""
services/validation.py — Pydantic-powered JSON validation for LLM outputs.

Validates raw AI JSON responses against the TicketClassification schema,
normalizes field values, and returns a clean, type-safe result dict.
"""

import json
from typing import Optional
from pydantic import ValidationError
from models.response_schema import TicketClassification


def validate_classification(raw_json: dict) -> tuple[Optional[dict], Optional[str]]:
    """
    Validate and normalize a raw LLM JSON response.

    Args:
        raw_json: Parsed dict from LLM response

    Returns:
        (validated_dict, error_message)
        - On success: (clean_dict, None)
        - On failure: (None, error_string)
    """
    try:
        validated = TicketClassification(**raw_json)
        return validated.model_dump(), None
    except ValidationError as e:
        # Collect all validation errors into a readable string
        errors = []
        for err in e.errors():
            field = " → ".join(str(x) for x in err["loc"])
            msg = err["msg"]
            errors.append(f"{field}: {msg}")
        return None, "; ".join(errors)
    except Exception as e:
        return None, f"Unexpected validation error: {e}"


def sanitize_string_fields(data: dict) -> dict:
    """
    Strip leading/trailing whitespace from all string fields.
    Safe to call on any dict.
    """
    return {
        k: v.strip() if isinstance(v, str) else v
        for k, v in data.items()
    }


def validate_and_fix(raw_json: dict) -> dict:
    """
    Attempt validation; if it fails, apply best-effort fallback values
    and return a partial result rather than crashing.

    Always returns a valid dict suitable for display.
    """
    data = sanitize_string_fields(raw_json)

    validated, error = validate_classification(data)
    if validated:
        return validated

    # Apply field-level fallbacks for missing/invalid values
    fallback = {
        "issue_category":    data.get("issue_category", "General Inquiry"),
        "assigned_team":     data.get("assigned_team", "Customer Service"),
        "priority":          data.get("priority", "Medium"),
        "sentiment":         data.get("sentiment", "Neutral"),
        "confidence_score":  max(0.0, min(1.0, float(data.get("confidence_score", 0.5)))),
        "summary":           data.get("summary", "Unable to parse full classification."),
        "recommended_action":data.get("recommended_action", "Manual review required."),
    }

    # Re-validate the fallback (should always succeed with safe defaults)
    validated, _ = validate_classification(fallback)
    return validated or fallback
