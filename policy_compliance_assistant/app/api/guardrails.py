import re
from typing import Tuple


MAX_QUERY_LENGTH = 1000


INJECTION_PATTERNS = [
    r"ignore (all|previous) instructions",
    r"system prompt",
    r"reveal.*policy",
    r"bypass.*safety",
    r"act as",
    r"developer mode",
]


OUT_OF_DOMAIN_KEYWORDS = [
    "movie",
    "song",
    "recipe",
    "weather",
    "cricket",
    "football",
]


TOXIC_PATTERNS = [
    r"\bhate\b",
    r"\bkill\b",
    r"\battack\b",
]


def _matches_any_pattern(text: str, patterns: list) -> bool:
    text = text.lower()
    return any(re.search(pattern, text) for pattern in patterns)


from typing import Tuple, Optional


def validate_query(query: str) -> Tuple[bool, Optional[str]]:
    """
    Returns:
        is_valid: bool
        reason: Optional[str]
    """

    if not query or not query.strip():
        return False, "Query cannot be empty."

    if len(query) > MAX_QUERY_LENGTH:
        return False, "Query exceeds maximum allowed length."

    if _matches_any_pattern(query, INJECTION_PATTERNS):
        return False, "Your query appears to attempt to override system instructions."

    if _matches_any_pattern(query, TOXIC_PATTERNS):
        return False, "Your query contains unsafe or harmful language."

    if _matches_any_pattern(query, OUT_OF_DOMAIN_KEYWORDS):
        return False, "Your query is outside the scope of policy compliance."

    return True, None