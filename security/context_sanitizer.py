"""Context hygiene utilities for privacy and safety."""

from __future__ import annotations

import math
import re

import structlog

logger = structlog.get_logger(__name__)

_PHONE_PATTERN = re.compile(
    r"(?:\+91[\s-]?)?(?:\d[\s-]?){10}"
)

_EMAIL_PATTERN = re.compile(
    r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}"
)

_AADHAAR_PATTERN = re.compile(
    r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}\b"
)

_PLACEHOLDER_PATTERN = re.compile(r"\[\[([A-Z_]+)\]\]")

REDACTION_MARKER = "[REDACTED]"


def sanitize_location(lat: float, lon: float, precision: float = 0.5) -> tuple[float, float]:
    """Round coordinates to protect farmer privacy at district level.

    Args:
        lat: Latitude in degrees.
        lon: Longitude in degrees.
        precision: Rounding granularity in degrees (default 0.5 ≈ ~55km).

    Returns:
        Tuple of (rounded_lat, rounded_lon).
    """
    if not (-90 <= lat <= 90):
        raise ValueError(f"Invalid latitude: {lat}")
    if not (-180 <= lon <= 180):
        raise ValueError(f"Invalid longitude: {lon}")
    if precision <= 0:
        raise ValueError(f"Precision must be positive: {precision}")

    rounded_lat = math.floor(lat / precision) * precision
    rounded_lon = math.floor(lon / precision) * precision

    logger.debug(
        "context_sanitizer.location_anonymized",
        precision_degrees=precision,
    )

    return (rounded_lat, rounded_lon)


def mask_pii(text: str) -> str:
    """Replace phone numbers, emails, and Aadhaar numbers with [REDACTED].

    Args:
        text: Input text that may contain PII.

    Returns:
        Text with PII replaced by redaction markers.
    """
    masked = _AADHAAR_PATTERN.sub(REDACTION_MARKER, text)
    masked = _EMAIL_PATTERN.sub(REDACTION_MARKER, masked)
    masked = _PHONE_PATTERN.sub(REDACTION_MARKER, masked)

    return masked


def resolve_placeholders(template: str, state: dict[str, str]) -> str:
    """Replace [[VARIABLE]] placeholders with safe values from state.

    Only alphanumeric + underscore variable names are supported.
    Missing keys are replaced with empty string and logged.

    Args:
        template: Template string with [[VARIABLE]] placeholders.
        state: Dictionary mapping variable names to values.

    Returns:
        Template with placeholders resolved.
    """
    def _replacer(match: re.Match[str]) -> str:
        key = match.group(1)
        if key in state:
            value = state[key]
            sanitized = mask_pii(value)
            return sanitized
        logger.warning(
            "context_sanitizer.missing_placeholder",
            key=key,
        )
        return ""

    return _PLACEHOLDER_PATTERN.sub(_replacer, template)
